"""Check liveness and database readiness on an isolated local URS service."""

import argparse
import http.client
import json
import ssl


def read_status(port, context, path):
    if context is None:
        connection = http.client.HTTPConnection("127.0.0.1", port, timeout=5)
    else:
        connection = http.client.HTTPSConnection("127.0.0.1", port, context=context, timeout=5)
    try:
        connection.request("GET", path)
        response = connection.getresponse()
        return response.status, json.loads(response.read(1024))
    finally:
        connection.close()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("port", type=int)
    parser.add_argument("--certificate", help="Trusted staging certificate. With no certificate, probe local HTTP.")
    options = parser.parse_args()
    if not 1 <= options.port <= 65535:
        parser.error("Port must be between 1 and 65535.")
    try:
        context = ssl.create_default_context(cafile=options.certificate) if options.certificate else None
        live = read_status(options.port, context, "/health/live/")
        if live != (200, {"status": "ok"}):
            raise ValueError("Unexpected liveness response")
        ready = read_status(options.port, context, "/health/ready/")
    except (OSError, ValueError, http.client.HTTPException):
        print("Application health probe failed. Check the listener, TLS configuration and application logs.")
        return 2
    if ready == (503, {"status": "unavailable"}):
        print("Application is live but database readiness is unavailable.")
        return 1
    if ready != (200, {"status": "ok"}):
        print("The readiness endpoint returned an unexpected response.")
        return 2
    print("Application and database readiness checks passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
