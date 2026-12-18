import json
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from ipaddress import ip_address, ip_network
from pathlib import Path

HOST = "127.0.0.1"
PORT = 8000
ALLOWLIST_FILE = Path(__file__).with_name("allowlist.txt")


def load_allowlist(path: Path):
    """Turn each rule in the file into an IP network."""
    networks = []
    for line_number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
        rule = line.split("#", 1)[0].strip()
        if not rule:
            continue

        try:
            networks.append(ip_network(rule))
        except ValueError as error:
            raise ValueError(f"{path.name}, line {line_number}: invalid IP address or subnet '{rule}'") from error

    return tuple(networks)


class InternalServiceHandler(BaseHTTPRequestHandler):
    """Serve a sample internal endpoint behind the IP check."""

    allowed_networks = ()

    def do_GET(self) -> None:
        source_ip = ip_address(self.client_address[0])
        is_allowed = any(source_ip in network for network in self.allowed_networks)

        if not is_allowed:
            self.send_json(HTTPStatus.FORBIDDEN, {"message": "Your IP address is not allowed."})
            return

        if self.path.partition("?")[0] != "/internal":
            self.send_json(HTTPStatus.NOT_FOUND, {"message": "Endpoint not found."})
            return

        self.send_json(HTTPStatus.OK, {"service": "internal-demo", "status": "running"})


    def send_json(self, status: HTTPStatus, data: dict[str, str]) -> None:
        body = json.dumps(data).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)


def main() -> None:
    try:
        InternalServiceHandler.allowed_networks = load_allowlist(ALLOWLIST_FILE)
    except (OSError, ValueError) as error:
        raise SystemExit(f"Could not load the allowlist: {error}") from error

    with ThreadingHTTPServer((HOST, PORT), InternalServiceHandler) as server:
        print(f"Internal service at http://{HOST}:{PORT}/internal", flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            print("Server stopped.")


if __name__ == "__main__":
    main()
