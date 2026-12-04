"""Check the loopback staging application through its Unix socket."""

import http.client
import socket


class AppSocket(http.client.HTTPConnection):
    def connect(self):
        self.sock = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
        self.sock.settimeout(self.timeout)
        self.sock.connect("/run/urs/web.sock")


connection = AppSocket("localhost", timeout=4)
try:
    connection.request("GET", "/health/ready/", headers={"X-Forwarded-Proto": "https"})
    raise SystemExit(connection.getresponse().status != 200)
finally:
    connection.close()
