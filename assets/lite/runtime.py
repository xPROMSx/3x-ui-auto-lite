"""Shared service, file and rollback operations for LITE."""
from contextlib import contextmanager, closing
import os
from pathlib import Path
import shutil
import socket
import subprocess
import sys
import tempfile
import time

LIB = Path('/usr/local/lib/xray-auto-lite')
STATE = Path('/etc/xray-auto-lite')
RUNTIME = Path('/etc/xray-auto-lite-runtime')
UNIT = Path('/etc/systemd/system/xray-auto-lite.service')
TMPFILES = Path('/etc/tmpfiles.d/xray-auto-lite.conf')
SOCKET_DIR = Path('/run/xray-auto-lite-socket')
SERVICE = 'xray-auto-lite.service'

class CommandError(RuntimeError):
    def __init__(self, component, code, reason=None, output=None):
        self.returncode = code
        self.output = output
        super().__init__(f'{component} failed (exit {code})' + (f': {reason}' if reason else ''))


def run(*args, capture=False, capture_error=False, private=False, env=None, label=None):
    process = subprocess.run(args, text=True, env=env, check=False, stdin=subprocess.DEVNULL,
                             stdout=subprocess.PIPE if capture else subprocess.DEVNULL if private else None,
                             stderr=subprocess.DEVNULL if private else None)
    if process.returncode:
        raise CommandError(label or args[0], process.returncode,
                           output=process.stdout if capture_error else None)
    return process.stdout if capture else None


def write(path, content, mode=0o644, gid=None):
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=path.parent, mode='w', delete=False) as temp:
        candidate = Path(temp.name)
        try:
            temp.write(content)
            temp.flush()
            if gid is not None:
                os.chown(candidate, 0, gid)
            candidate.chmod(mode)
            candidate.replace(path)
        finally:
            candidate.unlink(missing_ok=True)


def active(unit):
    return subprocess.run(['systemctl', 'is-active', '--quiet', unit]).returncode == 0


def systemctl(*args):
    run('systemctl', *args, label='systemctl ' + ' '.join(args))


def remove(path):
    if path.is_dir() and not path.is_symlink():
        shutil.rmtree(path)
    else:
        path.unlink(missing_ok=True)


def wait_xray(domains):
    listeners = {'reality': (socket.AF_INET, ('127.0.0.1', 8443)),
                 'xhttp': (socket.AF_UNIX, '/run/xray-auto-lite-socket/xhttp.sock')}
    for role in domains:
        family, address = listeners[role]
        for _ in range(50):
            if not active(SERVICE):
                raise RuntimeError(f'{SERVICE} exited before opening its {role} listener (see journalctl -u {SERVICE})')
            try:
                with closing(socket.socket(family, socket.SOCK_STREAM)) as conn:
                    conn.settimeout(0.5)
                    conn.connect(address)
                break
            except OSError:
                time.sleep(0.1)
        else:
            raise RuntimeError(f'{SERVICE} did not open its {role} listener at {address}')


@contextmanager
def applying(stage, paths, services=('nginx.service', SERVICE, 'certbot.timer')):
    before = {name: (active(name), subprocess.run(
        ['systemctl', 'is-enabled', '--quiet', name]).returncode == 0) for name in services}
    backups = stage / 'previous'
    backups.mkdir()
    for i, path in enumerate(paths):
        if path.exists() or path.is_symlink():
            run('cp', '-a', '--', path, backups / str(i))
    try:
        yield
    except BaseException:
        def restore(action, operation, *args):
            try:
                operation(*args)
            except Exception as error:
                print(f'XRAY AUTO LITE rollback: {action}: {error}', file=sys.stderr)

        installation = 'nginx.service' in services
        if installation and UNIT.exists():
            restore(f'stop {SERVICE}', systemctl, 'stop', SERVICE)
            if not before[SERVICE][1]:
                restore(f'disable {SERVICE}', systemctl, 'disable', SERVICE)
            restore(f'remove {SOCKET_DIR}', remove, SOCKET_DIR)

        def restore_path(path, backup):
            remove(path)
            if backup.exists() or backup.is_symlink():
                run('cp', '-a', '--', backup, path)

        for i, path in enumerate(paths):
            restore(f'restore {path}', restore_path, path, backups / str(i))
        if installation:
            restore('reload systemd unit definitions', systemctl, 'daemon-reload')
        if installation and TMPFILES.exists():
            restore(f'create runtime directory from {TMPFILES}', run, 'systemd-tmpfiles', '--create', TMPFILES.name)
        for name, (running, enabled) in before.items():
            try:
                present = subprocess.run(['systemctl', 'cat', name], stdout=subprocess.DEVNULL,
                                         stderr=subprocess.DEVNULL).returncode == 0
            except OSError as error:
                print(f'XRAY AUTO LITE rollback: inspect {name}: {error}', file=sys.stderr)
                continue
            if present:
                action = 'enable' if enabled else 'disable'
                restore(f'{action} {name}', systemctl, action, name)
                action = 'restart' if running else 'stop'
                restore(f'{action} {name}', systemctl, action, name)
        raise


def check_xray(binary, config, state, assets):
    checked = subprocess.run([binary, 'run', '-test', '-config', config],
                             text=True, capture_output=True,
                             env={**os.environ, 'XRAY_LOCATION_ASSET': str(assets)})
    if checked.returncode:
        reason = next((line for line in (checked.stdout + checked.stderr).splitlines()
                       if line.startswith('Failed to start:')), 'see Xray config validation')
        secrets = ([client['uuid'] for client in state['clients']]
                   + [state.get('reality', {}).get(key) for key in ('private_key', 'public_key', 'short_id')]
                   + [state.get('xhttp', {}).get('path')])
        for secret in filter(None, secrets):
            reason = reason.replace(secret, '[private]')
        raise CommandError('Xray staged config.json', checked.returncode, reason)
