"""LITE failure paths adapted from the AUTO NGINX installer test fixtures."""
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'assets/lite'))
import install


class InstallFailures(unittest.TestCase):
    def test_failed_or_corrupt_xray_download_cannot_reach_apt(self):
        for downloaded in (False, True):
            with self.subTest(downloaded=downloaded), tempfile.TemporaryDirectory() as tmp:
                stage = Path(tmp)

                def download(url, target):
                    if not downloaded:
                        raise RuntimeError('Download failed')
                    target.write_bytes(b'wrong archive')

                with patch.object(install, 'download', side_effect=download), patch.object(install, 'apt') as apt:
                    with self.assertRaisesRegex(RuntimeError, 'SHA256 mismatch' if downloaded else 'Download'):
                        install.install(stage, 'a' * 40, {'xhttp': 'x.example.test'}, 'en', stage)
                    apt.assert_not_called()
                    if downloaded:
                        self.assertEqual(list((stage / 'xray-payload').iterdir()), [])

    def test_invalid_staged_nginx_never_changes_active_files(self):
        state = {'xhttp': {'domain': 'x.example.test', 'path': '/endpoint/'}}
        with tempfile.TemporaryDirectory() as tmp:
            stage = Path(tmp)
            main = stage / 'live.conf'
            main.write_text('previous')
            with patch.object(install, 'NGINX_MAIN', main), patch.object(install, 'ipv6_available', return_value=False), \
                 patch.object(install.subprocess, 'run', return_value=install.subprocess.CompletedProcess([], 1, '', 'nginx -t rejected include')) as command, \
                 patch.object(install, 'systemctl') as systemctl:
                with self.assertRaisesRegex(RuntimeError, 'nginx -t'):
                    install.apply_nginx(stage, state, True, set())
                self.assertEqual(main.read_text(), 'previous')
                self.assertEqual(tuple(command.call_args.args[0][:3]), ('nginx', '-t', '-c'))
                systemctl.assert_not_called()

    def test_acme_failure_restores_config_and_service(self):
        with tempfile.TemporaryDirectory() as tmp:
            stage = Path(tmp)
            original = stage / 'previous.conf'
            original.write_text('previous')
            new = stage / 'created.conf'
            real_run = install.run
            real_subprocess = install.subprocess.run

            def command(*args, **kwargs):
                if args[0] == 'certbot':
                    raise RuntimeError('ACME HTTP-01 failed')
                return real_run(*args, **kwargs)

            with patch.object(install, 'active', return_value=True), patch.object(install, 'systemctl') as systemctl, \
                 patch.object(install.subprocess, 'run') as proc, \
                 patch.object(install, 'run', side_effect=command):
                def hostless(*args, **kwargs):
                    if args[0][0] == 'systemctl':
                        return install.subprocess.CompletedProcess(args[0], 0)
                    return real_subprocess(*args, **kwargs)

                proc.side_effect = hostless
                with self.assertRaisesRegex(RuntimeError, 'ACME HTTP-01'):
                    with install.applying(stage, [original, new]):
                        original.write_text('bootstrap')
                        new.write_text('bootstrap')
                        install.certificate('x.example.test')
                self.assertEqual(original.read_text(), 'previous')
                self.assertFalse(new.exists())
                systemctl.assert_any_call('restart', 'nginx.service')

    def test_ufw_keeps_inactive_when_ssh_port_is_unconfirmed(self):
        def command(*args, **kwargs):
            if args[:2] == ('ufw', 'status'):
                return 'Status: inactive'
            if args[:2] == ('systemctl', 'show'):
                return 'unknown endpoint'
            return None

        with patch.object(install, 'run', side_effect=command) as run, patch.object(install, 'active', return_value=True):
            self.assertFalse(install.firewall())
            self.assertNotIn(('ufw', '--force', 'enable'), [c.args for c in run.call_args_list])
        self.assertEqual(install.ssh_ports('192.0.2.1 55555 192.0.2.2 2222', '[::]:22 (Stream)', ''), [22, 2222])
        self.assertEqual(install.ssh_ports('', None, 'port 2222\n'), [2222])
