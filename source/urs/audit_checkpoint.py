import hashlib
import json
import re
from dataclasses import dataclass
from datetime import UTC

from cryptography.exceptions import InvalidSignature
from django.db import connection, transaction
from django.utils import timezone

from .models import Audit


MAX_ROWS = 150_000
MAX_BYTES = 16 * 1024 * 1024
HEX_DIGEST = re.compile(r"[0-9a-f]{64}\Z")
AUDIT_FIELDS = ("id", "occurred_at", "actor_id", "event", "target", "target_id",
                "result", "role", "reason", "correlation_id")


def canonical(value):
    return json.dumps(value, ensure_ascii=True, separators=(",", ":"), sort_keys=True).encode("ascii")


def digest(value):
    return hashlib.sha256(value).hexdigest()


def row_digest(row):
    values = list(row)
    values[1] = values[1].astimezone(UTC).isoformat(timespec="microseconds")
    if values[-1] is not None:
        values[-1] = str(values[-1])
    return digest(canonical(values))


def snapshot():
    entries = []
    with transaction.atomic():
        with connection.cursor() as cursor:
            cursor.execute("SET TRANSACTION ISOLATION LEVEL REPEATABLE READ READ ONLY")
        rows = Audit.objects.order_by("id").values_list(*AUDIT_FIELDS)[:MAX_ROWS + 1]
        for row in rows.iterator(chunk_size=2000):
            if len(entries) == MAX_ROWS:
                raise ValueError("Audit snapshot exceeds the supported row limit.")
            entries.append([row[0], row_digest(row)])
    return entries


def sign_checkpoint(private_key, entries):
    manifest = {
        "version": 1,
        "key_id": digest(private_key.public_key().public_bytes_raw()),
        "created_at": timezone.now().astimezone(UTC).isoformat(timespec="microseconds"),
        "rows": entries,
    }
    encoded = canonical(manifest)
    envelope = {"manifest": manifest, "signature": private_key.sign(encoded).hex()}
    return canonical(envelope), digest(encoded)


def trusted_rows(public_key, data, expected_id):
    if len(data) > MAX_BYTES or not HEX_DIGEST.fullmatch(expected_id):
        raise ValueError("Invalid checkpoint size or receipt ID.")
    try:
        document = json.loads(data)
        manifest = document["manifest"]
        signature = bytes.fromhex(document["signature"])
        encoded = canonical(manifest)
    except (KeyError, TypeError, ValueError, RecursionError) as error:
        raise ValueError("Invalid checkpoint format.") from error
    try:
        public_key.verify(signature, encoded)
    except InvalidSignature as error:
        raise ValueError("Checkpoint signature was rejected by the trusted key.") from error
    if (digest(encoded) != expected_id or not isinstance(manifest, dict)
            or set(manifest) != {"version", "key_id", "created_at", "rows"}
            or manifest["version"] != 1
            or manifest["key_id"] != digest(public_key.public_bytes_raw())):
        raise ValueError("Checkpoint receipt, version or key does not match.")
    rows = manifest["rows"]
    if not isinstance(rows, list) or len(rows) > MAX_ROWS:
        raise ValueError("Invalid checkpoint membership.")
    previous = 0
    covered = {}
    for entry in rows:
        if (not isinstance(entry, list) or len(entry) != 2 or type(entry[0]) is not int
                or entry[0] <= previous or not isinstance(entry[1], str) or not HEX_DIGEST.fullmatch(entry[1])):
            raise ValueError("Checkpoint membership is not in canonical order.")
        previous = entry[0]
        covered[previous] = entry[1]
    return covered


@dataclass(frozen=True)
class Verification:
    intact: int
    changed: int
    missing: int
    uncheckpointed: int


def compare_rows(covered, current):
    observed = dict(current)
    common = covered.keys() & observed.keys()
    changed = sum(covered[key] != observed[key] for key in common)
    return Verification(len(common) - changed, changed, len(covered) - len(common), len(observed) - len(common))
