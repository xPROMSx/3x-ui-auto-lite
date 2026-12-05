<div align="center">

[🇷🇺 Русский](README.md) · 🇬🇧 **English**

<h1><img src="docs-site/assets/readme/lite-header-en.svg" alt="XRAY AUTO LITE. Your personal proxy server on a VPS" width="900"></h1>

**REALITY · XHTTP · SECURITY · UPDATE · TWPM**

[![Support](https://img.shields.io/badge/Support-Donate-EA4AAA?style=for-the-badge)](#support-development)

[📣 Telegram](https://t.me/promsdev) · [📦 Releases](https://github.com/xPROMSx/Xray-Auto-Lite/releases) · [🐛 Issues](https://github.com/xPROMSx/Xray-Auto-Lite/issues)

</div>

**XRAY AUTO LITE** is a free [Xray-core](https://github.com/XTLS/Xray-core) installer for running your own proxy on a VPS. No web panel, database or Docker. Choose one or two hostnames, configure the connections you need, and manage the server through a terminal menu.

<a id="why-this-project"></a>

## ✨ Why this project?

- **Three installation profiles.** VLESS RAW REALITY Vision, VLESS XHTTP TLS, or both connections on the same VPS.
- **Simple management.** An English and Russian terminal menu for creating, viewing, enabling, disabling and removing clients.
- **Connection links and subscriptions.** VLESS links, RAW, JSON and Clash / Mihomo subscriptions, and QR codes for compatible client apps.
- **Modern Nginx Stable.** Native HTTP/2 reverse proxying, complete cover websites and automatic Let's Encrypt certificate renewal.
- **Preconfigured routing.** Blocks BitTorrent, access to private networks, and Russian IP addresses and domains according to routing rules.
- **Security.** Xray runs as an unprivileged user and internal service ports stay private. Optional enhanced security includes SSH protection and automatic updates.
- **Easy updates.** Update the manager, Xray-core and routing databases while retaining client data.
- **Telegram Web Proxy Manager compatibility.** Run a separate Telegram proxy on the same VPS.

The project is completely free, with no paid feature restrictions or mandatory subscriptions.

<p align="center">
<a href="docs/SUPPORT.en.md"><img src="docs-site/assets/readme/support.png" alt="Support development: help fund test VPS servers, maintenance and documentation." width="586"></a>
</p>

<a id="installation"></a>
<a id="quick-start"></a>

## 🚀 Getting started

**Supported operating systems:**

- Ubuntu 24.04 LTS
- Ubuntu 26.04 LTS
- Debian 13

Architecture: x86-64 (amd64).

You need a VPS with root SSH access, one or two hostnames with DNS records pointing to it, and accessible TCP ports 80 and 443.

> [!WARNING]
> Use a dedicated VPS. A clean installation replaces the existing proxy stack and removes its data. Migration from 3X-UI AUTO NGINX is not supported.

Connect to the VPS over SSH as root and run:

```bash
curl -fL https://github.com/xPROMSx/Xray-Auto-Lite/releases/latest/download/xray-latest.sh -o xray-latest.sh && bash xray-latest.sh
```

The command downloads the latest published stable release. Installation requires a stable version to be available in [Releases](https://github.com/xPROMSx/Xray-Auto-Lite/releases). If curl is not installed, run `apt-get update && apt-get install -y curl` first.

Select **Install**, choose a connection profile, enter your hostnames and follow the manager's prompts. After installation, the manager displays the first client's links and subscriptions. QR codes are available under **Client management**.

To open the manager again, run:

```bash
xray-auto-lite
```

<a id="connection-profiles"></a>

## 🚀 Connection profiles

| Profile | Hostnames | Connections |
| --- | --- | --- |
| REALITY | 1 | VLESS RAW REALITY Vision |
| XHTTP | 1 | VLESS XHTTP TLS (HTTP/2, stream-one) |
| REALITY + XHTTP | 2 | Both connections |

In the combined profile, both connections share TCP port 443. Each client's subscription includes both connections. RAW, JSON and Clash / Mihomo formats are intended for compatible client apps.

<a id="security"></a>

## 🔐 Security

Xray runs as a dedicated unprivileged user. Subscriptions are served over HTTPS and internal service ports remain private. Firewall configuration preserves existing SSH access.

Enhanced security is offered during installation and enabled by default:

- SSH brute-force protection with Fail2ban.
- Automatic OS security and Nginx Stable updates.
- DNS-over-TLS to encrypt DNS queries.
- Swap file setup when needed.

<a id="cover-sites"></a>

## 🌐 Cover website

The installer deploys a complete website on each selected hostname and automatically issues and renews Let's Encrypt certificates.

Official Nginx Stable provides native HTTP/2 reverse proxying. No additional web servers are required.

<a id="installation-vs-update"></a>
<a id="backup-restore"></a>

## 🔄 Update

Open the manager as root:

```bash
xray-auto-lite
```

Select **Update**. The manager downloads the latest stable version and updates Xray-core and the GeoIP / GeoSite databases, retaining settings, certificates and client data. No reinstallation is needed.

Backup, restore, WARP and uninstall are planned for future releases.

<a id="telemt-web-manager"></a>

## ✈️ Telegram Web Proxy Manager

[Telegram Web Proxy Manager](https://github.com/xPROMSx/telegram-web-proxy-manager) is an independent companion project for running a personal Telegram web proxy with HTTPS and a cover website.

XRAY AUTO LITE lets you install TWPM on the same VPS, sharing Nginx while using a separate hostname. TWPM is optional and managed independently. This setup is supported on Ubuntu 24.04 LTS and Ubuntu 26.04 LTS.

## 📚 VPS and 3x-ui guides

- [SSH key setup (Russian)](https://xpromsx.github.io/3x-ui-auto-nginx/guides/ssh-keys/)
- [Adding an outbound connection (Russian)](https://xpromsx.github.io/3x-ui-auto-nginx/guides/import-reality/)
- [3x-ui routing rules (Russian)](https://xpromsx.github.io/3x-ui-auto-nginx/guides/routing/)

These are general VPS and 3x-ui guides, with examples from a different project. They are not LITE installation instructions.

## 🤝 Credits

XRAY AUTO LITE is developed by [xPROMSx](https://github.com/xPROMSx) as an independent project. It uses [XTLS/Xray-core](https://github.com/XTLS/Xray-core) directly and builds on experience from 3X-UI AUTO NGINX. Third-party authors retain their rights and existing licenses.

Original xPROMSx developments and modifications are offered under [GNU GPL-3.0-only](LICENSE). Copyright (C) 2026 xPROMSx contributors. License scope, code provenance and third-party notices are documented in [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).

**© xPROMSx · [github.com/xPROMSx/Xray-Auto-Lite](https://github.com/xPROMSx/Xray-Auto-Lite)**

When redistributing our code, retain authorship and visible attribution, and identify modified versions as such. Full terms: [docs/NOTICE.md](docs/NOTICE.md).

<a id="windows-flag-emojis"></a>

## 🖥️ Country flags on Windows 11

If you see two-letter country codes (`FI`, `DE`, `US`) instead of flags when opening the **3x-ui** panel in **Chrome, Edge, or Brave** on Windows 11, try our small companion project [**Flag Emojis Windows Installer**](https://github.com/xPROMSx/flag-emojis-windows-installer). It restores flag emoji display, preserves the original Windows font, and lets you roll back the change.

<a id="support-development"></a>

## ❤️ Support Development

If you find this project useful, you can voluntarily support its continued development. The project and its features remain free regardless of donations.

- **🌍 International:** [Support via Tribute (bank card)](https://web.tribute.tg/d/S0p)
- **🇷🇺 Russia:** [Support via SBP / Mir (bank app)](https://pay.cloudtips.ru/p/9f240c8b)
- [All donation methods](docs/SUPPORT.en.md) — including USDT, USDC, and Bitcoin.

<div align="center">

**Your VPS. Your connections. Your own proxy server.**

⭐ If you like the project, consider giving it a [Star on GitHub](https://github.com/xPROMSx/Xray-Auto-Lite). It helps others discover the project.

[Releases](https://github.com/xPROMSx/Xray-Auto-Lite/releases) · [Issues](https://github.com/xPROMSx/Xray-Auto-Lite/issues) · [Telegram](https://t.me/promsdev)

</div>
