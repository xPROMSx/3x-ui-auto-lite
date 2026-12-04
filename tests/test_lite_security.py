"""Independent failure and preservation checks for optional LITE security."""
from pathlib import Path
import tempfile
from collections import namedtuple
import unittest
from unittest.mock import patch
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'assets/lite'))
import security


class LiteSecurity(unittest.TestCase):
    def test_apt_mask_rollback_restores_runtime_timer_and_files(self):
        import shutil
        timers = ('apt-daily.timer', 'apt-daily-upgrade.timer')
        workers = ('apt-daily.service', 'apt-daily-upgrade.service', 'unattended-upgrades.service')
        for fault in ('unmask', 'verify', 'file', 'package_unmask'):
            with self.subTest(fault=fault), tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp)
                policy, pin = root / 'policy', root / 'pin'
                policy.write_text('previous policy')
                pin.write_text('previous pin')
                masks = {unit: set() for unit in timers + workers}
                masks[timers[0]] = {'masked', 'masked-runtime'}
                masks[workers[0]] = {'masked-runtime'}
                underlying = {unit: ('enabled-runtime' if unit == timers[0] else 'disabled' if unit in timers else 'static')
                              for unit in timers + workers}
                running = {unit: unit == timers[0] for unit in timers + workers}
                calls = []
                def state(unit):
                    return next((name for name in ('masked', 'masked-runtime') if name in masks[unit]), underlying[unit])
                def ctl(action, *args):
                    unit = args[-1]
                    calls.append((action, *args))
                    mask = 'masked-runtime' if '--runtime' in args else 'masked'
                    if action == 'unmask':
                        if fault == 'unmask' and unit == workers[0]:
                            raise RuntimeError('unmask failure')
                        masks[unit].remove(mask)
                    elif action == 'mask':
                        masks[unit].add(mask)
                    elif action == 'enable':
                        underlying[unit] = 'enabled-runtime' if '--runtime' in args else 'enabled'
                        if '--now' in args:
                            running[unit] = True
                    elif action == 'disable':
                        underlying[unit] = 'disabled'
                    elif action in ('start', 'stop'):
                        running[unit] = action == 'start'
                def command(*args, **kwargs):
                    if args[0] == 'cp':
                        if fault == 'file' and args[-1] == policy:
                            raise RuntimeError('file restore failure')
                        shutil.copy2(args[-2], args[-1], follow_symlinks=False)
                        return None
                    elif args == ('apt-cache', 'policy'):
                        return ' 500 https://nginx.org/packages/ubuntu noble/nginx amd64 Packages\n     release o=nginx,a=stable,n=noble,l=nginx,c=nginx,b=amd64\n'
                    elif args[:2] == ('apt-config', 'shell'):
                        raise RuntimeError('verification failure')
                    elif args[:2] == ('systemctl', 'show'):
                        return 'loaded'
                    raise AssertionError(args)
                real_read = Path.read_text
                real_symlink = Path.is_symlink
                real_readlink = security.os.readlink
                def read(path, *args, **kwargs):
                    return 'ID=ubuntu\nVERSION_CODENAME=noble\n' if str(path) == '/etc/os-release' else real_read(path, *args, **kwargs)
                def is_symlink(path):
                    parent = str(path.parent)
                    if parent in ('/etc/systemd/system', '/run/systemd/system') and path.name in masks:
                        return ('masked' if parent.startswith('/etc') else 'masked-runtime') in masks[path.name]
                    return real_symlink(path)
                def readlink(path):
                    if str(Path(path).parent) in ('/etc/systemd/system', '/run/systemd/system'):
                        return '/dev/null'
                    return real_readlink(path)
                def apt(*args):
                    if fault == 'package_unmask':
                        for item in masks.values():
                            item.clear()
                        raise RuntimeError('package failure')
                with patch.object(security, 'APT_POLICY', policy), patch.object(security, 'APT_PIN', pin), \
                     patch.object(Path, 'read_text', read), patch.object(security, 'unit_state', side_effect=state), \
                     patch.object(Path, 'is_symlink', is_symlink), patch.object(security.os, 'readlink', side_effect=readlink), \
                     patch.object(security, 'enabled', side_effect=lambda u: underlying[u] == 'enabled'), \
                     patch.object(security, 'active', side_effect=lambda u: running[u]), \
                     patch.object(security, 'systemctl', side_effect=ctl), patch.object(security, 'run', side_effect=command):
                    with self.assertRaisesRegex(RuntimeError, 'failure') as failure:
                        security.configure_apt(apt)
                    if fault == 'file':
                        self.assertIn('rollback failed', str(failure.exception))
                    else:
                        self.assertNotIn('rollback failed', str(failure.exception))
                if fault != 'file':
                    self.assertEqual(policy.read_text(), 'previous policy')
                self.assertEqual(pin.read_text(), 'previous pin')
                self.assertEqual(masks[timers[0]], {'masked', 'masked-runtime'})
                self.assertEqual(masks[workers[0]], {'masked-runtime'})
                self.assertEqual(underlying[timers[0]], 'enabled-runtime')
                self.assertTrue(running[timers[0]])
                self.assertFalse(any(c[0] in ('start', 'stop', 'restart', 'enable', 'disable') and c[-1] in workers for c in calls))

    def test_masked_apt_timers_and_workers(self):
        from contextlib import nullcontext
        timers = ('apt-daily.timer', 'apt-daily-upgrade.timer')
        workers = ('apt-daily.service', 'apt-daily-upgrade.service', 'unattended-upgrades.service')
        for masked in (timers, workers):
            with self.subTest(masked=masked):
                states = {unit: ('masked' if unit in masked else 'disabled' if unit in timers else 'static')
                          for unit in timers + workers}
                def systemctl(action, *args):
                    unit = args[-1]
                    if action == 'unmask':
                        states[unit] = 'disabled' if unit in timers else 'static'
                    elif action == 'enable':
                        if states[unit] == 'masked':
                            raise RuntimeError(f'{unit} masked')
                        states[unit] = 'enabled'
                def command(*args, **kwargs):
                    if args == ('apt-cache', 'policy'):
                        return ' 500 https://nginx.org/packages/ubuntu noble/nginx amd64 Packages\n     release o=nginx,a=stable,n=noble,l=nginx,c=nginx,b=amd64\n'
                    if args[:2] == ('apt-config', 'shell'):
                        return "REBOOT='true'\nUSERS='true'\nTIME='03:30'\n"
                    if args == ('apt-config', 'dump'):
                        return 'origin=nginx,label=nginx,archive=stable'
                    if args[:2] == ('systemctl', 'is-enabled'):
                        return states[args[-1]]
                    if args[:2] == ('systemctl', 'show'):
                        return 'masked' if states[args[2]] == 'masked' else 'loaded'
                    raise AssertionError(args)
                with patch.object(security.Path, 'read_text', return_value='ID=ubuntu\nVERSION_CODENAME=noble\n'), \
                     patch.object(security, 'rollback', return_value=nullcontext()), patch.object(security, 'run', side_effect=command), \
                     patch.object(security, 'write'), patch.object(security, 'systemctl', side_effect=systemctl), \
                     patch.object(security, 'unit_state', side_effect=lambda unit: states[unit]), \
                     patch.object(security, 'active', return_value=True), patch.object(security, 'enabled', return_value=True):
                    security.configure_apt(lambda *args: None)
                self.assertEqual([states[u] for u in timers], ['enabled', 'enabled'])
                self.assertEqual([states[u] for u in workers], ['static'] * 3)

    def test_configure_apt_reads_effective_reboot_values_case_insensitively(self):
        import os
        import subprocess
        from contextlib import nullcontext
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            parts = root / 'parts'
            parts.mkdir()
            (parts / '10-earlier').write_text('Unattended-Upgrade::automatic-reboot "false";\n')
            (parts / '99-lite').write_text(security.apt_config('ubuntu', 'origin=nginx,label=nginx,archive=stable'))
            master = root / 'apt.conf'
            master.write_text(f'Dir::Etc::main "/dev/null";\nDir::Etc::parts "{parts}";\n')
            env = {**os.environ, 'APT_CONFIG': str(master)}
            def command(*args, **kwargs):
                if args[:1] == ('apt-config',):
                    return subprocess.check_output(args, env=env, text=True)
                if args == ('apt-cache', 'policy'):
                    return (' 500 https://nginx.org/packages/ubuntu noble/nginx amd64 Packages\n'
                            '     release o=nginx,a=stable,n=noble,l=nginx,c=nginx,b=amd64\n')
                if args[:2] == ('systemctl', 'show'):
                    return 'loaded'
                self.fail(f'unexpected command {args}')
            with patch.object(security.Path, 'read_text', return_value='ID=ubuntu\nVERSION_CODENAME=noble\n'), \
                 patch.object(security, 'rollback', return_value=nullcontext()), patch.object(security, 'run', side_effect=command), \
                 patch.object(security, 'write'), patch.object(security, 'systemctl'), \
                 patch.object(security, 'unit_state', side_effect=lambda unit: 'enabled' if unit.endswith('.timer') else 'static'), \
                 patch.object(security, 'active', return_value=True), patch.object(security, 'enabled', return_value=True):
                security.configure_apt(lambda *args: None)
                (parts / '99-lite').write_text(security.apt_config('ubuntu', 'origin=nginx,label=nginx,archive=stable')
                                               .replace('Automatic-Reboot "true"', 'Automatic-Reboot "false"'))
                with self.assertRaisesRegex(RuntimeError, 'Automatic-Reboot true'):
                    security.configure_apt(lambda *args: None)

    def test_configure_apt_reads_global_policy_for_release_metadata(self):
        from contextlib import nullcontext
        from unittest.mock import Mock
        policy = (' 500 https://nginx.org/packages/ubuntu resolute/nginx amd64 Packages\n'
                  '     release o=nginx,a=stable,n=resolute,l=nginx,c=nginx,b=amd64\n'
                  '     origin nginx.org\n')
        package = ('nginx:\n  Candidate: 1.30.8-1~resolute\n'
                   '  500 https://nginx.org/packages/ubuntu resolute/nginx amd64 Packages\n')
        apt_dump = ('Automatic-Reboot "true" Automatic-Reboot-WithUsers "true" '
                    'Automatic-Reboot-Time "03:30" origin=nginx,label=nginx,archive=stable')
        def command(*args, **kwargs):
            if args == ('apt-cache', 'policy'):
                return policy
            if args == ('apt-cache', 'policy', 'nginx'):
                return package
            if args == ('apt-config', 'dump'):
                return apt_dump
            if args[:2] == ('apt-config', 'shell'):
                return "REBOOT='true'\nUSERS='true'\nTIME='03:30'\n"
            if args[:2] == ('systemctl', 'show'):
                return 'loaded'
            self.fail(f'unexpected command {args}')
        with patch.object(security.Path, 'read_text', return_value='ID=ubuntu\nVERSION_CODENAME=resolute\n'), \
             patch.object(security, 'rollback', return_value=nullcontext()), patch.object(security, 'run', side_effect=command), \
             patch.object(security, 'write'), patch.object(security, 'systemctl'), \
             patch.object(security, 'unit_state', side_effect=lambda unit: 'enabled' if unit.endswith('.timer') else 'static'), \
             patch.object(security, 'active', return_value=True), patch.object(security, 'enabled', return_value=True):
            security.configure_apt(Mock())

    def test_running_foreign_ssh_jail_is_preserved_when_service_is_not_enabled(self):
        with tempfile.TemporaryDirectory() as tmp:
            jail = Path(tmp) / 'lite.local'
            with patch.object(security, 'JAIL', jail), patch.object(security, 'ssh_settings', return_value=([2222], '')), \
                 patch.object(security, 'active', return_value=True), patch.object(security, 'enabled', return_value=False), \
                 patch.object(security.subprocess, 'run', return_value=security.subprocess.CompletedProcess([], 0)):
                self.assertEqual(security.configure_fail2ban(lambda *args: self.fail('package changed'), None, 'en'),
                                 'existing SSH jail preserved')
            self.assertFalse(jail.exists())

    def test_nginx_origin_comes_from_stable_apt_metadata(self):
        policy = '''  900 https://nginx.org/packages/ubuntu noble/nginx amd64 Packages
     release o=nginx,a=stable,n=noble,l=nginx,c=nginx,b=amd64
     origin nginx.org
'''
        self.assertEqual(security.nginx_origin(policy, 'ubuntu', 'noble'),
                         'origin=nginx,label=nginx,archive=stable,codename=noble,component=nginx,site=nginx.org')
        with self.assertRaisesRegex(RuntimeError, 'Stable.*metadata'):
            security.nginx_origin(policy.replace('/packages/ubuntu', '/packages/mainline/ubuntu'), 'ubuntu', 'noble')

    def test_apt_policy_keeps_existing_origins(self):
        import subprocess
        import os
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            parts = root / 'parts'
            parts.mkdir()
            (parts / '50-existing').write_text('Unattended-Upgrade::Origins-Pattern { "origin=Example,label=Existing"; };\n')
            (parts / '99-lite').write_text(security.apt_config(
                'ubuntu', 'origin=nginx,label=nginx,archive=stable,codename=noble,component=nginx'))
            master = root / 'apt.conf'
            master.write_text(f'Dir::Etc::main "/dev/null";\nDir::Etc::parts "{parts}";\n')
            result = subprocess.run(['apt-config', 'dump'], env={**os.environ, 'APT_CONFIG': str(master)},
                                    capture_output=True, text=True, check=True)
            self.assertIn('origin=Example,label=Existing', result.stdout)
            self.assertIn('origin=nginx,label=nginx,archive=stable', result.stdout)
            self.assertIn('origin=Ubuntu,archive=${distro_codename}-security', result.stdout)

    def test_dns_failure_restores_resolver_symlink_and_service(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            target = root / 'original'
            target.write_text('nameserver 192.0.2.1\n')
            resolver = root / 'resolv.conf'
            resolver.symlink_to(target)
            policy = root / 'policy.conf'
            calls = []
            def run(*args, **kwargs):
                calls.append(args)
                if args[0] == 'cp':
                    import shutil
                    shutil.copy2(args[-2], args[-1], follow_symlinks=False)
            with patch.object(security, 'RESOLV', resolver), patch.object(security, 'DNS_POLICY', policy), \
                 patch.object(security, 'active', return_value=True), patch.object(security, 'enabled', return_value=True), \
                 patch.object(security, 'systemctl') as ctl, patch.object(security, 'run', side_effect=run), \
                 patch.object(security.time, 'sleep'), \
                 patch.object(security.subprocess, 'run', return_value=security.subprocess.CompletedProcess([], 0)), \
                 patch.object(security, 'verify_dns', side_effect=RuntimeError('TLS failure')):
                with self.assertRaisesRegex(RuntimeError, 'TLS failure.*restored system DNS verified'):
                    security.configure_dns(lambda *args: None)
            self.assertTrue(resolver.is_symlink())
            self.assertEqual(resolver.readlink(), target)
            self.assertEqual(target.read_text(), 'nameserver 192.0.2.1\n')
            self.assertFalse(policy.exists())
            ctl.assert_any_call('restart', 'systemd-resolved.service')
            self.assertTrue(any(args[:3] == ('timeout', '20', 'getent') for args in calls))

    def test_dns_failure_reports_unverified_restoration_as_critical(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            resolver, policy = root / 'resolv.conf', root / 'policy'
            resolver.write_text('nameserver 192.0.2.1\n')
            def command(*args, **kwargs):
                if args[0] == 'cp':
                    import shutil
                    shutil.copy2(args[-2], args[-1], follow_symlinks=False)
                elif args[:3] == ('timeout', '20', 'getent'):
                    raise RuntimeError('DNS unavailable')
            with patch.object(security, 'RESOLV', resolver), patch.object(security, 'DNS_POLICY', policy), \
                 patch.object(security, 'active', return_value=False), patch.object(security, 'enabled', return_value=False), \
                 patch.object(security, 'systemctl'), patch.object(security, 'run', side_effect=command), \
                 patch.object(security.subprocess, 'run', return_value=security.subprocess.CompletedProcess([], 0)), \
                 patch.object(security.time, 'sleep'), patch.object(security, 'verify_dns', side_effect=RuntimeError('TLS failure')):
                with self.assertRaisesRegex(RuntimeError, 'CRITICAL.*DNS could not be verified'):
                    security.configure_dns(lambda *args: None)
            self.assertEqual(resolver.read_text(), 'nameserver 192.0.2.1\n')

    def test_swap_failure_removes_only_new_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            swap = Path(tmp) / 'swapfile'
            with patch.object(security, 'SWAP', swap), \
                 patch.object(security.Path, 'read_text', return_value='Filename Type Size Used Priority\n'), \
                 patch.object(security.shutil, 'disk_usage', return_value=namedtuple('Usage', 'total used free')(10**12, 0, 10**12)), \
                 patch.object(security, 'run', side_effect=lambda *args, **kwargs: 'ext4\n' if args[0] == 'findmnt' else (_ for _ in ()).throw(RuntimeError('fallocate failed'))):
                with self.assertRaisesRegex(RuntimeError, 'fallocate failed'):
                    security.configure_swap()
                self.assertFalse(swap.exists())
                swap.write_bytes(b'foreign')
                with self.assertRaisesRegex(RuntimeError, 'already exists'):
                    security.configure_swap()
                self.assertEqual(swap.read_bytes(), b'foreign')

    def test_component_failure_does_not_prevent_later_components(self):
        with patch.object(security, 'configure_fail2ban', side_effect=RuntimeError('jail failure')), \
             patch.object(security, 'configure_apt') as apt, patch.object(security, 'configure_dns') as dns, \
             patch.object(security, 'configure_swap') as swap:
            self.assertFalse(security.configure(None, None, 'en'))
            apt.assert_called_once()
            dns.assert_called_once()
            swap.assert_called_once()

    def test_existing_swap_is_preserved_and_fstab_entry_is_not_duplicated(self):
        from types import SimpleNamespace
        with tempfile.TemporaryDirectory() as tmp:
            swap, fstab = Path(tmp) / 'swapfile', Path(tmp) / 'fstab'
            fstab.write_text(f'{swap} none swap sw 0 0\n')
            proc = Path('/proc/swaps')
            original_read = Path.read_text
            active = {'paths': ['/dev/zram0']}
            def read(path, *args, **kwargs):
                if path == proc:
                    return 'Filename Type Size Used Priority\n' + ''.join(p + ' file 1 0 -2\n' for p in active['paths'])
                return original_read(path, *args, **kwargs)
            def run(*args, **kwargs):
                if args[0] == 'findmnt':
                    return 'ext4\n'
                if args[0] == 'swapon':
                    active['paths'].append(str(swap))
                if args[0] == 'swapoff':
                    active['paths'].remove(str(swap))
            with patch.object(security, 'SWAP', swap), patch.object(security, 'FSTAB', fstab), \
                 patch.object(Path, 'read_text', read), patch.object(security, 'run', side_effect=run) as command, \
                 patch.object(security.shutil, 'disk_usage', return_value=SimpleNamespace(free=10**12)):
                self.assertEqual(security.configure_swap(), 'existing swap preserved')
                command.assert_not_called()
                active['paths'].clear()
                self.assertEqual(security.configure_swap(), 'configured')
                self.assertEqual(fstab.read_text().splitlines(), [f'{swap} none swap sw 0 0'])
                self.assertEqual(swap.stat().st_mode & 0o777, 0o600)
                active['paths'].clear()
                swap.unlink()
                fstab.write_text(f'{swap} none swap noauto 0 0\n')
                with self.assertRaisesRegex(RuntimeError, 'fstab.*noauto'):
                    security.configure_swap()
                self.assertFalse(swap.exists())
                self.assertEqual(fstab.read_text(), f'{swap} none swap noauto 0 0\n')
