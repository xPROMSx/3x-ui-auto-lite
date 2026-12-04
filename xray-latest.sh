#!/bin/bash
# XRAY AUTO LITE - https://github.com/xPROMSx/Xray-Auto-Lite
# Inherited UI code from 3x-ui Auto Nginx, based on x-ui-pro-refactor by mozaroc
# (github.com/mozaroc/3x-ui-pro), derived from x-ui-pro by GFW4Fun
# (github.com/GFW4Fun/x-ui-pro).
# Copyright (C) 2026 xPROMSx contributors
# Material added by xPROMSx contributors is licensed GPL-3.0-only.
# Inherited material keeps its authors' rights; see THIRD_PARTY_NOTICES.md.
# Additional attribution terms: see docs/NOTICE.md.

MANAGER_VERSION='(dev)'
UI_LANG=en
UI_INTERACTIVE=0

ui_text() {
    local format=$1
    [[ ${UI_LANG:-en} != ru ]] || format=$2
    shift 2
    # Formats are literal UI text; domains, URLs and credentials are arguments.
    # shellcheck disable=SC2059
    printf "$format" "$@"
}

msg_color_enabled() { [[ -t 1 && ${TERM:-dumb} != dumb && ! ${NO_COLOR+x} ]]; }

msg_inf() { if msg_color_enabled; then printf '\e[1;36m%s\e[0m\n' "$1"; else printf '%s\n' "$1"; fi; }

msg_err() { if msg_color_enabled; then printf '\e[1;31m%s\e[0m\n' "$1"; else printf '%s\n' "$1"; fi; }

ui_rule() {
    printf '%s\n' '------------------------------------------------------------'
}

ui_title() {
    printf '\n%s\n' '============================================================'
    if [[ ${3:-} == centered ]]; then
        local title=$1 line centered
        while [[ -n $title ]]; do
            line=${title:0:60}
            printf -v centered '%*s%s' "$(((60 - ${#line}) / 2))" '' "$line"
            msg_inf "$centered"
            title=${title:60}
        done
    else
        msg_inf "  $1"
    fi
    if [[ ${2:-0} == 1 ]]; then ui_back '      © xPROMSx · github.com/xPROMSx/Xray-Auto-Lite'; fi
    printf '%s\n\n' '============================================================'
}

ui_header() {
    ui_title "XRAY AUTO LITE $MANAGER_VERSION" "${2:-0}" centered
    msg_inf "  $1"; ui_rule
}

ui_prompt() {
    ui_rule; ui_text '  Select an option: ' '  Выберите пункт: '
}

ui_back() {
    if [[ -t 1 && ${TERM:-dumb} != dumb && ! ${NO_COLOR+x} ]]; then
        printf '\e[2m%s\e[0m\n' "$1"
    else printf '%s\n' "$1"; fi
}

select_language() {
    local answer
    while true; do
        ui_header 'SELECT LANGUAGE / ВЫБЕРИТЕ ЯЗЫК' 1
        printf '\n  1. English\n  2. Русский\n'
        ui_back '  3. Exit / Выход'
        printf '\n'; ui_rule; printf '  Select / Выбор: '
        IFS= read -r answer || return 1
        case "$answer" in
            1) UI_LANG=en; UI_INTERACTIVE=1; return 0 ;;
            2) UI_LANG=ru; UI_INTERACTIVE=1; return 0 ;;
            3) return 1 ;;
            *) printf 'Invalid selection / Неверный выбор.\n' ;;
        esac
    done
}

# Sourcing this file never installs packages, changes services or accesses the network.
PROJECT_REF="${XRAY_AUTO_REF:-main}"
PROJECT_STABLE_TAG_PATTERN='v(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)'
LITE_STATE_DIR=/etc/xray-auto-lite
LITE_RUN_DIR=/run/xray-auto-lite
GITHUB_RAW=

pin_project_source() {
    local revision=$PROJECT_REF response
    if [[ "$revision" != main && ! "$revision" =~ ^[a-fA-F0-9]{40}$ &&
          ! "$revision" =~ ^$PROJECT_STABLE_TAG_PATTERN$ ]]; then
        msg_err 'Invalid XRAY_AUTO_REF: use main, an exact 40-hex commit SHA, or a stable vMAJOR.MINOR.PATCH tag.'
        return 1
    fi
    if [[ ! "$revision" =~ ^[a-fA-F0-9]{40}$ ]]; then
        response=$(curl -q -fsSL --connect-timeout 10 --max-time 30 \
            "https://api.github.com/repos/xPROMSx/Xray-Auto-Lite/commits/$revision") || {
            msg_err 'Cannot resolve the selected LITE revision.'
            return 1
        }
        revision=$(printf '%s' "$response" | python3 -c 'import json,re,sys; value=json.load(sys.stdin)["sha"]; sys.exit(1) if not isinstance(value,str) or not re.fullmatch("[0-9a-f]{40}",value) else print(value)' 2>/dev/null) || {
            msg_err 'Invalid LITE source revision returned by GitHub.'
            return 1
        }
    fi
    PROJECT_REF=${revision,,}
    GITHUB_RAW="https://raw.githubusercontent.com/xPROMSx/Xray-Auto-Lite/$PROJECT_REF"
}

check_os() {
    local os_id='' os_version='' key value
    while IFS='=' read -r key value || [[ -n "$key" ]]; do
        case "$value" in \"*\"|\'*\') value=${value:1:-1} ;; esac
        case "$key" in ID) os_id=$value ;; VERSION_ID) os_version=$value ;; esac
    done < "${1:-/etc/os-release}"

    case "${os_id}" in
        ubuntu)
            [[ "$os_version" == "24.04" || "$os_version" == "26.04" ]] && return 0
            ;;
        debian)
            [[ "$os_version" == "13" ]] && return 0
            ;;
    esac

    msg_err "$(ui_text 'Unsupported OS: %s %s' 'Неподдерживаемая ОС: %s %s' "$os_id" "$os_version")"
    ui_text '\nThis script supports:\n  Ubuntu 24.04 / 26.04\n  Debian 13\n' '\nПоддерживаемые ОС:\n  Ubuntu 24.04 / 26.04\n  Debian 13\n'
    ui_text '\nPlease reinstall your server with one of the supported OS versions and try again.\n' '\nУстановите на сервер одну из поддерживаемых версий ОС и повторите запуск.\n'
    return 1
}

check_platform() {
    check_os "$@" || return 1
    if [[ $(uname -m) != x86_64 ]]; then
        msg_err "$(ui_text 'Unsupported architecture: amd64 required.' 'Неподдерживаемая архитектура: требуется amd64.')"
        return 1
    fi
}

# One lock for future modifying operations; no historical peers or lock formats.
acquire_stack_lock() {
    local directory=${1:-$LITE_RUN_DIR} path
    path=$directory/operation.lock
    mkdir -p -m 0700 -- "$directory" || return 1
    (umask 077; : >> "$path") || return 1
    exec 9<> "$path" || return 1
    if ! flock -n 9; then
        exec 9>&-
        msg_err "$(ui_text 'Another LITE operation is running.' 'Выполняется другая операция LITE.')"
        return 75
    fi
}

client_management() (
    if [[ ! -r $LITE_STATE_DIR/state.json ]]; then
        ui_text 'No saved connections. Run installation first.\n' 'Нет сохранённых подключений. Сначала выполните установку.\n'
        return 1
    fi
    acquire_stack_lock || return
    python3 /usr/local/lib/xray-auto-lite/clients.py "$UI_LANG"
)

install_stack() (
    local choice role name stage security
    local -a roles=() domains=()
    check_platform || return
    ui_text '\nInstallation fully replaces the existing proxy stack.\n' '\nУстановка полностью заменяет существующий прокси-стек.\n'
    printf '  1. VLESS RAW REALITY Vision\n  2. VLESS XHTTP TLS\n'
    ui_text '  3. Both connections\n  0. Back\n' '  3. Оба подключения\n  0. Назад\n'
    ui_prompt
    IFS= read -r choice || return 1
    case "$choice" in
        0) return 0 ;;
        1) roles=(reality) ;;
        2) roles=(xhttp) ;;
        3) roles=(reality xhttp) ;;
        *) ui_text 'Invalid profile.\n' 'Неверный профиль.\n'; return 1 ;;
    esac
    for role in "${roles[@]}"; do
        ui_text '  %s hostname: ' '  Домен %s: ' "${role^^}"
        IFS= read -r name || return 1
        domains+=("--$role=$name")
    done
    while :; do
        ui_text 'Enhance VPS security? [Y/n]: ' 'Усилить безопасность VPS? [Y/n]: '
        IFS= read -r security || return 1
        case "$security" in
            ''|[Yy]) security=yes; break ;;
            [Nn]) security=no; break ;;
            *) ui_text 'Enter Y or N.\n' 'Введите Y или N.\n' ;;
        esac
    done
    # The manager keeps its terminal input. The install subshell has no more prompts.
    exec </dev/null
    printf '\nLITE phase: operation lock\n'
    acquire_stack_lock || return
    if ! command -v curl >/dev/null || ! command -v python3 >/dev/null ||
        [[ ! -s /etc/ssl/certs/ca-certificates.crt ]]; then
        printf 'LITE phase: bootstrap APT\n'
        apt-get -o Acquire::Retries=3 -o APT::Update::Error-Mode=any update &&
            DEBIAN_FRONTEND=noninteractive apt-get -o DPkg::Lock::Timeout=300 install -y --no-install-recommends \
                ca-certificates curl python3 || return 1
    fi
    printf 'LITE phase: project source\n'
    pin_project_source || return
    stage=$(mktemp -d) || return
    trap 'rm -rf -- "$stage"' EXIT
    curl -q -fsSL --connect-timeout 15 --max-time 180 \
        "https://codeload.github.com/xPROMSx/Xray-Auto-Lite/tar.gz/$PROJECT_REF" \
        -o "$stage/source.tar.gz" || { msg_err "Cannot download LITE source $PROJECT_REF."; return 1; }
    tar -xzf "$stage/source.tar.gz" -C "$stage" --strip-components=1 || return
    python3 "$stage/assets/lite/install.py" "$PROJECT_REF" "$UI_LANG" "--security=$security" "${domains[@]}"
)

manager_menu() {
    local choice
    while true; do
        ui_header "$(ui_text 'MAIN MENU' 'ГЛАВНОЕ МЕНЮ')" 1
        ui_text '\n  1. Install\n  2. Client management\n' '\n  1. Установить\n  2. Управление клиентами\n'
        ui_back "$(ui_text '  0. Exit' '  0. Выход')"
        printf '\n'; ui_prompt
        IFS= read -r choice || return 0
        case "$choice" in
            0) return 0 ;;
            1) install_stack || ui_text 'Installation failed.\n' 'Установка завершилась ошибкой.\n' ;;
            2) client_management || : ;;
            *) ui_text 'Invalid selection.\n' 'Неверный выбор.\n' ;;
        esac
    done
}

entrypoint() {
    if (( $# )) || [[ ! -t 0 || ! -t 1 ]]; then
        printf '%s\n' 'Run the manager interactively without arguments.' >&2
        return 2
    fi
    select_language || return 0
    if (( EUID != 0 )); then
        ui_text 'Run as root.\n' 'Запустите от root.\n' >&2
        return 1
    fi
    manager_menu
}

if [[ ${BASH_SOURCE[0]} == "$0" ]]; then entrypoint "$@"; fi
