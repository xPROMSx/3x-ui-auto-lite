<div align="center">

[🇷🇺 Русский](README.md) · 🇬🇧 **English**

<img src="docs-site/assets/readme/architecture-en.png" alt="XRAY AUTO LITE. Your personal proxy server on a VPS. One or two domains, lightweight stack, updates and VPS security." width="900">

<h1 align="center">XRAY AUTO LITE</h1>

<h2>Automated Xray-core and Nginx installation on a VPS</h2>

<p>VLESS REALITY Vision · VLESS XHTTP TLS · Nginx</p>

[![Install](https://img.shields.io/badge/Install-E28A23?style=for-the-badge)](#installation)
[![Update](https://img.shields.io/badge/Update-287F78?style=for-the-badge)](#installation-vs-update)
[![Support](https://img.shields.io/badge/Support-Donate-EA4AAA?style=for-the-badge)](#support-development)

[![Downloads](https://img.shields.io/github/downloads/xPROMSx/Xray-Auto-Lite/total?label=Downloads)](https://github.com/xPROMSx/Xray-Auto-Lite/releases)
[![Ubuntu](https://img.shields.io/badge/Ubuntu-24.04%20%7C%2026.04-E95420?logo=ubuntu&logoColor=white)](#installation)
[![Debian](https://img.shields.io/badge/Debian-13-A81D33?logo=debian&logoColor=white)](#installation)

[📣 Telegram](https://t.me/promsdev) · [📦 Releases](https://github.com/xPROMSx/Xray-Auto-Lite/releases) · [🐛 Issues](https://github.com/xPROMSx/Xray-Auto-Lite/issues)

</div>

**XRAY AUTO LITE** is a free, lightweight [Xray-core](https://github.com/XTLS/Xray-core) installer for running your own proxy server on a VPS. It uses Xray and Nginx without a web panel, database or Docker. Use one domain for REALITY or XHTTP, or two for both connections. The installer sets up VPS security, certificates and routing, and a terminal-based manager handles ongoing maintenance.

If you need a full-featured 3X-UI web panel, use [**3X-UI AUTO NGINX**](https://github.com/xPROMSx/3x-ui-auto-nginx).

> [!IMPORTANT]
> **Download the [latest manager](#download-manager) before installing, updating or managing your server.** Running a previously downloaded file does not update it. On an existing LITE installation, choose **4 - Update**, not **1 - Install**.

<a id="why-this-project"></a>

## ✨ Why this project?

- **Lightweight stack.** Xray-core and Nginx without a web panel, database or containers. Fewer background processes and components to maintain.
- **One or two domains.** Choose VLESS RAW REALITY Vision or VLESS XHTTP TLS on one domain, or both connections on two domains sharing TCP port 443.
- **Secure by default.** Xray runs as a dedicated unprivileged user, internal service ports stay private, and subscriptions are served over HTTPS.
- **VPS protection.** A firewall preserves SSH access. Enhanced security, enabled by default, adds Fail2ban, encrypted DNS and automatic security updates for the OS and Nginx.
- **Updates without reinstalling.** Get the latest manager, Xray-core and GeoIP / GeoSite databases while retaining settings, certificates and client data.
- **Easy client management.** English and Russian terminal menus, VLESS links, QR codes, and RAW, JSON and Clash / Mihomo subscriptions.
- **Modern Nginx Stable.** Native HTTP/2 reverse proxying, complete cover websites, and automatic Let's Encrypt certificate issuance and renewal.
- **Preconfigured routing.** Blocks BitTorrent, access to private networks, and Russian IP addresses and domains according to the routing rules.
- **Telegram Web Proxy Manager.** Run a separate Telegram proxy on the same VPS.

The project is completely free, with no paid feature restrictions or mandatory subscriptions.

<p align="center">
<a href="docs/SUPPORT.en.md"><img src="docs-site/assets/readme/support.png" alt="Support development: help fund test VPS servers, maintenance and documentation." width="586"></a>
</p>

<a id="installation"></a>
<a id="quick-start"></a>
<a id="download-manager"></a>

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

To manage clients or reopen the manager, download the latest version using the same command:

```bash
curl -fL https://github.com/xPROMSx/Xray-Auto-Lite/releases/latest/download/xray-latest.sh -o xray-latest.sh && bash xray-latest.sh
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

Connect to the VPS over SSH as root and download the latest manager:

```bash
curl -fL https://github.com/xPROMSx/Xray-Auto-Lite/releases/latest/download/xray-latest.sh -o xray-latest.sh && bash xray-latest.sh
```

Select **4 - Update**. The manager downloads the latest stable version and updates Xray-core and the GeoIP / GeoSite databases, retaining settings, certificates and client data. No reinstallation is needed.

Backup, restore, WARP and uninstall through the manager are planned for future releases.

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
