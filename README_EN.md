<div align="center">

[🇷🇺 Русский](README.md) · 🇬🇧 **English**

<h1><img src="docs-site/assets/readme/lite-header-en.svg" alt="XRAY AUTO LITE. Your personal proxy server on a VPS" width="900"></h1>

**REALITY · XHTTP · WARP · SECURITY · UPDATE · BACKUP / RESTORE**

[![Support](https://img.shields.io/badge/Support-Donate-EA4AAA?style=for-the-badge)](#support-development)

[📣 Telegram](https://t.me/promsdev) · [📦 Releases](https://github.com/xPROMSx/Xray-Auto-Lite/releases) · [🐛 Issues](https://github.com/xPROMSx/Xray-Auto-Lite/issues)

</div>

> [!WARNING]
> **This project is under development. Installation is not available yet.** Do not run the installer from this repository on a VPS. Installation commands and LITE documentation will be published with the first stable release.

**XRAY AUTO LITE** is a free [Xray-core](https://github.com/XTLS/Xray-core) installer for running your own proxy on a VPS. No web panel or database. Choose one or two hostnames, set up the connections you need, and manage the server over SSH.

<a id="why-this-project"></a>

## ✨ Why this project?

LITE is designed for a personal proxy that is easy to maintain without unnecessary components. The first release is planned to include:

- **Three installation profiles.** One hostname with VLESS RAW REALITY Vision or VLESS XHTTP TLS; two hostnames with both connections.
- **Simple management.** An English and Russian terminal menu for creating, disabling, enabling and removing clients.
- **Connection links and subscriptions.** VLESS links, RAW, JSON and Clash / Mihomo subscriptions with QR codes for compatible apps.
- **Modern Nginx Stable.** Native HTTP/2 reverse proxying, complete cover websites and automatic Let's Encrypt certificate renewal.
- **Cloudflare WARP MASQUE.** Optional routing of Russian resources through WARP using Xray itself.
- **Security and maintenance.** Private service ports, preserved SSH access, optional enhanced security with automatic OS and Nginx updates, Update and Backup / Restore.
- **Telegram Web Proxy Manager compatibility.** Run a separate Telegram proxy on the same VPS, sharing Nginx but using its own hostname.

The project is completely free, with no paid feature restrictions or mandatory subscriptions.

<p align="center">
<a href="docs/SUPPORT.en.md"><img src="docs-site/assets/readme/support.png" alt="Support development: help fund test VPS servers, maintenance and documentation." width="586"></a>
</p>

<a id="installation"></a>
<a id="quick-start"></a>

## 🚀 Getting started

The first stable release is planned for a clean VPS with root SSH access and one or two hostnames pointing to it. Target systems are Ubuntu 24.04 LTS, Ubuntu 26.04 LTS and Debian 13 (amd64). Final requirements and installation commands will be published after acceptance testing.

LITE is not an upgrade or recovery path for 3X-UI AUTO NGINX installations. It is an independent project with its own installation and backup format.

<a id="connection-profiles"></a>

## 🚀 Connection profiles

| Profile | Hostnames | Connections |
| --- | --- | --- |
| REALITY | 1 | VLESS RAW REALITY Vision |
| XHTTP | 1 | VLESS XHTTP TLS (HTTP/2, stream-one) |
| REALITY + XHTTP | 2 | Both connections |

The manager will display connection links and QR codes after setup. In the two-hostname profile, each client's subscription will include both connections. RAW, JSON and Clash / Mihomo formats are intended for compatible client apps.

<a id="security"></a>

## 🔐 Security

Baseline security is required: Xray will run as a dedicated unprivileged user, subscriptions will use HTTPS, and internal service ports will remain private. Firewall configuration must preserve existing SSH access.

Enhanced security will be offered during installation, including SSH brute-force protection (Fail2ban) and automatic OS security and Nginx Stable updates.

<a id="cover-sites"></a>

## 🌐 Cover website

The installer will publish a complete website on each selected hostname and automatically issue and renew Let's Encrypt certificates. Official Nginx Stable will serve the website without Docker or additional web servers.

<a id="installation-vs-update"></a>
<a id="backup-restore"></a>

## 💾 Backup / Restore and Update

The manager will create backups, restore LITE installations and update compatible installations in place. Backups contain sensitive client data and private keys; keep a secure copy off the VPS.

<a id="telemt-web-manager"></a>

## ✈️ Telegram Web Proxy Manager

[Telegram Web Proxy Manager](https://github.com/xPROMSx/telegram-web-proxy-manager) is an independent companion project for a personal Telegram WEB proxy, with HTTPS, a cover website and safe updates. LITE is being developed to coexist with it on a single VPS. TWPM remains optional and is managed separately.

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
