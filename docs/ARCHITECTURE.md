# Architecture

**Development status:** XRAY AUTO LITE is under development. The foundation is not an installable or verified LITE release. The approved target is below.

## Approved v1.0.0 target

- Xray-core directly, without 3x-ui, SQLite, a web panel or a separate subscription service. Supported target systems: Ubuntu 24.04/26.04 LTS and Debian 13, amd64 only. No Debian 12, migration/adoption of AUTO NGINX installations or compatibility with its archives. Installation unconditionally rebuilds the proxy stack on a dedicated VPS, without detection-based refusal or YES confirmation for previous proxy installations. Preserve unrelated resources and SSH.
- Three profiles: one hostname for VLESS RAW REALITY Vision, one hostname for VLESS XHTTP TLS (HTTP/2, stream-one), or two separate hostnames for both. One installer; only the selected components. No profile/domain switching in v1.0.0.
- Official nginx.org Stable only. Native HTTP/2 reverse proxy (`proxy_http_version 2`), not `grpc_pass`. Nginx Stream routes by SNI over TCP/443, Stream-to-HTTPS uses loopback TCP, HTTPS-to-Xray uses a Unix socket. Preserve the REALITY cover/fallback and shared TWPM routing boundaries; do not take ownership of TWPM resources. TWPM menu integration if straightforward, otherwise compatibility only.
- Certbot/Let's Encrypt and static cover sites. Baseline security: private data, unprivileged Xray service, closed internal listeners, preserved SSH access. Enhanced Security offered by default: Fail2ban, unattended OS security updates and automatic updates of official Nginx Stable. Adapt existing protected DNS mechanisms only where compatible.
- RU/EN terminal manager. A single authoritative private JSON state and shared config generation/apply path, not parallel databases or independently editable generated configs. Add/delete/enable/disable clients, display VLESS links and locally generated QR codes. Static RAW, JSON and Clash/Mihomo HTTPS subscriptions with separate secret URLs; one subscription per format per client includes all installed transports. Validate with actual compatible clients.
- Native Xray WARP MASQUE, offered at installation with Yes as default. Reuse the existing Russian resource routing rules; preserve registration credentials and don't silently bypass WARP on failure. Only built-in routing in v1.0.0. Arbitrary rules and cascade are future features, not prebuilt abstractions.
- Update to project-verified Xray versions and geodata, preserving identities and subscriptions. Minimal Backup/Restore with own archive identity, private data and integrity checks; validate config and preserve previous working service state on failure.
- Keep proven AUTO NGINX mechanisms only where relevant, use upstream implementations where licensing permits, and avoid speculative abstractions. No incoming HTTP/3, AGH, AWG, Hysteria2, WebSocket, Trojan, CDN, cascades, custom routing editor, web diagnostics, quotas, traffic statistics or panel. Verify unresolved compatibility during implementation/acceptance rather than repeating network benchmarks.


## Current foundation

- `xray-latest.sh` retains the bilingual terminal UI. It has no installation action yet. Sourcing it has no system or network side effects.
- `XRAY_AUTO_REF` selects `main`, an exact commit SHA or a stable tag. Resolve to one SHA before fetching project assets; never fall back per file. LITE uses `/etc/xray-auto-lite` and `/run/xray-auto-lite` (shared fd-9 operation lock).
- Only active LITE tests run in CI. The legacy manager, panel-bound helpers, tests and workflows remain available in the [original snapshot](https://github.com/xPROMSx/Xray-Auto-Lite/tree/e15eae411671d6ea069f67f29bad8f40cbdcf897). Reuse applicable mechanisms and adapt their relevant tests when implementing each feature; no historical compatibility layer.
