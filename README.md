<div align="center">

🇷🇺 **Русский** · [🇬🇧 English](README_EN.md)

<img src="docs-site/assets/readme/architecture-ru.png" alt="XRAY AUTO LITE. Личный прокси-сервер на вашем VPS. Один или два домена, лёгкий стек, обновления и защита VPS." width="900">

<h1 align="center">XRAY AUTO LITE</h1>

<h2>Автоматическая установка Xray-core и Nginx на VPS</h2>

<p>VLESS REALITY Vision · VLESS XHTTP TLS · Nginx</p>

[![Установить](https://img.shields.io/badge/%D0%A3%D1%81%D1%82%D0%B0%D0%BD%D0%BE%D0%B2%D0%B8%D1%82%D1%8C-E28A23?style=for-the-badge)](#installation)
[![Обновить](https://img.shields.io/badge/%D0%9E%D0%B1%D0%BD%D0%BE%D0%B2%D0%B8%D1%82%D1%8C-287F78?style=for-the-badge)](#installation-vs-update)
[![Поддержать проект](https://img.shields.io/badge/%D0%9F%D0%BE%D0%B4%D0%B4%D0%B5%D1%80%D0%B6%D0%B0%D1%82%D1%8C_%D0%BF%D1%80%D0%BE%D0%B5%D0%BA%D1%82-EA4AAA?style=for-the-badge)](#support-development)

[![Downloads](https://img.shields.io/github/downloads/xPROMSx/Xray-Auto-Lite/total?label=Downloads)](https://github.com/xPROMSx/Xray-Auto-Lite/releases)
[![Ubuntu](https://img.shields.io/badge/Ubuntu-24.04%20%7C%2026.04-E95420?logo=ubuntu&logoColor=white)](#installation)
[![Debian](https://img.shields.io/badge/Debian-13-A81D33?logo=debian&logoColor=white)](#installation)

[📣 Telegram-канал](https://t.me/promsdev) · [📦 Релизы](https://github.com/xPROMSx/Xray-Auto-Lite/releases) · [🐛 Обратная связь](https://github.com/xPROMSx/Xray-Auto-Lite/issues)

</div>

**XRAY AUTO LITE** - бесплатный лёгкий установщик [Xray-core](https://github.com/XTLS/Xray-core) для личного прокси-сервера на VPS. В основе Xray и Nginx, без веб-панели, базы данных и Docker. Достаточно одного домена для REALITY или XHTTP, либо двух для обоих подключений. Установщик настраивает защиту VPS, сертификаты и маршрутизацию, а дальнейшее обслуживание выполняется через консольный менеджер.

Если вам нужна полноценная панель управления 3X-UI, используйте [**3X-UI AUTO NGINX**](https://github.com/xPROMSx/3x-ui-auto-nginx).

> [!IMPORTANT]
> **Перед установкой, обновлением и управлением скачивайте [актуальный менеджер](#download-manager).** Запуск ранее сохранённого файла не обновляет его. На уже работающем VPS для обновления выбирайте пункт **4 - Обновление**, а не **1 - Установить**.

<a id="why-this-project"></a>

## ✨ Почему этот проект?

- **Лёгкий стек.** Небольшой набор компонентов: Xray-core и Nginx без панели, базы данных и контейнеров. Меньше служебных процессов и компонентов для обслуживания.
- **Один или два домена.** Выберите VLESS RAW REALITY Vision или VLESS XHTTP TLS на одном домене, либо оба подключения на двух доменах через общий порт TCP 443.
- **Безопасность по умолчанию.** Xray работает от отдельного непривилегированного пользователя, служебные порты закрыты, подписки доступны по HTTPS.
- **Защита VPS.** Firewall с сохранением SSH-доступа. Расширенная защита (включена по умолчанию) добавляет Fail2ban, шифрование DNS-запросов и автоматические обновления безопасности ОС и Nginx.
- **Обновление без переустановки.** Получайте актуальные версии менеджера, Xray-core и баз GeoIP / GeoSite, сохраняя настройки, сертификаты и данные клиентов.
- **Удобное управление клиентами.** Менеджер на русском и английском, VLESS-ссылки, QR-коды, подписки RAW, JSON и Clash / Mihomo.
- **Современный Nginx Stable.** Нативное проксирование HTTP/2, полноценные сайты-прикрытия с автоматическим получением и продлением сертификатов Let's Encrypt.
- **Готовая маршрутизация.** Блокировка BitTorrent, доступа к частным сетям и российских IP-адресов и доменов согласно правилам маршрутизации.
- **Telegram Web Proxy Manager.** Возможность разместить отдельный Telegram-прокси на том же VPS.

Проект полностью бесплатный. Все функции доступны без обязательных подписок и платных ограничений.

<p align="center">
<a href="docs/SUPPORT.md"><img src="docs-site/assets/readme/support.png" alt="Поддержите развитие проекта. Ваша поддержка помогает оплачивать тестовые VPS, проверять новые версии компонентов, выпускать новые функции и поддерживать документацию." width="586"></a>
</p>

<a id="installation"></a>
<a id="quick-start"></a>
<a id="download-manager"></a>

## 🚀 Первый запуск

**Поддерживаемые операционные системы:**

- Ubuntu 24.04 LTS
- Ubuntu 26.04 LTS
- Debian 13

Архитектура: x86-64 (amd64).

Понадобится VPS с root-доступом по SSH, один или два домена с DNS-записями, указывающими на сервер, и доступные TCP-порты 80 и 443.

> [!WARNING]
> Используйте выделенный VPS. Чистая установка полностью заменяет существующий прокси-стек и удаляет его данные. Миграция из 3X-UI AUTO NGINX не поддерживается.

Подключитесь к VPS по SSH от пользователя root и выполните:

```bash
curl -fL https://github.com/xPROMSx/Xray-Auto-Lite/releases/latest/download/xray-latest.sh -o xray-latest.sh && bash xray-latest.sh
```

Команда скачивает последний опубликованный стабильный релиз. Для установки требуется наличие стабильной версии в разделе [Релизы](https://github.com/xPROMSx/Xray-Auto-Lite/releases). Если на сервере нет curl, предварительно установите его командой `apt-get update && apt-get install -y curl`.

Выберите пункт **Установить**, нужный профиль, введите домены и следуйте инструкциям менеджера. После установки менеджер покажет ссылки и подписки первого клиента. QR-коды доступны в пункте **Управление клиентами**.

Для управления клиентами и повторного запуска менеджера скачивайте актуальную версию той же командой:

```bash
curl -fL https://github.com/xPROMSx/Xray-Auto-Lite/releases/latest/download/xray-latest.sh -o xray-latest.sh && bash xray-latest.sh
```

<a id="connection-profiles"></a>

## 🚀 Профили подключения

| Профиль | Домены | Подключения |
| --- | --- | --- |
| REALITY | 1 | VLESS RAW REALITY Vision |
| XHTTP | 1 | VLESS XHTTP TLS (HTTP/2, stream-one) |
| REALITY + XHTTP | 2 | Оба подключения |

В комбинированном профиле оба подключения используют один порт TCP 443. Подписка клиента содержит оба подключения. RAW, JSON и Clash / Mihomo предназначены для совместимых клиентских приложений.

<a id="security"></a>

## 🔐 Безопасность

Xray работает от отдельного непривилегированного пользователя. Подписки доступны по HTTPS, внутренние служебные порты закрыты. Настройка firewall сохраняет действующий SSH-доступ.

При установке предлагается расширенная безопасность, которая включена по умолчанию:

- Защита SSH от перебора с помощью Fail2ban.
- Автоматические обновления безопасности ОС и Nginx Stable.
- DNS-over-TLS для шифрования DNS-запросов.
- Настройка файла подкачки при необходимости.

<a id="cover-sites"></a>

## 🌐 Сайт-прикрытие

Установщик размещает полноценный сайт на каждом выбранном домене, автоматически получает и продлевает сертификаты Let's Encrypt.

Используется официальный Nginx Stable с нативной поддержкой проксирования HTTP/2. Дополнительные веб-серверы не требуются.

<a id="installation-vs-update"></a>
<a id="backup-restore"></a>

## 🔄 Обновление

Подключитесь к VPS по SSH от пользователя root и скачайте актуальный менеджер:

```bash
curl -fL https://github.com/xPROMSx/Xray-Auto-Lite/releases/latest/download/xray-latest.sh -o xray-latest.sh && bash xray-latest.sh
```

Выберите пункт **4 - Обновление**. Менеджер загрузит последнюю стабильную версию, обновит Xray-core и базы GeoIP / GeoSite, сохранив настройки, сертификаты и данные клиентов. Повторная установка не требуется.

Резервное копирование, восстановление, WARP и удаление через менеджер планируются в следующих версиях.

<a id="telemt-web-manager"></a>

## ✈️ Telegram Web Proxy Manager

[Telegram Web Proxy Manager](https://github.com/xPROMSx/telegram-web-proxy-manager) - отдельный проект для собственного Telegram WEB-прокси с HTTPS и сайтом-прикрытием.

XRAY AUTO LITE позволяет установить TWPM на том же VPS с общим Nginx и отдельным доменом. TWPM устанавливается по желанию и обслуживается независимо. Совместная установка поддерживается на Ubuntu 24.04 LTS и Ubuntu 26.04 LTS.

## 📚 Полезные гайды по VPS и 3x-ui

- [Настройка SSH-ключей](https://xpromsx.github.io/3x-ui-auto-nginx/guides/ssh-keys/)
- [Добавление исходящего подключения в 3x-ui](https://xpromsx.github.io/3x-ui-auto-nginx/guides/import-reality/)
- [Правила маршрутизации в 3x-ui](https://xpromsx.github.io/3x-ui-auto-nginx/guides/routing/)

Это общие руководства по работе с VPS и панелью 3x-ui, с примерами из другого проекта. Не используйте их как инструкцию по установке LITE.

## 🤝 Происхождение и авторы

XRAY AUTO LITE разрабатывается [xPROMSx](https://github.com/xPROMSx) как самостоятельный проект. Проект использует [XTLS/Xray-core](https://github.com/XTLS/Xray-core) напрямую и опирается на опыт 3X-UI AUTO NGINX. Права авторов сторонних компонентов и существующие лицензии сохраняются.

Собственные разработки и изменения xPROMSx распространяются под [GNU GPL-3.0-only](LICENSE). Copyright (C) 2026 xPROMSx contributors. Область действия лицензии, происхождение кода и сведения о сторонних компонентах приведены в [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).

**© xPROMSx · [github.com/xPROMSx/Xray-Auto-Lite](https://github.com/xPROMSx/Xray-Auto-Lite)**

При распространении нашего кода сохраняйте авторство, видимую атрибуцию и обозначайте модифицированные версии. Полные условия: [docs/NOTICE.md](docs/NOTICE.md).

<a id="windows-flag-emojis"></a>

## 🖥️ Флаги стран в Windows 11

Если при открытии панели **3x-ui** в **Chrome, Edge или Brave** на Windows 11 вместо флагов стран отображаются буквенные коды (`FI`, `DE`, `US`), воспользуйтесь нашим небольшим проектом [**Flag Emojis Windows Installer**](https://github.com/xPROMSx/flag-emojis-windows-installer). Он помогает вернуть отображение флагов, сохраняет оригинальный шрифт Windows и имеет возможность отката.

<a id="-поддержать-разработку"></a>
<a id="-support-development"></a>
<a id="support-development"></a>
<a id="️-support-development"></a>

## ❤️ Поддержать разработку

XRAY AUTO LITE и его документация полностью бесплатны. Работа над проектом включает разработку функций, проверки на разных ОС и реальных VPS, исправление ошибок, обновление компонентов и подготовку руководств. Поддержка пользователей помогает продолжать эту работу.

<div align="center">

[![Поддержать через СБП](https://img.shields.io/badge/%D0%9F%D0%BE%D0%B4%D0%B4%D0%B5%D1%80%D0%B6%D0%B0%D1%82%D1%8C_%D1%87%D0%B5%D1%80%D0%B5%D0%B7_%D0%A1%D0%91%D0%9F-EA4AAA?style=for-the-badge)](https://pay.cloudtips.ru/p/9f240c8b)
[![Поддержать через Tribute](https://img.shields.io/badge/%D0%9F%D0%BE%D0%B4%D0%B4%D0%B5%D1%80%D0%B6%D0%B0%D1%82%D1%8C_%D1%87%D0%B5%D1%80%D0%B5%D0%B7_Tribute-356FA8?style=for-the-badge)](https://web.tribute.tg/d/S0p)
[![Все способы](https://img.shields.io/badge/%D0%92%D1%81%D0%B5_%D1%81%D0%BF%D0%BE%D1%81%D0%BE%D0%B1%D1%8B_%D0%BF%D0%BE%D0%B4%D0%B4%D0%B5%D1%80%D0%B6%D0%BA%D0%B8-355A78?style=for-the-badge)](docs/SUPPORT.md)

</div>

- **Россия:** СБП, Мир, приложение банка через CloudTips.
- **Другие страны:** Tribute (банковская карта).
- **Криптовалюта:** [USDT, USDC, GRAM и Bitcoin](docs/SUPPORT.md#cryptocurrency).

Если сейчас не можете поддержать финансово, [поставьте Star](https://github.com/xPROMSx/Xray-Auto-Lite), поделитесь проектом или сообщите об ошибке. Спасибо всем, кто помогает развивать XRAY AUTO LITE.

<div align="center">

**Ваш VPS. Ваши подключения. Ваш личный прокси-сервер.**

[Релизы](https://github.com/xPROMSx/Xray-Auto-Lite/releases) · [Ошибки](https://github.com/xPROMSx/Xray-Auto-Lite/issues) · [Telegram](https://t.me/promsdev)

</div>
