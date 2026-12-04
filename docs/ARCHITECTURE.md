# Architecture

**Development status:** XRAY AUTO LITE is under development. The first installer is subject to CI and clean-VPS acceptance before any release.

## Installation and state

The bilingual root manager in `xray-latest.sh` offers REALITY, XHTTP or both. It asks for one DNS hostname per selected transport and requires two distinct hostnames in the combined profile. Public DNS for those names must point at the VPS before HTTP-01. Installation replaces the proxy stack on a dedicated VPS. It removes the known previous panel and Xray service files and leaves foreign certificate lineages, ACME accounts and shared SNI fragments in place. Sourcing the shell script has no installation or network side effects.

The installer resolves `XRAY_AUTO_REF` to one commit and downloads the assets at that SHA. The Xray binary and geodata come from the same official release archive and are checked with a single SHA256. APT installs Nginx from the signed nginx.org Stable repository. The supported platforms are Ubuntu 24.04 and 26.04 LTS and Debian 13 on amd64.

`/etc/xray-auto-lite/state.json` is the authoritative root-only record. It contains the source SHA, selected profile, the clients and only the selected transports' credentials, domains, cover selections and lineages. The installed `xray-auto-lite` manager reads this state to manage clients and show their connections and individual static subscriptions. Each active client has one UUID shared across its installed transports and a separate subscription token. The service reads a generated config under `/etc/xray-auto-lite-runtime`, readable by root and the dedicated, unprivileged Xray account. systemd restarts Xray on failure. Startup errors go to the local journal and Xray access logging is disabled. The Nginx worker can reach the XHTTP socket through its group on the setgid runtime directory. It cannot read the Xray config or installation state.

## Traffic and certificates

- Nginx Stream listens on public TCP/443 and routes by SNI. It includes `stream-sni.d/*.conf` inside the map and `stream-upstreams.d/*.conf` inside Stream. LITE retains the existing main configuration and its administrative settings and includes. It retires known AUTO NGINX vhosts and the old router while keeping the files in the shared extension directories.
- REALITY RAW Vision listens on loopback TCP/8443. Stream sends PROXY protocol, and Xray uses PROXY v1 to reach the HTTPS target on loopback TCP/9443. Nginx can connect to that same target when the connection to Xray fails. An Xray process that accepts TCP and then stalls can still interrupt the request.
- XHTTP terminates TLS with HTTP/2 on loopback TCP/7443. Nginx replaces the incoming forwarded address headers and proxies HTTP/2 without buffering to the socket. Xray accepts forwarded client IPs on that socket. The client link specifies `stream-one`, and the server uses `stream-up`.
- Nginx serves generated cover sites with custom 404 pages. On TCP/80, HTTP-01 serves from the dedicated webroot and other paths redirect to HTTPS. Certbot uses a LITE lineage per hostname and reuses a valid certificate. The vendor timer runs renewal and the LITE deploy hook tests and reloads Nginx for LITE lineages.
- Each Nginx candidate is tested with the live shared includes before publication. A failed application restores the saved application files and the affected service states. The rollback stops and disables a newly created Xray unit before restoring files. Package changes and removal of the previous proxy executables precede this boundary.
- UFW preserves existing rules and allows public TCP/80 and TCP/443. On an inactive firewall, SSH rules precede activation. If the SSH ports cannot be confirmed, the installer warns and leaves the firewall inactive. Xray uses a direct outbound with basic private address and BitTorrent rules.

Static RAW, Xray JSON and Clash subscriptions are served by Nginx over HTTPS from a root-owned directory readable by its worker group. Client operations validate a staged Xray configuration and roll back the runtime, state and subscriptions on failure; they restart only Xray. QR codes are generated locally. Update, Backup/Restore and profile changes are outside this installer. CI tests the requested transports and shared include contract. Clean-VPS acceptance is separate from CI.
