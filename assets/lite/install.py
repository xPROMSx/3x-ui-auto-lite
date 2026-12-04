"""Install the LITE stack on a dedicated host."""
# Copyright (C) 2026 xPROMSx contributors
# SPDX-License-Identifier: GPL-3.0-only
# Adapted from 3x-ui Auto Nginx (mozaroc/3x-ui-pro, GFW4Fun/x-ui-pro).
# See THIRD_PARTY_NOTICES.md and docs/NOTICE.md.
import argparse
from contextlib import contextmanager, closing
import hashlib
import ipaddress
import json
import os
from pathlib import Path
import pwd
import re
import shutil
import socket
import subprocess
import sys
import tempfile
import time
import traceback
import zipfile

from config import certificate_name, new_state, nginx_http, nginx_stream, save_state, valid_hostname, xray_config
from connections import links

VERSION = 'v26.11.9'
ARCHIVE = 'Xray-linux-64.zip'
SHA256 = 'b651f7e1d9966ee2c1b1ee1bf8b52c72771824d3065dce96bbc8bcc19ed95f82'
LIB = Path('/usr/local/lib/xray-auto-lite')
STATE = Path('/etc/xray-auto-lite')
RUNTIME = Path('/etc/xray-auto-lite-runtime')
NGINX = Path('/etc/nginx')
NGINX_MAIN = NGINX / 'nginx.conf'
NGINX_HTTP = NGINX / 'xray-auto-lite-http.inc'
NGINX_STREAM = NGINX / 'xray-auto-lite-stream.inc'
UNIT = Path('/etc/systemd/system/xray-auto-lite.service')
TMPFILES = Path('/etc/tmpfiles.d/xray-auto-lite.conf')
SOCKET_DIR = Path('/run/xray-auto-lite-socket')
MANAGER = Path('/usr/local/sbin/xray-auto-lite')
HOOK = Path('/etc/letsencrypt/renewal-hooks/deploy/xray-auto-lite')
WEB = Path('/var/www/xray-auto-lite')
ACME = Path('/var/www/xray-auto-lite-acme')
SERVICE = 'xray-auto-lite.service'
INSTALL_PACKAGES = ['ca-certificates', 'curl', 'gpg', 'certbot', 'ufw']
WORKER = 'xray-auto-lite'


class CommandError(RuntimeError):
    def __init__(self, component, code, reason=None):
        self.returncode = code
        super().__init__(f'{component} failed (exit {code})' + (f': {reason}' if reason else ''))


def run(*args, capture=False, private=False, env=None, label=None):
    process = subprocess.run(args, text=True, env=env, check=False, stdin=subprocess.DEVNULL,
                             stdout=subprocess.PIPE if capture else subprocess.DEVNULL if private else None,
                             stderr=subprocess.DEVNULL if private else None)
    if process.returncode:
        raise CommandError(label or args[0], process.returncode)
    return process.stdout if capture else None


def download(url, path):
    run('curl', '-q', '-fsSL', '--connect-timeout', '15', '--max-time', '180',
        '-o', path, url, label=f'Download {url}')


def extract_xray(archive, destination):
    with archive.open('rb') as stream:
        digest = hashlib.file_digest(stream, 'sha256').hexdigest()
    if digest != SHA256:
        raise RuntimeError(f'Xray {ARCHIVE}: SHA256 mismatch ({digest})')
    with zipfile.ZipFile(archive) as source:
        for name in ('xray', 'geoip.dat', 'geosite.dat'):
            with source.open(name) as member, (destination / name).open('wb') as target:
                shutil.copyfileobj(member, target)
            (destination / name).chmod(0o755 if name == 'xray' else 0o644)


def apt(*args):
    print(f'LITE phase: APT {args[0]}', flush=True)
    run('apt-get', '-o', 'DPkg::Lock::Timeout=300', '-o', 'Acquire::Retries=3',
        '-o', 'APT::Update::Error-Mode=any', '-o', 'DPkg::Options::=--force-confold',
        *args, env={**os.environ, 'DEBIAN_FRONTEND': 'noninteractive', 'NEEDRESTART_MODE': 'l'},
        label=f'APT {args[0]}')


def write(path, content, mode=0o644):
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=path.parent, mode='w', delete=False) as temp:
        candidate = Path(temp.name)
        try:
            temp.write(content)
            temp.flush()
            candidate.chmod(mode)
            candidate.replace(path)
        finally:
            candidate.unlink(missing_ok=True)


def install_nginx(stage):
    os_id = {}
    for line in Path('/etc/os-release').read_text().splitlines():
        if '=' in line:
            key, value = line.split('=', 1)
            os_id[key] = value.strip('"')
    repo = 'https://nginx.org/packages/' + os_id['ID']
    key = stage / 'nginx.key'
    download('https://nginx.org/keys/nginx_signing.key', key)
    ring = Path('/usr/share/keyrings/xray-auto-lite-nginx.gpg')
    gpg_home = stage / 'gnupg'
    gpg_home.mkdir(mode=0o700)
    gpg = ('gpg', '--homedir', gpg_home, '--batch')
    key_output = run(*gpg, '--show-keys', '--with-colons', key, capture=True)
    if '573BFD6B3D8FBC641079A6ABABF5BD827BD9BF62' not in [
        line.split(':')[9] for line in key_output.splitlines() if line.startswith('fpr:')
    ]:
        raise RuntimeError('nginx.org signing key: published fingerprint missing')
    # nginx.org publishes multiple signing keys in its APT keyring.
    pending_ring = stage / 'nginx.gpg'
    run(*gpg, '--output', pending_ring, '--dearmor', key)
    shutil.copyfile(pending_ring, ring)
    ring.chmod(0o644)
    source_dir = Path('/etc/apt/sources.list.d')
    # A previous nginx.org installation may already declare Stable with another keyring.
    declared = any(
        any(line.lstrip().startswith(('deb ', 'URIs:')) and repo in line.split()
            for line in path.read_text().splitlines())
        for pattern in ('*.list', '*.sources') for path in source_dir.glob(pattern)
    )
    if not declared:
        write(source_dir / 'xray-auto-lite-nginx.list',
              f"deb [signed-by={ring}] {repo} {os_id['VERSION_CODENAME']} nginx\n")
    apt('update')
    versions = run('apt-cache', 'madison', 'nginx', capture=True)
    version = next((fields[1].strip() for line in versions.splitlines()
                    if len(fields := line.split('|')) == 3 and fields[2].strip().startswith(repo + ' ')), None)
    if version is None:
        raise RuntimeError(f'APT nginx: no package from Stable repository {repo}')
    # Download from the stable index itself, even if an equal version is indexed elsewhere.
    uri = next((part[0].strip("'") for line in
                run('apt-get', 'download', '--print-uris', 'nginx=' + version, capture=True).splitlines()
                if (part := line.split()) and part[0].strip("'").startswith(repo + '/')), None)
    if uri is None:
        raise RuntimeError(f'APT nginx {version}: candidate is not from {repo}')
    apt('install', '-y', '--no-install-recommends', '--allow-downgrades', 'nginx=' + version)


def active(unit):
    return subprocess.run(['systemctl', 'is-active', '--quiet', unit]).returncode == 0


def systemctl(*args):
    run('systemctl', *args, label='systemctl ' + ' '.join(args))


def remove(path):
    if path.is_dir() and not path.is_symlink():
        shutil.rmtree(path)
    else:
        path.unlink(missing_ok=True)


def remove_legacy():
    names = run('systemctl', 'list-units', '--all', '--type=service', '--no-legend',
                '--plain', 'xray@*.service', capture=True)
    for service in ('x-ui.service', 'xray.service', *(line.split()[0] for line in names.splitlines() if line.strip())):
        if active(service):
            systemctl('stop', service)
        if subprocess.run(['systemctl', 'is-enabled', '--quiet', service]).returncode == 0:
            systemctl('disable', service)
    for location in ('/usr/local/x-ui', '/etc/x-ui', '/usr/local/bin/xray',
                     '/usr/local/share/xray/geoip.dat', '/usr/local/share/xray/geosite.dat',
                     '/etc/systemd/system/x-ui.service', '/etc/systemd/system/xray.service',
                     '/etc/systemd/system/xray@.service',
                     '/etc/letsencrypt/renewal-hooks/deploy/3x-ui-auto-nginx'):
        remove(Path(location))
    old_cron = ('@monthly certbot renew --non-interactive --pre-hook "systemctl stop nginx" '
                '--post-hook "systemctl start nginx" > /dev/null 2>&1')
    if shutil.which('crontab'):
        cron = subprocess.run(['crontab', '-l'], text=True, capture_output=True)
        if cron.returncode == 0 and old_cron in cron.stdout.splitlines():
            kept = [line for line in cron.stdout.splitlines() if line != old_cron]
            subprocess.run(['crontab', '-'], input='\n'.join(kept) + '\n', text=True, check=True)
    systemctl('daemon-reload')


def ssh_ports(connection, socket_listen, ssh_config):
    def port(value):
        if not re.fullmatch(r'[0-9]{1,5}', value) or not 1 <= int(value) <= 65535:
            raise ValueError('invalid port')
        return int(value)

    ports = set()
    fields = connection.split()
    if len(fields) == 4:
        try:
            ipaddress.ip_address(fields[0])
            ipaddress.ip_address(fields[2])
            port(fields[1])
            ports.add(port(fields[3]))
        except ValueError:
            pass
    if socket_listen is not None:
        endpoints = re.findall(r'(\S+)\s+\(Stream\)', socket_listen)
        if not endpoints or re.sub(r'\S+\s+\(Stream\)', '', socket_listen).strip():
            raise ValueError('unrecognized ssh.socket Listen')
        for endpoint in endpoints:
            if not re.fullmatch(r'(?:\[[^\]]+\]:|[^:\s]+:)?[0-9]+', endpoint):
                raise ValueError('unrecognized SSH endpoint')
            ports.add(port(endpoint.rsplit(':', 1)[-1]))
    else:
        ports.update(port(value) for value in re.findall(r'^port (\S+)$', ssh_config, re.M))
    if not ports:
        raise ValueError('no confirmed SSH port')
    return sorted(ports)


def firewall():
    status = run('ufw', 'status', capture=True, env={**os.environ, 'LC_ALL': 'C'})
    for port in (80, 443):
        run('ufw', 'allow', f'{port}/tcp')
    if status.startswith('Status: active'):
        return True
    if not status.startswith('Status: inactive'):
        raise RuntimeError('UFW status could not be determined')
    try:
        if active('ssh.socket'):
            listen = run('systemctl', 'show', 'ssh.socket', '-p', 'Listen', '--value', capture=True)
            ports = ssh_ports(os.environ.get('SSH_CONNECTION', ''), listen, '')
        else:
            config = subprocess.run(['sshd', '-T'], text=True, capture_output=True, check=False) if shutil.which('sshd') else None
            ports = ssh_ports(os.environ.get('SSH_CONNECTION', ''), None,
                              config.stdout if config and config.returncode == 0 else '')
    except (RuntimeError, ValueError):
        return False
    for port in ports:
        run('ufw', 'allow', f'{port}/tcp')
    run('ufw', '--force', 'enable')
    return True


def ipv6_available():
    try:
        with closing(socket.socket(socket.AF_INET6, socket.SOCK_STREAM)) as sock:
            sock.bind(('::1', 0))
            return True
    except OSError:
        return False


def legacy_nginx_paths():
    legacy = set()
    enabled = NGINX / 'sites-enabled'
    router = NGINX / 'stream-enabled/stream.conf'
    if router.is_file() and 'upstream xray {' in router.read_text():
        legacy.add(router)
    if enabled.is_dir():
        for site in enabled.iterdir():
            if not (site.is_symlink() and site.resolve().parent == NGINX / 'sites-available' and site.is_file()):
                continue
            content = site.read_text()
            if (content.startswith('# Managed by 3x-ui Auto Nginx:')
                    or re.search(r'\binclude\s+(?:/etc/nginx/)?snippets/includes\.conf\s*;', content)
                    or (router in legacy and site.name in ('80.conf', '00-maps.conf')
                        and ('/var/www/acme' in content or 'limit_req_zone' in content or 'map ' in content))):
                legacy.add(site)
    return legacy


def nginx_main(http, stream, ignored, source=None):
    # Start with the installed configuration, as AUTO NGINX did. Replace only
    # the known router and loader directives and insert our two includes.
    config = NGINX_MAIN.read_text() if source is None else source
    config = re.sub(r'(?m)^[ \t]*load_module[ \t]+(?:/usr/lib/nginx/)?modules/ngx_stream_module\.so[ \t]*;[ \t]*\n?', '', config)
    for path in ignored:
        relative = path.relative_to(NGINX)
        alternate = NGINX / 'sites-available' / path.name if relative.parent.name == 'sites-enabled' else path
        targets = '|'.join(re.escape(str(value)) for value in (path, relative, alternate, alternate.relative_to(NGINX)))
        config = re.sub(r'\binclude[ \t]+(?:' + targets + r')[ \t]*;', '', config)
    for name in (NGINX_HTTP.name, NGINX_STREAM.name):
        config = re.sub(r'(?m)^[ \t]*include[ \t]+(?:/etc/nginx/)?' + re.escape(name) + r'[ \t]*;\n', '', config)
    config = re.sub(r'(?m)^(\s*http\s*\{)', lambda m: f'{m[1]}\n include {http};\n', config, count=1)
    config, inserted = re.subn(r'(?m)^(\s*stream\s*\{)',
                               lambda m: f'{m[1]}\n include {stream};\n',
                               config, count=1)
    if not inserted:
        config += f'\nstream {{\n include {stream};\n}}\n'
    return config


def apply_nginx(stage, state, tls, ignored, source=None):
    print(f'LITE phase: Nginx {"TLS" if tls else "HTTP-01"}', flush=True)
    http = stage / 'nginx-http.inc'
    stream = stage / 'nginx-stream.inc'
    ipv6 = ipv6_available()
    write(http, nginx_http(state, ipv6, tls), 0o600)
    write(stream, nginx_stream(state, ipv6, tls))
    # Resolve relative administrative includes against the live config directory.
    with tempfile.NamedTemporaryFile(dir=NGINX_MAIN.parent, prefix='.lite-nginx-', mode='w') as main:
        main.write(nginx_main(http, stream, ignored, source))
        main.flush()
        result = subprocess.run(['nginx', '-t', '-c', main.name, '-e', 'stderr'], text=True, capture_output=True)
    if result.returncode:
        reason = result.stderr.strip()
        if 'xhttp' in state:
            reason = reason.replace(state['xhttp']['path'], '[XHTTP path]')
        raise CommandError(f'Nginx staged {"TLS" if tls else "HTTP-01"} configuration', result.returncode, reason)
    write(NGINX_HTTP, http.read_text(), 0o600)
    write(NGINX_STREAM, stream.read_text())
    write(NGINX_MAIN, nginx_main(NGINX_HTTP, NGINX_STREAM, ignored, source))
    systemctl('restart', 'nginx.service')


def certificate(domain):
    print('LITE phase: Certbot HTTP-01', flush=True)
    run('certbot', 'certonly', '--webroot', '--webroot-path', ACME,
        '--cert-name', certificate_name(domain), '-d', domain, '--keep-until-expiring',
        '--non-interactive', '--agree-tos', '--register-unsafely-without-email',
        private=True, label=f'ACME HTTP-01 for {domain} (see /var/log/letsencrypt/letsencrypt.log)')


def service_files(xhttp, nginx_group='nginx'):
    # SIGKILL leaves the dedicated UNIX socket behind. Xray cannot bind it again.
    cleanup = f'ExecStartPre=/usr/bin/rm -f -- {SOCKET_DIR}/xhttp.sock\n' if xhttp else ''
    write(UNIT, f"""[Unit]
Description=XRAY AUTO LITE
After=network.target systemd-tmpfiles-setup.service

[Service]
Type=exec
User={WORKER}
Group={WORKER}
Environment=XRAY_LOCATION_ASSET={LIB}
{cleanup}ExecStart={LIB}/xray run -config {RUNTIME}/config.json
NoNewPrivileges=true
Restart=on-failure
RestartSec=1s

[Install]
WantedBy=multi-user.target
""")
    if xhttp:
        write(TMPFILES, f'd /run/xray-auto-lite-socket 2750 {WORKER} {nginx_group} -\n')
        run('systemd-tmpfiles', '--create', TMPFILES.name)
    else:
        TMPFILES.unlink(missing_ok=True)
        remove(SOCKET_DIR)
    systemctl('daemon-reload')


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
def applying(stage, paths):
    services = ('nginx.service', SERVICE, 'certbot.timer')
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

        if UNIT.exists():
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
        restore('reload systemd unit definitions', systemctl, 'daemon-reload')
        if TMPFILES.exists():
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


def install(source, sha, domains, language, stage):
    print('LITE phase: Xray archive', flush=True)
    artifact = stage / ARCHIVE
    download(f'https://github.com/XTLS/Xray-core/releases/download/{VERSION}/{ARCHIVE}', artifact)
    payload = stage / 'xray-payload'
    payload.mkdir()
    extract_xray(artifact, payload)
    state = new_state(sha, domains, payload / 'xray')

    tools = source / 'assets/cover-sites/tools'
    sys.path.insert(0, str(tools))
    from generate import CODES, generate, selection
    from check import check_site
    import secrets
    covers = stage / 'covers'
    for role in domains:
        code = secrets.choice(CODES)
        indices = selection(code, None)
        generate(code, covers / role, indices)
        problems, _, _ = check_site(covers / role)
        if problems:
            raise RuntimeError(f'Cover validation for {role}: {problems[0]}')
        state[role].update(cover={'template': code, 'indices': indices},
                           certificate=certificate_name(state[role]['domain']))

    state_file = stage / 'state.json'
    save_state(state_file, state)
    runtime = stage / 'config.json'
    save_state(runtime, xray_config(state))
    checked = subprocess.run([payload / 'xray', 'run', '-test', '-config', runtime],
                             text=True, capture_output=True,
                             env={**os.environ, 'XRAY_LOCATION_ASSET': str(payload)})
    if checked.returncode:
        reason = next((line for line in (checked.stdout + checked.stderr).splitlines()
                       if line.startswith('Failed to start:')), 'see Xray config validation')
        for secret in (state['client']['uuid'], *(state.get('reality', {}).get(key)
                       for key in ('private_key', 'public_key', 'short_id')), state.get('xhttp', {}).get('path')):
            if secret:
                reason = reason.replace(secret, '[private]')
        raise CommandError('Xray staged config.json', checked.returncode, reason)

    apt('update')
    apt('install', '-y', '--no-install-recommends', *INSTALL_PACKAGES)
    remove_legacy()
    # dpkg may replace the distribution conffile when switching package vendors.
    nginx_source = NGINX_MAIN.read_text() if NGINX_MAIN.is_file() else None
    install_nginx(stage)
    if nginx_source is None:
        nginx_source = NGINX_MAIN.read_text()
    workers = re.search(r'(?m)^\s*user\s+([^\s;]+)(?:\s+([^\s;]+))?\s*;', nginx_source)
    nginx_group = (workers[2] or workers[1]) if workers else 'nginx'
    print('LITE phase: UFW', flush=True)
    if not firewall():
        print('ВНИМАНИЕ: порт SSH не подтверждён. UFW не включён автоматически.' if language == 'ru' else
              'WARNING: SSH port could not be confirmed. UFW was not enabled automatically.', file=sys.stderr)

    try:
        user = pwd.getpwnam(WORKER)
    except KeyError:
        run('useradd', '--system', '--user-group', '--no-create-home', '--shell', '/usr/sbin/nologin', WORKER)
        user = pwd.getpwnam(WORKER)
    for folder in ('stream-sni.d', 'stream-upstreams.d'):
        directory = NGINX / folder
        directory.mkdir(exist_ok=True)
        os.chown(directory, 0, 0)
        directory.chmod(0o755)
    print('LITE phase: ACME webroot', flush=True)
    ACME.mkdir(mode=0o755, parents=True, exist_ok=True)
    legacy = legacy_nginx_paths()
    # nginx.org already has Stream built in. Retire only the distro's loader.
    loader = NGINX / 'modules-enabled/50-mod-stream.conf'
    with applying(stage, [NGINX_MAIN, NGINX_HTTP, NGINX_STREAM, STATE, RUNTIME, LIB,
                          WEB, UNIT, TMPFILES, HOOK, MANAGER, loader, *sorted(legacy)]):
        loader.unlink(missing_ok=True)
        for path in legacy:
            path.unlink()
        apply_nginx(stage, state, False, legacy, nginx_source)
        for role in domains:
            certificate(state[role]['domain'])
        if active(SERVICE):
            systemctl('stop', SERVICE)
        for path in (LIB, WEB):
            remove(path)
        shutil.copytree(payload, LIB)
        shutil.copytree(covers, WEB)
        WEB.chmod(0o755)
        for entry in WEB.rglob('*'):
            entry.chmod(0o755 if entry.is_dir() else 0o644)
        RUNTIME.mkdir(mode=0o750, exist_ok=True)
        os.chown(RUNTIME, 0, user.pw_gid)
        RUNTIME.chmod(0o750)
        write(RUNTIME / 'config.json', runtime.read_text(), 0o640)
        os.chown(RUNTIME / 'config.json', 0, user.pw_gid)
        service_files('xhttp' in domains, nginx_group)
        print('LITE phase: Xray systemd', flush=True)
        systemctl('enable', '--now', SERVICE)
        wait_xray(domains)
        apply_nginx(stage, state, True, legacy, nginx_source)
        STATE.mkdir(mode=0o700, exist_ok=True)
        STATE.chmod(0o700)
        write(STATE / 'state.json', state_file.read_text(), 0o600)
        write(LIB / 'connections.py', (source / 'assets/lite/connections.py').read_text())
        write(MANAGER, (source / 'xray-latest.sh').read_text(), 0o755)
        write(HOOK, """#!/bin/sh
set -eu
case ${RENEWED_LINEAGE:-} in
    /etc/letsencrypt/live/xray-auto-lite-*)
        /usr/sbin/nginx -t
        systemctl reload nginx.service
        ;;
esac
""", 0o755)
        systemctl('enable', 'nginx.service')
        systemctl('enable', '--now', 'certbot.timer')
    print('\n'.join(links(state)))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('sha')
    parser.add_argument('language', choices=('en', 'ru'))
    parser.add_argument('--reality')
    parser.add_argument('--xhttp')
    args = parser.parse_args()
    domains = {which: getattr(args, which).lower() for which in ('reality', 'xhttp') if getattr(args, which)}
    if not domains or not all(map(valid_hostname, domains.values())) or len(set(domains.values())) != len(domains):
        parser.error('expected distinct, valid hostnames for the selected transports')
    try:
        with tempfile.TemporaryDirectory(prefix='xray-lite-') as directory:
            install(Path(__file__).resolve().parents[2], args.sha, domains, args.language, Path(directory))
    except (RuntimeError, ValueError, OSError, subprocess.SubprocessError) as error:
        frame = next(frame for frame in reversed(traceback.extract_tb(error.__traceback__))
                     if Path(frame.filename).parent == Path(__file__).parent)
        failure = {'type': type(error).__name__, 'file': Path(frame.filename).name, 'line': frame.lineno,
                   'errno': getattr(error, 'errno', None), 'exit': getattr(error, 'returncode', None)}
        print(f'LITE failure: {json.dumps(failure)}', file=sys.stderr)
        print(f'XRAY AUTO LITE: {error}', file=sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
