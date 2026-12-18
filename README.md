# IP Access Control

This Python project limits who can reach a sample internal HTTP endpoint. Add an IP address to let one address through, or add a subnet to let a range of addresses through. If an address matches no rule, the server returns **403 Forbidden**.

## Run the project

Use Python 3.10 or newer. The script uses Python's standard library, so there are no packages to install.

```bash
python3 app.py
```

## Show it in an interview

Open `http://127.0.0.1:8000/internal` in your browser. To show each result, leave just one of the following rules active in [allowlist.txt](allowlist.txt). After each edit, stop the server with `Ctrl+C`, run `python3 app.py` again, and refresh the page.

| Rule | Expected result |
| --- | --- |
| `127.0.0.1` (the default) | `200 OK`. The address matches exactly. |
| `127.0.0.0/24` | `200 OK`. The address is inside the subnet. |
| `127.0.0.128/25` | `403 Forbidden`. The subnet starts at `.128`, so `.1` is outside it. |

Restore `127.0.0.1` after the demo so the next run starts with the default rule.

## Understand the rules

Write one IP address or one subnet per line. Lines starting with `#` are comments.

| Rule | What it matches |
| --- | --- |
| `127.0.0.1` | Exactly the local loopback address. It is equivalent to `127.0.0.1/32`. |
| `192.168.1.0/24` | Addresses from `192.168.1.0` through `192.168.1.255`. The first 24 bits are fixed. |
| `192.168.1.64/26` | Addresses from `192.168.1.64` through `192.168.1.127`. The longer prefix matches a smaller range. |

For example, `192.168.1.70` matches `192.168.1.64/26`, while `192.168.1.130` falls outside it. Enter the actual network address for a CIDR rule. The server reports invalid rules at startup with their line number. [Python `ipaddress` documentation](https://docs.python.org/3/library/ipaddress.html)

## How the code works

1. `load_allowlist()` reads the file when you start the app. Python's `ip_network()` treats one IPv4 address as a `/32` network and one IPv6 address as a `/128` network.
2. `do_GET()` reads the source IP from the connection and checks whether it belongs to any of the allowed networks.
3. The server returns `200 OK` for an allowed request to `/internal` or `403 Forbidden` when the source matches no rule.

The rules support IPv4 and IPv6. The demo listens at `127.0.0.1` for local use. [Python `http.server` documentation](https://docs.python.org/3/library/http.server.html)

## Resume bullet

Built a Python HTTP service that restricts access using individual IP addresses and CIDR subnets, returning HTTP 403 when the source address falls outside the allowlist.
