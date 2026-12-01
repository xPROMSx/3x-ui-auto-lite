<div align="center">

[🇷🇺 Русский](README.md) · 🇬🇧 **English**

<h1><img src="docs-site/assets/readme/lite-header-en.svg" alt="3X-UI AUTO LITE. A lightweight proxy server for your VPS" width="900"></h1>

**REALITY · XHTTP · WARP · SECURITY · UPDATE · BACKUP / RESTORE**

[![Support](https://img.shields.io/badge/Support-Donate-EA4AAA?style=for-the-badge)](#support-development)

[📣 Telegram](https://t.me/promsdev) · [📦 Releases](https://github.com/xPROMSx/3x-ui-auto-lite/releases) · [🐛 Issues](https://github.com/xPROMSx/3x-ui-auto-lite/issues)

</div>

> [!WARNING]
> **This project is under development. Installation is not available yet.** Do not run the installer from this repository on a VPS. Installation commands and LITE documentation will be published with the first stable release.

**3X-UI AUTO LITE** is a free installer for [3x-ui](https://github.com/MHSanaei/3x-ui) and Xray, designed to make running a personal proxy straightforward. The core setup will use one VPS and one hostname, with two connection types, HTTPS, automatic certificate renewal, and a single maintenance menu.

<a id="why-this-project"></a>

## ✨ Why this project?

LITE focuses on a manageable personal proxy rather than a large collection of additional services. The first release is planned to include:

- **One hostname, two connection types.** VLESS RAW REALITY Vision and VLESS XHTTP for everyday use.
- **Simple management.** The 3x-ui panel, client creation, subscription links, health checks and server details in one manager.
- **VPS security.** SSH brute-force protection, firewall configuration, encrypted system DNS and automatic security updates.
- **A complete cover website.** A multi-page site with navigation, articles and illustrations instead of a default placeholder.
- **Backup and updates.** Backup / Restore and in-place Update, with data preservation and recovery checks.
- **Optional Cloudflare WARP.** Route selected traffic through WARP when needed.
- **Telegram Web Proxy Manager compatibility.** Run a separate Telegram proxy on the same VPS, sharing Nginx but using its own hostname.

The project is completely free, with no paid feature restrictions or mandatory subscriptions.

<p align="center">
<a href="docs/SUPPORT.en.md"><img src="docs-site/assets/readme/support.png" alt="Support development: help fund test VPS servers, maintenance and documentation." width="586"></a>
</p>

<a id="installation"></a>
<a id="quick-start"></a>

## 🚀 Getting started

The first stable release is planned for a clean installation on a supported Ubuntu VPS with root SSH access and a hostname pointing to the server. Supported systems and exact requirements will be published after testing.

LITE is not an upgrade or recovery path for 3X-UI AUTO NGINX installations. It is an independent project with its own installation and backup format.

<a id="connection-profiles"></a>

## 🚀 Connection profiles

| Connection | Purpose |
| --- | --- |
| **VLESS RAW REALITY Vision** | Primary connection using REALITY and XTLS Vision |
| **VLESS XHTTP** | Alternative transport on the same hostname |

Native RAW and JSON subscriptions, along with Clash / Mihomo subscriptions, are planned. Choose a compatible client and switch between the two connection types.

<a id="security"></a>

## 🔐 Security

Security is a required part of the LITE installation. The panel and subscriptions will use HTTPS, with internal service ports kept private. Firewall configuration must preserve existing SSH access.

<a id="cover-sites"></a>

## 🌐 Cover website

The installer will publish a complete website on the main hostname and automatically issue and renew the Let's Encrypt certificate. Nginx will serve the website without Docker or additional web servers.

<a id="installation-vs-update"></a>
<a id="backup-restore"></a>

## 💾 Backup / Restore and Update

The manager will create backups, restore LITE installations and update compatible installations in place. Backups contain sensitive client data and private keys; keep a secure copy off the VPS.

<a id="telemt-web-manager"></a>

## ✈️ Telegram Web Proxy Manager

[Telegram Web Proxy Manager](https://github.com/xPROMSx/telegram-web-proxy-manager) is an independent companion project for a personal Telegram WEB proxy, with HTTPS, a cover website and safe updates. LITE is being developed to coexist with it on a single VPS. TWPM remains optional and is managed separately.

## 📚 3x-ui guides

- [SSH key setup (Russian)](https://xpromsx.github.io/3x-ui-auto-nginx/guides/ssh-keys/)
- [Adding an outbound connection (Russian)](https://xpromsx.github.io/3x-ui-auto-nginx/guides/import-reality/)
- [3x-ui routing rules (Russian)](https://xpromsx.github.io/3x-ui-auto-nginx/guides/routing/)

These are general VPS and 3x-ui guides, with examples from a different project. They are not LITE installation instructions.

## 🤝 Credits

3X-UI AUTO LITE is developed by [xPROMSx](https://github.com/xPROMSx) as an independent project. The panel is provided by [MHSanaei/3x-ui](https://github.com/MHSanaei/3x-ui). Third-party authors retain their rights and existing licenses.

Original xPROMSx developments and modifications are offered under [GNU GPL-3.0-only](LICENSE). Copyright (C) 2026 xPROMSx contributors. License scope, code provenance and third-party notices are documented in [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).

**© xPROMSx · [github.com/xPROMSx/3x-ui-auto-lite](https://github.com/xPROMSx/3x-ui-auto-lite)**

When redistributing our code, retain authorship and visible attribution, and identify modified versions as such. Full terms: [docs/NOTICE.md](docs/NOTICE.md).

<a id="windows-flag-emojis"></a>

## 🖥️ Country flags on Windows 11

If you see two-letter country codes (`FI`, `DE`, `US`) instead of flags when opening the **3x-ui** panel in **Chrome, Edge, or Brave** on Windows 11, try our small companion project [**Flag Emojis Windows Installer**](https://github.com/xPROMSx/flag-emojis-windows-installer). It restores flag emoji display, preserves the original Windows font, and lets you roll back the change.

<a id="support-development"></a>

## ❤️ Support Development

If you find this project useful, you can voluntarily support its continued development. The project and all its features remain free and open source, regardless of donations.

- **🌍 International:** [Support via Tribute (bank card)](https://web.tribute.tg/d/S0p)
- **🇷🇺 Russia:** [Support via SBP / Mir (bank app)](https://pay.cloudtips.ru/p/9f240c8b)
- [All donation methods](docs/SUPPORT.en.md) — including USDT, USDC, and Bitcoin.

<div align="center">

**One hostname. Two connections. Your own proxy server.**

⭐ If you like the project, consider giving it a [Star on GitHub](https://github.com/xPROMSx/3x-ui-auto-lite). It helps others discover the project.

[Releases](https://github.com/xPROMSx/3x-ui-auto-lite/releases) · [Issues](https://github.com/xPROMSx/3x-ui-auto-lite/issues) · [Telegram](https://t.me/promsdev)

</div>
