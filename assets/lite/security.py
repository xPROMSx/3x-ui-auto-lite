"""Optional host security, applied independently after the proxy is operational.

Copyright (C) 2026 xPROMSx contributors
SPDX-License-Identifier: GPL-3.0-only
Adapted from 3x-ui Auto Nginx assets/security/managed.py and x-ui-latest.sh.
See THIRD_PARTY_NOTICES.md and docs/NOTICE.md.
"""
from contextlib import contextmanager
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import time

from runtime import active, remove, run, systemctl, write
from ui import error as ui_error, ok, step, warn

DOT_SERVERS = ('1.1.1.1#one.one.one.one', '1.0.0.1#one.one.one.one',
               '8.8.8.8#dns.google', '8.8.4.4#dns.google')
DOT = '''[Resolve]
DNS=
DNS=%s
FallbackDNS=
Domains=
Domains=~.
DNSOverTLS=yes
DNSSEC=no
LLMNR=no
MulticastDNS=no
Cache=yes
DNSStubListener=yes
''' % ' '.join(DOT_SERVERS)
DNS_POLICY = Path('/etc/systemd/resolved.conf.d/90-xray-auto-lite.conf')
RESOLV = Path('/etc/resolv.conf')
JAIL = Path('/etc/fail2ban/jail.d/90-xray-auto-lite.local')
APT_POLICY = Path('/etc/apt/apt.conf.d/99zz-xray-auto-lite')
APT_PIN = Path('/etc/apt/preferences.d/xray-auto-lite-nginx')
SWAP = Path('/swapfile')
FSTAB = Path('/etc/fstab')
APT_TIMERS = ('apt-daily.timer', 'apt-daily-upgrade.timer')
APT_SERVICES = ('apt-daily.service', 'apt-daily-upgrade.service', 'unattended-upgrades.service')
APT_UNITS = APT_TIMERS + APT_SERVICES
APT_MASKS = {'masked': (), 'masked-runtime': ('--runtime',)}


def mask_path(unit, mask):
    return Path('/run/systemd/system' if mask == 'masked-runtime' else '/etc/systemd/system') / unit


def unit_state(unit):
    result = subprocess.run(['systemctl', 'is-enabled', unit], text=True, stdout=subprocess.PIPE,
                            stderr=subprocess.DEVNULL, check=False)
    return result.stdout.strip()


def enabled(unit):
    return subprocess.run(['systemctl', 'is-enabled', '--quiet', unit],
                          stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL).returncode == 0


@contextmanager
def rollback(paths, services, apt_state=None):
    """Restore only this component's files and service states after a failure."""
    before = {unit: (active(unit), enabled(unit)) for unit in services}
    if apt_state is not None:
        for unit in APT_UNITS:
            masks = []
            for mask in APT_MASKS:
                path = mask_path(unit, mask)
                if path.is_symlink() and os.readlink(path) == '/dev/null':
                    masks.append(mask)
            apt_state[unit] = {'active': active(unit), 'enabled': unit_state(unit), 'masks': masks}
    with tempfile.TemporaryDirectory(prefix='lite-security-') as directory:
        saved = Path(directory)
        for index, path in enumerate(paths):
            if path.exists() or path.is_symlink():
                run('cp', '-a', '--', path, saved / str(index))
        try:
            yield
        except Exception as original:
            errors = []
            for index, path in enumerate(paths):
                try:
                    remove(path)
                    backup = saved / str(index)
                    if backup.exists() or backup.is_symlink():
                        path.parent.mkdir(parents=True, exist_ok=True)
                        run('cp', '-a', '--', backup, path)
                    if apt_state is not None:
                        if backup.is_symlink():
                            if not path.is_symlink() or os.readlink(path) != os.readlink(backup):
                                raise RuntimeError(f'{path} symlink rollback not verified')
                        elif backup.exists():
                            if not path.is_file() or path.read_bytes() != backup.read_bytes():
                                raise RuntimeError(f'{path} file rollback not verified')
                        elif path.exists() or path.is_symlink():
                            raise RuntimeError(f'{path} should be absent after rollback')
                except Exception as error:
                    errors.append(f'{path}: {error}')
            for unit, (was_active, was_enabled) in before.items():
                if apt_state is not None:
                    state = apt_state[unit]
                    underlying = state.get('underlying', state['enabled'])
                    if underlying in APT_MASKS:
                        continue
                    try:
                        if underlying == 'enabled':
                            systemctl('enable', unit)
                        elif underlying == 'enabled-runtime':
                            systemctl('disable', unit)
                            systemctl('enable', '--runtime', unit)
                        elif underlying == 'disabled':
                            systemctl('disable', unit)
                        systemctl('start' if state['active'] else 'stop', unit)
                        if unit_state(unit) != underlying or active(unit) != state['active']:
                            raise RuntimeError(f'{unit} timer state not restored')
                    except Exception as error:
                        errors.append(f'{unit}: {error}')
                    continue
                try:
                    if subprocess.run(['systemctl', 'cat', unit], stdout=subprocess.DEVNULL,
                                      stderr=subprocess.DEVNULL).returncode == 0:
                        systemctl('enable' if was_enabled else 'disable', unit)
                        systemctl('restart' if was_active else 'stop', unit)
                except Exception as error:
                    errors.append(f'{unit}: {error}')
            if apt_state is not None:
                for unit, state in apt_state.items():
                    for mask in reversed(state['masks']):
                        try:
                            systemctl('mask', *APT_MASKS[mask], unit)
                        except Exception as error:
                            errors.append(f'{unit} restore {mask}: {error}')
                    if state['masks']:
                        try:
                            restored = unit_state(unit)
                            if restored != state['masks'][0]:
                                raise RuntimeError(f'{unit} mask expected {state["masks"][0]}, got {restored}')
                            for mask in state['masks']:
                                path = mask_path(unit, mask)
                                if not path.is_symlink() or os.readlink(path) != '/dev/null':
                                    raise RuntimeError(f'{unit} {mask} link not restored at {path}')
                        except Exception as error:
                            errors.append(str(error))
            if errors:
                raise RuntimeError(f'{original}; rollback failed: {"; ".join(errors)}') from original
            raise RuntimeError(f'{original}; previous files and service states restored') from original


def nginx_origin(policy, os_id, codename):
    lines = policy.splitlines()
    source = f'https://nginx.org/packages/{os_id} '
    for index, line in enumerate(lines[:-1]):
        if source not in line or not lines[index + 1].lstrip().startswith('release '):
            continue
        fields = dict(part.split('=', 1) for part in lines[index + 1].strip()[8:].split(',') if '=' in part)
        if all(fields.get(key) == value for key, value in
               (('o', 'nginx'), ('l', 'nginx'), ('a', 'stable'), ('n', codename), ('c', 'nginx'))):
            return ','.join(f'{name}={fields[key]}' for name, key in
                            (('origin', 'o'), ('label', 'l'), ('archive', 'a'),
                             ('codename', 'n'), ('component', 'c'))) + ',site=nginx.org'
    raise RuntimeError(f'APT nginx Stable {codename}: signed source metadata not found in apt-cache policy')


def apt_config(os_id, nginx):
    if os_id == 'ubuntu':
        origin = 'origin=Ubuntu,archive=${distro_codename}-security'
    elif os_id == 'debian':
        origin = 'origin=Debian,label=Debian-Security,codename=${distro_codename}-security'
    else:
        raise ValueError(f'Unsupported OS security origin: {os_id}')
    return '''APT::Periodic::Enable "1";
APT::Periodic::Update-Package-Lists "1";
APT::Periodic::Unattended-Upgrade "1";
Unattended-Upgrade::Automatic-Reboot "true";
Unattended-Upgrade::Automatic-Reboot-WithUsers "true";
Unattended-Upgrade::Automatic-Reboot-Time "03:30";
Unattended-Upgrade::Origins-Pattern { "%s"; "%s"; };
''' % (origin, nginx)


def configure_apt(apt):
    info = dict((key, value.strip('"')) for line in Path('/etc/os-release').read_text().splitlines()
                if '=' in line for key, value in [line.split('=', 1)])
    os_id, codename = info['ID'], info['VERSION_CODENAME']
    apt_state = {}
    with rollback((APT_POLICY, APT_PIN), APT_TIMERS, apt_state):
        apt('install', '-y', '--no-install-recommends', 'unattended-upgrades')
        for unit in APT_UNITS:
            state = unit_state(unit)
            for mask, flags in APT_MASKS.items():
                if state == mask:
                    masks = apt_state.setdefault(unit, {'masks': []})['masks']
                    if mask not in masks:
                        masks.append(mask)
                    systemctl('unmask', *flags, unit)
                    state = unit_state(unit)
            apt_state.setdefault(unit, {'masks': []})['underlying'] = state
        nginx = nginx_origin(run('apt-cache', 'policy', capture=True), os_id, codename)
        write(APT_POLICY, apt_config(os_id, nginx))
        write(APT_PIN, 'Package: nginx\nPin: origin nginx.org\nPin-Priority: 900\n')
        for timer in APT_TIMERS:
            systemctl('enable', '--now', timer)
        settings = (('REBOOT', 'Unattended-Upgrade::Automatic-Reboot', 'true'),
                    ('USERS', 'Unattended-Upgrade::Automatic-Reboot-WithUsers', 'true'),
                    ('TIME', 'Unattended-Upgrade::Automatic-Reboot-Time', '03:30'))
        effective = run('apt-config', 'shell', *(item for name, key, _ in settings for item in (name, key)),
                        capture=True).splitlines()
        for name, key, value in settings:
            if f"{name}='{value}'" not in effective:
                raise RuntimeError(f'APT effective setting missing: {key} {value}')
        policy = run('apt-config', 'dump', capture=True)
        if 'origin=nginx,label=nginx,archive=stable' not in policy:
            raise RuntimeError('APT effective origin missing: origin=nginx,label=nginx,archive=stable')
        for timer in APT_TIMERS:
            state = unit_state(timer)
            if state != 'enabled' or not active(timer):
                raise RuntimeError(f'{timer}: enable state {state}, active {active(timer)}')
        for service in APT_SERVICES:
            state = run('systemctl', 'show', service, '-p', 'LoadState', '--value', capture=True).strip()
            if state != 'loaded':
                raise RuntimeError(f'{service}: LoadState {state}')


def ssh_settings(ssh_ports):
    effective = run('sshd', '-T', capture=True)
    listen = run('systemctl', 'show', 'ssh.socket', '-p', 'Listen', '--value', capture=True) if active('ssh.socket') else None
    return ssh_ports(os.environ.get('SSH_CONNECTION', ''), listen, effective), effective


def configure_fail2ban(apt, ssh_ports, language):
    ports, effective = ssh_settings(ssh_ports)
    policy = dict(line.split(' ', 1) for line in effective.splitlines() if ' ' in line)
    methods = policy.get('authenticationmethods', 'any')
    if (methods == 'any' or any(m in methods for m in ('password', 'keyboard-interactive'))) and (
            policy.get('passwordauthentication') == 'yes' or policy.get('kbdinteractiveauthentication') == 'yes'):
        warn('Разрешён вход SSH по паролю; политика SSH не менялась.' if language == 'ru' else
             'SSH password authentication is enabled; SSH policy was not changed.')
    if not JAIL.exists() and active('fail2ban.service'):
        status = subprocess.run(['fail2ban-client', 'status', 'sshd'], stdout=subprocess.DEVNULL,
                                stderr=subprocess.DEVNULL)
        if status.returncode == 0:
            return 'existing SSH jail preserved'
    with rollback((JAIL,), ('fail2ban.service',)):
        apt('install', '-y', '--no-install-recommends', 'fail2ban', 'python3-systemd', 'nftables')
        write(JAIL, '[sshd]\nenabled = true\nbackend = systemd\nbanaction = nftables-multiport\n'
              'maxretry = 5\nfindtime = 30m\nbantime = 7d\nport = ' + ','.join(map(str, ports)) + '\n')
        run('fail2ban-client', '-t')
        systemctl('enable', '--now', 'fail2ban.service')
        systemctl('restart', 'fail2ban.service')
        for attempt in range(10):
            ready = subprocess.run(['fail2ban-client', 'status', 'sshd'], stdout=subprocess.DEVNULL,
                                   stderr=subprocess.DEVNULL).returncode == 0
            if ready:
                break
            if attempt == 9:
                raise RuntimeError('fail2ban sshd jail did not become ready')
            time.sleep(1)
        for key, value in (('maxretry', '5'), ('findtime', '1800'), ('bantime', '604800')):
            if run('fail2ban-client', 'get', 'sshd', key, capture=True).strip() != value:
                raise RuntimeError(f'fail2ban sshd {key} is not {value}')
        dump = run('fail2ban-client', '-d', capture=True)
        if not all(str(port) in dump for port in ports) or 'nftables-multiport' not in dump:
            raise RuntimeError('fail2ban nftables action or SSH ports are not effective')
        if not active('fail2ban.service') or not enabled('fail2ban.service'):
            raise RuntimeError('fail2ban.service is not active and enabled')
    return 'configured'


def verify_dns():
    mode = run('busctl', 'get-property', 'org.freedesktop.resolve1', '/org/freedesktop/resolve1',
               'org.freedesktop.resolve1.Manager', 'DNSOverTLS', capture=True).strip()
    if mode != 's "yes"':
        raise RuntimeError('systemd-resolved effective DNSOverTLS is not strict')
    servers = json.loads(run('resolvectl', '--json=short', 'show-server-state', capture=True))
    actual = tuple(server['Server'] for server in servers if server['Type'] == 'system')
    if actual != DOT_SERVERS:
        raise RuntimeError('systemd-resolved effective global DNS servers differ')
    run('resolvectl', 'flush-caches')
    run('timeout', '20', 'resolvectl', 'query', '--cache=no', 'debian.org', label='uncached DoT query')
    run('timeout', '20', 'getent', 'ahosts', 'debian.org', label='system DNS query')


def configure_dns(apt):
    try:
        with rollback((RESOLV, DNS_POLICY), ('systemd-resolved.service',)):
            apt('install', '-y', '--no-install-recommends', 'systemd-resolved')
            write(DNS_POLICY, DOT)
            RESOLV.unlink(missing_ok=True)
            RESOLV.symlink_to('/run/systemd/resolve/stub-resolv.conf')
            systemctl('enable', '--now', 'systemd-resolved.service')
            systemctl('restart', 'systemd-resolved.service')
            for attempt in range(3):
                try:
                    verify_dns()
                    break
                except Exception:
                    if attempt == 2:
                        raise
                    time.sleep(1)
    except Exception as error:
        try:
            run('timeout', '20', 'getent', 'ahosts', 'debian.org', label='restored system DNS query')
        except Exception as failure:
            raise RuntimeError(f'{error}; CRITICAL: restored DNS could not be verified: {failure}') from error
        raise RuntimeError(f'{error}; restored system DNS verified') from error


def configure_swap():
    def active_swaps():
        return {line.split()[0] for line in Path('/proc/swaps').read_text().splitlines()[1:] if line.split()}

    if active_swaps():
        return 'existing swap preserved'
    if SWAP.exists() or SWAP.is_symlink():
        raise RuntimeError(f'{SWAP} already exists')
    filesystem = run('findmnt', '-n', '-o', 'FSTYPE', '--target', '/', capture=True).strip()
    if filesystem not in ('ext4', 'xfs'):
        raise RuntimeError(f'swap filesystem {filesystem} is unsupported')
    if shutil.disk_usage('/').free < 4 * 1024**3:
        raise RuntimeError('swap requires at least 4 GiB free space')
    created = False
    try:
        descriptor = os.open(SWAP, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
        created = True
        os.close(descriptor)
        run('fallocate', '-l', '1G', SWAP)
        SWAP.chmod(0o600)
        run('mkswap', SWAP)
        run('swapon', SWAP)
        if str(SWAP) not in active_swaps():
            raise RuntimeError(f'{SWAP} was not activated')
        content = FSTAB.read_text()
        entries = [line.split() for line in content.splitlines() if line.strip() and
                   not line.lstrip().startswith('#') and line.split()[0] == str(SWAP)]
        if entries and (len(entries[0]) < 4 or entries[0][2] != 'swap'):
            raise RuntimeError(f'{FSTAB}: {SWAP} entry is not a swap entry')
        if entries and 'noauto' in entries[0][3].split(','):
            raise RuntimeError(f'{FSTAB}: {SWAP} entry contains noauto')
        if not entries:
            write(FSTAB, content.rstrip('\n') + '\n/swapfile none swap sw 0 0\n', FSTAB.stat().st_mode & 0o777)
    except Exception as original:
        try:
            if created and str(SWAP) in active_swaps():
                run('swapoff', SWAP)
                if str(SWAP) in active_swaps():
                    raise RuntimeError(f'{SWAP} remains active after swapoff')
            if created:
                SWAP.unlink(missing_ok=True)
        except Exception as failure:
            raise RuntimeError(f'{original}; swap rollback failed: {failure}') from original
        outcome = 'new swap file removed' if created else 'existing swap file preserved'
        raise RuntimeError(f'{original}; {outcome}') from original
    return 'configured'


def configure(apt, ssh_ports, language):
    failed = False
    print('УСИЛЕНИЕ БЕЗОПАСНОСТИ' if language == 'ru' else 'ENHANCED SECURITY', flush=True)
    for name, operation in (('Fail2ban', lambda: configure_fail2ban(apt, ssh_ports, language)),
                            ('APT', lambda: configure_apt(apt)),
                            ('DNS-over-TLS', lambda: configure_dns(apt)),
                            ('swap', configure_swap)):
        try:
            step(name)
            result = operation() or 'configured'
            if language == 'ru':
                result = {'configured': 'настроено', 'existing SSH jail preserved': 'существующий SSH jail сохранён',
                          'existing swap preserved': 'существующая подкачка сохранена'}.get(result, result)
            ok(f'{name}: {result}')
            print(f'Security {name}: {result}' if language == 'en' else f'Безопасность {name}: {result}', flush=True)
        except Exception as error:
            failed = True
            ui_error(f'{name}: {error}')
            print(f'Security {name}: FAILED: {error}' if language == 'en' else
                  f'Безопасность {name}: ОШИБКА: {error}', flush=True)
    return not failed
