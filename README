# DNSChef

```text
      _                _          __
     | | version 0.5  | |        / _|
   __| |_ __  ___  ___| |__   ___| |_
  / _` | '_ \/ __|/ __| '_ \ / _ \  _|
 | (_| | | | \__ \ (__| | | |  __/ |
  \__,_|_| |_|___/\___|_| |_|\___|_|

          J M S  -  D N S  C H E F
```

DNSChef is a configurable DNS proxy for penetration testers and malware analysts. It can forge selected DNS responses, proxy everything else to real upstream resolvers, filter domains with wildcard rules, and listen over UDP or TCP.

This repository is the Just Mobile Security maintained fork of the original [DNSChef project](https://github.com/iphelix/dnschef). Version `0.5` revives the Python 3 codebase and adds behavior intended for modern mobile and web traffic interception.

Use DNSChef only on systems and networks where you have authorization.

## What is new in 0.5

- Strict interception for domains selected with `--fakedomains`.
- Automatic HTTPS/TYPE65 responses that advertise HTTP/2 (`h2`) without HTTP/3 or ECH for selected targets.
- Empty `NOERROR` responses for unconfigured record types on selected targets, preventing those queries from leaking to an upstream resolver.
- Target-only console request logs during `--fakedomains` interception.
- Full request visibility and protocol diagnostics with `--debug`.
- Reliable DNS-over-TCP framing for clients and upstream resolvers.
- Explicit upstream selection using UDP or TCP.
- Proxying of unknown record types outside strict target interception.
- Python 3 fixes for `--truedomains` matching and NS reverse filtering.

See [CHANGELOG](CHANGELOG) for the complete release history.

## Requirements and installation

DNSChef requires Python 3 and `dnslib 0.9.26`.

```bash
git clone git@github.com:justmobilesec/dnschef.git
cd dnschef
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r requirements.txt
```

Port 53 is privileged on Unix-like systems. You can initially test DNSChef on an unprivileged port such as 5353, then run it with the privileges or capabilities appropriate for your environment when using port 53.

## Quick start

Start a normal DNS proxy on UDP port 5353:

```bash
python3 dnschef.py --port 5353
```

Query it from another terminal:

```bash
dig @127.0.0.1 -p 5353 example.com A
```

Forge every A response:

```bash
python3 dnschef.py --port 5353 --fakeip 127.0.0.1
```

For a realistic LAN interception, bind DNSChef to the host address that the test device uses as its DNS server. The following example listens on the default DNS port 53, redirects selected domains to the interception host and enables full debug output:

```bash
DNSCHEF_IP="<DNSCHEF_HOST_IP>"
PROXY_IP="<BURP_ZAP_HOST_IP>"

sudo python3.11 dnschef.py \
  --fakeip "$PROXY_IP" \
  --fakedomains '*.mobile.example,*.api.example,*.business.example' \
  --interface "$DNSCHEF_IP" \
  --debug
```

Set `DNSCHEF_IP` to the address of the host running DNSChef and configure the test device to use that address as its DNS server. Set `PROXY_IP` to the address where Burp Suite, OWASP ZAP or another interception proxy is listening. When DNSChef and the proxy run on the same machine, use the same address for both variables. Keep the comma-separated wildcard list quoted so the shell does not expand `*` before DNSChef receives it, and replace the reserved `.example` names with the authorized test targets.

### Burp Suite listener

DNSChef changes the destination IP in DNS responses, but it does not translate ports. HTTPS clients therefore connect to `PROXY_IP:443`. In Burp Suite, open `Settings > Tools > Proxy`, add or edit a proxy listener, and configure:

- `Bind to port`: `443`.
- `Bind to address`: the local interface represented by `PROXY_IP`, or `All interfaces` on a controlled network.
- `Redirect to port`: `443` when the intercepted application uses HTTPS.

Choose the request handling mode according to how the application connects:

- For Flutter applications or any other client that ignores the device's explicit proxy configuration, enable `Support invisible proxying`. This is required when DNSChef redirects a non-proxy-aware client directly to the Burp listener.
- For applications that use the explicit proxy configured on the device, leave `Support invisible proxying` disabled and use the listener as a normal HTTP proxy.

If Burp cannot bind directly to the privileged port 443, use an operating-system port-forwarding rule from 443 to an unprivileged Burp listener. Make sure the host firewall allows connections from the test device. See PortSwigger's documentation for [proxy listener settings](https://portswigger.net/burp/documentation/desktop/settings/tools/proxy) and [invisible proxying](https://portswigger.net/burp/documentation/desktop/tools/proxy/invisible).

## Strict `--fakedomains` interception

When `--fakedomains` is present, DNSChef applies strict handling to every domain that matches a configured fake record:

| Query | Result for a selected target |
| --- | --- |
| A, AAAA, MX, CNAME or NS with a configured value | Returns the configured fake record |
| HTTPS/TYPE65 | Returns an HTTPS service record advertising `h2` only |
| Known type without a configured value | Returns an empty `NOERROR` response |
| Unknown type | Returns an empty `NOERROR` response |

Queries for domains that do not match a fake record are sent to an upstream resolver normally.

The HTTPS/TYPE65 response uses service priority `1`, target `.` and `alpn=h2`. It intentionally does not advertise `h3` or ECH. This is useful when testing clients that might otherwise select HTTP/3 or encrypted connection metadata and bypass an HTTP/2-oriented interception workflow.

## Reverse filtering with `--truedomains`

Use `--truedomains` to proxy an allowlist normally while forging matching record types for every other domain:

```bash
python3 dnschef.py \
  --port 5353 \
  --fakeip 127.0.0.1 \
  --truedomains api.example.com,*.trusted.example
```

`--fakedomains` and `--truedomains` are mutually exclusive.

## Fake record options

The command line exposes the most common record types:

| Record | Option | Example |
| --- | --- | --- |
| A | `--fakeip` | `--fakeip 192.0.2.1` |
| AAAA | `--fakeipv6` | `--fakeipv6 2001:db8::1` |
| MX | `--fakemail` | `--fakemail mail.example` |
| CNAME | `--fakealias` | `--fakealias alias.example` |
| NS | `--fakens` | `--fakens ns.example` |

Without `--fakedomains` or `--truedomains`, a command-line fake value applies to every query of its corresponding type.

## Configuration files

Use `--file` when different domains need different records or when using record types not exposed as command-line flags:

```ini
[A]
api.example.com=192.0.2.10
*.example.net=192.0.2.20

[AAAA]
api.example.com=2001:db8::10

[TXT]
status.example.com=intercepted

[SRV]
_sip._tcp.example.com=0 5 5060 sip.example.com
```

```bash
python3 dnschef.py --port 5353 --file dnschef.ini
```

The implementation explicitly handles A, AAAA, MX, CNAME, NS, TXT, PTR, SOA, NAPTR, SRV, DNSKEY and RRSIG records. ANY queries return all applicable configured fake records. HTTPS/TYPE65 is generated automatically only for strict `--fakedomains` targets.

The supplied [dnschef.ini](dnschef.ini) contains formatting examples for the complex record types. If a domain is defined both in the file and on the command line, the command-line definition takes precedence.

## Domain matching

Matching is case-insensitive and supports `*` within individual domain labels. For example:

```text
*.example.com
*.*.example.com
*.example.*
```

DNSChef does not check whether a selected domain exists before forging its response.

## Upstream resolvers

By default, IPv4 mode uses `8.8.8.8` and IPv6 mode uses `2001:4860:4860::8888`. Override them with a comma-separated list:

```bash
python3 dnschef.py --nameservers 192.0.2.53,192.0.2.54#5353
```

Each entry supports one of these formats:

```text
HOST
HOST#PORT
HOST#PORT#PROTOCOL
```

`PROTOCOL` may be `udp` or `tcp`:

```bash
python3 dnschef.py --nameservers 192.0.2.53#53#tcp
```

When multiple resolvers are supplied, DNSChef randomly chooses one for each proxied request.

The `--tcp` flag controls the incoming DNS listener. The `#tcp` suffix controls the connection from DNSChef to an upstream resolver. They are independent settings.

## Listener configuration

DNSChef listens on `127.0.0.1:53` over UDP by default.

```bash
# Listen on all IPv4 interfaces
python3 dnschef.py --interface 0.0.0.0

# Listen over TCP
python3 dnschef.py --tcp

# Listen on IPv6
python3 dnschef.py --ipv6 --interface ::

# Use an alternative port
python3 dnschef.py --port 5353
```

Binding to `0.0.0.0` or `::` exposes the DNS service to other hosts. Do this only on a controlled network and with appropriate filtering.

To send device traffic through DNSChef, configure the device or its network to use the host running DNSChef as its DNS server. Ensure that features such as Private DNS, Secure DNS or DNS-over-HTTPS are not bypassing the system DNS configuration during the authorized test.

### iOS certificate trust

When intercepting HTTPS from iOS through Burp Suite, OWASP ZAP or another proxy, installing the proxy CA certificate profile does not automatically enable SSL/TLS trust. If interception fails or the certificate was previously disabled, open:

```text
Settings > General > About > Certificate Trust Settings
```

Under `Enable Full Trust for Root Certificates`, enable the proxy CA certificate again and confirm the warning. If that section does not appear, verify that the CA certificate profile is installed on the device. See Apple's guide on [trusting manually installed certificate profiles](https://support.apple.com/en-gb/102390).

## Logging and debugging

Normal logs use the following format:

```text
(12:34:56) [*] 127.0.0.1: cooking the response of type 'A' for example.com to 127.0.0.1
```

Useful options:

```bash
# Save activity to a file
python3 dnschef.py --logfile dnschef.log

# Show debug details and all request logs
python3 dnschef.py --debug

# Hide the startup banner
python3 dnschef.py --quiet
```

During `--fakedomains` interception, the console shows request logs only for selected targets by default. Warnings, errors and startup messages remain visible. `--debug` disables that console filtering. A logfile keeps full INFO-level request activity and includes DEBUG entries when `--debug` is enabled.

## Running tests

The unit tests cover nameserver parsing, strict HTTPS/TYPE65 responses, strict blocking and `--truedomains` matching:

```bash
python3 -m unittest discover -s tests -v
```

## License and credits

DNSChef was created by Peter Kacherginsky and Marcello Salvati. This maintained fork preserves the original BSD license; see [LICENSE](LICENSE).
