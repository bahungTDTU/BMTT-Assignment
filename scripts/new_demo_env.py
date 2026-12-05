"""Create environment settings for an isolated local demo."""
import argparse
import base64
import json
import os
from pathlib import Path
import secrets
import shutil
import subprocess


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", nargs="?", default=".env", type=Path)
    parser.add_argument("--port", type=int, default=8000)
    parser.add_argument("--staging", action="store_true", help="Generate a local HTTPS staging configuration.")
    parser.add_argument("--tls-dir", type=Path, help="Create a new private directory for the loopback TLS files.")
    parser.add_argument("--openssl", help="Path to OpenSSL when it is outside PATH.")
    options = parser.parse_args()
    if not 1 <= options.port <= 65535:
        parser.error("--port must be between 1 and 65535")
    if options.staging:
        if options.tls_dir is None:
            parser.error("--staging requires --tls-dir")
        openssl = options.openssl or shutil.which("openssl")
        if not openssl:
            parser.error("Install OpenSSL or use --openssl with its executable path.")
        if options.output.exists():
            parser.error(f"{options.output} already exists. The existing file was kept.")
        try:
            options.tls_dir.mkdir(mode=0o700)
        except FileExistsError:
            parser.error("Choose a new TLS directory to preserve existing certificates.")
        with options.tls_dir.resolve().joinpath("loopback.key").open("xb"):
            pass
        certificate = options.tls_dir / "loopback.crt"
        key = options.tls_dir / "loopback.key"
        result = subprocess.run(
            [openssl, "req", "-x509", "-newkey", "rsa:3072", "-sha256", "-nodes",
             "-days", "30", "-subj", "/CN=localhost", "-addext",
             "subjectAltName=DNS:localhost,IP:127.0.0.1", "-keyout", str(key.resolve()),
             "-out", str(certificate.resolve())],
            capture_output=True, check=False,
        )
        if result.returncode:
            key.unlink()
            certificate.unlink(missing_ok=True)
            options.tls_dir.rmdir()
            parser.error("OpenSSL could not generate a loopback certificate.")
        # Only the files are mounted in Compose. The parent directory is private on POSIX.
        key.chmod(0o644)
    try:
        with open(options.output, "x", encoding="utf-8", newline="\n",
                  opener=lambda path, flags: os.open(path, flags, 0o600)) as env_file:
            for name in ("URS_SECRET_KEY", "URS_OWNER_PASSWORD", "URS_APP_PASSWORD", "URS_DEMO_PASSWORD"):
                env_file.write(f"{name}={secrets.token_urlsafe(48 if options.staging else 36)}\n")
            key_id = "local-v1"
            key = base64.urlsafe_b64encode(secrets.token_bytes(32)).decode("ascii")
            env_file.write(f"URS_MFA_ACTIVE_KEY={key_id}\n")
            env_file.write(f"URS_MFA_KEYS={json.dumps({key_id: key}, separators=(',', ':'))}\n")
            if options.staging:
                env_file.write(f"URS_BOOTSTRAP_USER=stage_operator\n"
                               f"URS_BOOTSTRAP_PASSWORD={secrets.token_urlsafe(48)}\n"
                               f"URS_HTTPS_PORT={options.port}\n"
                               f"URS_STAGE_TLS_DIR={options.tls_dir.resolve().as_posix()}\n")
            else:
                env_file.write(f"URS_PORT={options.port}\n")
    except FileExistsError:
        parser.error(f"{options.output} already exists. The existing file was kept.")
    print(f"Created {options.output}.")


if __name__ == "__main__":
    main()
