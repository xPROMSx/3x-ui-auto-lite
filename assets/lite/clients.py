"""Manage LITE clients and their static subscriptions."""
import json
import os
from pathlib import Path
import secrets
import subprocess
import sys
import tempfile
import uuid

from config import save_state, xray_config
from connections import SUBSCRIPTION_ROOT, links, subscription_payloads, subscription_urls
from runtime import LIB, STATE, RUNTIME, SERVICE, applying, check_xray, remove, systemctl, wait_xray, write
from ui import error as msg_error, muted, ok, paint, rule, title


def new_client(name, clients):
    name = name.strip()
    if not name or not name.isprintable() or any(c['name'] == name for c in clients):
        raise ValueError('Client name must be printable, nonempty and unique')
    return {'name': name, 'uuid': str(uuid.uuid4()), 'enabled': True,
            'subscription_token': secrets.token_hex(24)}


def write_subscriptions(state, client, gid, payloads=None):
    folder = SUBSCRIPTION_ROOT / client['subscription_token']
    if not client['enabled']:
        remove(folder)
        return
    folder.mkdir(mode=0o750, parents=True, exist_ok=True)
    os.chown(folder, 0, gid)
    folder.chmod(0o750)
    if payloads is None:
        payloads = subscription_payloads(state, client)
    for name, payload in payloads.items():
        write(folder / name, payload, 0o640, gid)


def initialize_subscriptions(state, gid):
    remove(SUBSCRIPTION_ROOT)
    SUBSCRIPTION_ROOT.mkdir(mode=0o750, parents=True)
    os.chown(SUBSCRIPTION_ROOT, 0, gid)
    SUBSCRIPTION_ROOT.chmod(0o750)
    for client in state['clients']:
        write_subscriptions(state, client, gid)


def apply_client(state, client, deleting=False):
    gid = SUBSCRIPTION_ROOT.stat().st_gid
    payloads = {} if deleting else subscription_payloads(state, client)
    with tempfile.TemporaryDirectory(prefix='xray-lite-client-') as directory:
        stage = Path(directory)
        candidate = stage / 'config.json'
        save_state(candidate, xray_config(state))
        check_xray(LIB / 'xray', candidate, state, LIB)
        with applying(stage, [RUNTIME / 'config.json', STATE / 'state.json', SUBSCRIPTION_ROOT], (SERVICE,)):
            runtime_gid = RUNTIME.stat().st_gid
            write(RUNTIME / 'config.json', candidate.read_text(), 0o640, runtime_gid)
            systemctl('restart', SERVICE)
            wait_xray(role for role in ('reality', 'xhttp') if role in state)
            if deleting:
                remove(SUBSCRIPTION_ROOT / client['subscription_token'])
            else:
                write_subscriptions(state, client, gid, payloads)
            save_state(STATE / 'state.json', state)


def menu(language):
    ru = language == 'ru'
    def say(en, russian):
        return russian if ru else en
    def prompt(en, russian):
        return input(say(en, russian))
    def listing(state):
        title(say('CLIENTS', 'КЛИЕНТЫ'))
        for i, client in enumerate(state['clients'], 1):
            status = paint(say('enabled', 'включён'), '32;1') if client['enabled'] else paint(say('disabled', 'отключён'), '33;1')
            print(f"  {i}. {client['name']} — {status}")
    def choose(state):
        listing(state)
        number = prompt('Client number (0: back): ', 'Номер клиента (0: назад): ')
        if not number.isdecimal() or not 1 <= int(number) <= len(state['clients']):
            return None
        return state['clients'][int(number) - 1]
    def show(state, client):
        title(say(f"CLIENT: {client['name']}", f"КЛИЕНТ: {client['name']}"))
        if not client['enabled']:
            print(paint(say('Client is disabled.', 'Клиент отключён.'), '33;1'))
            return
        connections = []
        for role, value in zip((role for role in ('reality', 'xhttp') if role in state), links(state, client)):
            name = say('VLESS REALITY Vision', 'VLESS REALITY Vision') if role == 'reality' else say('VLESS XHTTP + TLS', 'VLESS XHTTP + TLS')
            connections.append((name, value))
        rule()
        print(paint(say('CONNECTIONS', 'ПОДКЛЮЧЕНИЯ'), '38;5;166;1'))
        for i, (name, value) in enumerate(connections, 1):
            print(f'  {paint(str(i), "38;5;166;1")} {paint(name, "38;5;166;1")}')
            print(f'  {value}')
        subscriptions = list(subscription_urls(state, client).items())
        values = connections[:]
        if subscriptions:
            rule()
            print(paint(say('SUBSCRIPTIONS', 'ПОДПИСКИ'), '38;5;166;1'))
            labels = {'raw.txt': 'RAW', 'xray.json': 'Xray JSON', 'clash.yaml': 'Clash'}
            subscription_values = [(f"{labels.get(name, name)} {say('subscription', 'подписка')}", value)
                                   for name, value in subscriptions]
            values.extend(subscription_values)
            for i, (name, value) in enumerate(subscription_values, len(connections) + 1):
                print(f'  {paint(str(i), "38;5;166;1")} {paint(name, "38;5;166;1")}')
                print(f'  {value}')
        rule()
        while True:
            selection = prompt('QR number (0: back): ', 'Номер QR (0: назад): ')
            if not selection.isdecimal() or selection == '0':
                break
            if 1 <= int(selection) <= len(values):
                subprocess.run(['qrencode', '-t', 'ANSIUTF8', '-o', '-'],
                               input=values[int(selection)-1][1].encode(), check=True)
    while True:
        title(say('CLIENT MANAGEMENT', 'УПРАВЛЕНИЕ КЛИЕНТАМИ'))
        print(say('  1. List clients\n  2. Add client\n  3. Show connections and subscriptions\n  4. Enable client\n  5. Disable client\n  6. Delete client',
                  '  1. Список клиентов\n  2. Добавить клиента\n  3. Показать подключения и подписки\n  4. Включить клиента\n  5. Отключить клиента\n  6. Удалить клиента'))
        print(muted(say('  0. Back', '  0. Назад')))
        rule()
        action = prompt('Select an option: ', 'Выберите пункт: ')
        if action == '0':
            return
        try:
            state = json.loads((STATE / 'state.json').read_text())
            if action == '1':
                listing(state)
            elif action == '2':
                client = new_client(prompt('Client name: ', 'Имя клиента: '), state['clients'])
                state['clients'].append(client)
                apply_client(state, client)
                ok(say(f"Client {client['name']} added and enabled.", f"Клиент {client['name']} добавлен и включён."))
                show(state, client)
            elif action in ('3', '4', '5', '6'):
                client = choose(state)
                if client is None:
                    continue
                if action == '3':
                    show(state, client)
                elif action == '6':
                    answer = prompt(f"Delete {client['name']}? [y/N]: ", f"Удалить {client['name']}? [y/N]: ")
                    if answer.lower() == 'y':
                        state['clients'].remove(client)
                        apply_client(state, client, deleting=True)
                        ok(say(f"Client {client['name']} deleted.", f"Клиент {client['name']} удалён."))
                else:
                    enabled = action == '4'
                    if client['enabled'] != enabled:
                        client['enabled'] = enabled
                        apply_client(state, client)
                    ok(say(f"Client {client['name']} {'enabled' if enabled else 'disabled'}.",
                           f"Клиент {client['name']} {'включён' if enabled else 'отключён'}."))
        except OSError as error:
            error_message = say('Client operation failed', 'Ошибка операции с клиентом') + f': {type(error).__name__} errno={error.errno}'
            msg_error(error_message)
        except (ValueError, RuntimeError, subprocess.SubprocessError) as error:
            msg_error(say('Client operation failed', 'Ошибка операции с клиентом') + f': {error}')


if __name__ == '__main__':
    try:
        menu(sys.argv[1])
    except (EOFError, KeyboardInterrupt):
        pass
