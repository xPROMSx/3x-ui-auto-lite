<div align="center">

🇷🇺 **Русский** · [🇬🇧 English](README_EN.md)

<h1><img src="docs-site/assets/readme/lite-header-ru.svg" alt="XRAY AUTO LITE. Личный прокси-сервер на вашем VPS" width="900"></h1>

**REALITY · XHTTP · WARP · SECURITY · UPDATE · BACKUP / RESTORE**

[![Поддержать проект](https://img.shields.io/badge/%D0%9F%D0%BE%D0%B4%D0%B4%D0%B5%D1%80%D0%B6%D0%B0%D1%82%D1%8C_%D0%BF%D1%80%D0%BE%D0%B5%D0%BA%D1%82-EA4AAA?style=for-the-badge)](#support-development)

[📣 Telegram-канал](https://t.me/promsdev) · [📦 Релизы](https://github.com/xPROMSx/Xray-Auto-Lite/releases) · [🐛 Обратная связь](https://github.com/xPROMSx/Xray-Auto-Lite/issues)

</div>

> [!WARNING]
> **Проект находится в разработке. Установка пока недоступна.** Не запускайте установщик из этого репозитория на VPS. Команды установки и документация LITE появятся после выпуска первой стабильной версии.

**XRAY AUTO LITE** - бесплатный установщик [Xray-core](https://github.com/XTLS/Xray-core) для личного прокси-сервера на VPS. Без веб-панели и базы данных. Выберите один или два домена, настройте подходящие подключения и управляйте сервером через SSH.

<a id="why-this-project"></a>

## ✨ Почему этот проект?

LITE создаётся для тех, кому нужен свой прокси-сервер с удобным обслуживанием без лишних компонентов. В первой версии планируются:

- **Три профиля установки.** Один домен с VLESS RAW REALITY Vision или VLESS XHTTP TLS; два домена с обоими подключениями.
- **Простое управление.** Консольный менеджер на русском и английском языках: создание, отключение, включение и удаление клиентов.
- **Готовые подключения и подписки.** VLESS-ссылки, RAW, JSON и Clash / Mihomo с QR-кодами для импорта в совместимые приложения.
- **Современный Nginx Stable.** Нативное проксирование HTTP/2, полноценные сайты-прикрытия и автоматическое продление сертификатов Let's Encrypt.
- **Cloudflare WARP MASQUE.** Опциональная маршрутизация российских ресурсов через WARP средствами Xray.
- **Безопасность и обслуживание.** Закрытые служебные порты, сохранение SSH-доступа, расширенная защита с автоматическими обновлениями ОС и Nginx, Update и Backup / Restore.
- **Совместимость с Telegram Web Proxy Manager.** Отдельный Telegram-прокси на том же VPS с общим Nginx и собственным доменом.

Проект полностью бесплатный. Все функции будут доступны без обязательных подписок и платных ограничений.

<p align="center">
<a href="docs/SUPPORT.md"><img src="docs-site/assets/readme/support.png" alt="Поддержите развитие проекта. Ваша поддержка помогает оплачивать тестовые VPS, проверять новые версии компонентов, выпускать новые функции и поддерживать документацию." width="586"></a>
</p>

<a id="installation"></a>
<a id="quick-start"></a>

## 🚀 Первый запуск

Для первой стабильной версии планируется чистая установка на VPS с root-доступом по SSH и одним или двумя доменами, указывающими на сервер. Целевые ОС: Ubuntu 24.04 LTS, Ubuntu 26.04 LTS и Debian 13 (amd64). Окончательные требования и команды установки появятся после приёмки.

LITE не предназначен для обновления или восстановления установок 3X-UI AUTO NGINX. Это самостоятельный проект со своим форматом установки и резервного копирования.

<a id="connection-profiles"></a>

## 🚀 Профили подключения

| Профиль | Домены | Подключения |
| --- | --- | --- |
| REALITY | 1 | VLESS RAW REALITY Vision |
| XHTTP | 1 | VLESS XHTTP TLS (HTTP/2, stream-one) |
| REALITY + XHTTP | 2 | Оба подключения |

После установки менеджер покажет ссылки и QR-коды. В профиле с двумя доменами подписка клиента будет содержать оба подключения. RAW, JSON и Clash / Mihomo предназначены для совместимых клиентских приложений.

<a id="security"></a>

## 🔐 Безопасность

Базовая безопасность обязательна: Xray будет работать от отдельного непривилегированного пользователя, подписки будут доступны по HTTPS, внутренние служебные порты останутся закрыты. Firewall не должен нарушать действующий SSH-доступ.

Расширенная безопасность будет предлагаться при установке и включать защиту SSH от перебора паролей (Fail2ban) и автоматические обновления безопасности ОС и Nginx Stable.

<a id="cover-sites"></a>

## 🌐 Сайт-прикрытие

Установщик будет размещать полноценный сайт на каждом выбранном домене, автоматически получать и продлевать сертификат Let's Encrypt. Для обслуживания будет использоваться официальный Nginx Stable; дополнительные веб-серверы и Docker не требуются.

<a id="installation-vs-update"></a>
<a id="backup-restore"></a>

## 💾 Backup / Restore и Update

Менеджер позволит создавать резервные копии, восстанавливать установки LITE и обновлять совместимую установку без переустановки VPS. Резервные копии содержат приватные ключи и данные клиентов: храните их в безопасном месте вне сервера.

<a id="telemt-web-manager"></a>

## ✈️ Telegram Web Proxy Manager

[Telegram Web Proxy Manager](https://github.com/xPROMSx/telegram-web-proxy-manager) - отдельный проект для собственного Telegram WEB-прокси с HTTPS, сайтом-прикрытием и безопасным обновлением. LITE разрабатывается с учётом совместной работы обоих проектов на одном VPS. TWPM не входит в обязательный состав установки и обслуживается отдельно.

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
