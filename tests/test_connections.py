"""Client links derived from the private installation state."""
import importlib.util
from pathlib import Path
import subprocess
import sys
import unittest
from urllib.parse import parse_qs, urlsplit

MODULE = Path(__file__).resolve().parents[1] / 'assets/lite/connections.py'
spec = importlib.util.spec_from_file_location('connections', MODULE)
connections = importlib.util.module_from_spec(spec)
spec.loader.exec_module(connections)


def fixture(module):
    path = MODULE.parents[2] / 'tests' / 'fresh' / f'{module}.py'
    spec = importlib.util.spec_from_file_location(module, path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


class Connections(unittest.TestCase):
    def test_links_match_selected_transports_and_saved_identity(self):
        client = 'a7d00195-6f9d-4c62-9a7d-f26a50620d47'
        reality = {'domain': 'r.example.org', 'public_key': 'public-key', 'short_id': 'a1b2'}
        xhttp = {'domain': 'x.example.org', 'path': '/hello world/'}
        for selected in ({'reality': reality}, {'xhttp': xhttp},
                         {'reality': reality, 'xhttp': xhttp}):
            state = {'client': {'uuid': client}, **selected}
            urls = connections.links(state)
            self.assertEqual(len(urls), len(selected))
            for url in urls:
                parsed = urlsplit(url)
                self.assertEqual((parsed.scheme, parsed.username, parsed.port), ('vless', client, 443))
                params = parse_qs(parsed.query)
                self.assertEqual(params['encryption'], ['none'])
                self.assertEqual(params['fp'], ['firefox'])
                self.assertEqual(params['sni'], [parsed.hostname])
                if parsed.hostname == reality['domain']:
                    self.assertEqual(params['type'], ['tcp'])
                    self.assertEqual(params['security'], ['reality'])
                    self.assertEqual(params['flow'], ['xtls-rprx-vision'])
                    self.assertEqual(params['pbk'], [reality['public_key']])
                    self.assertEqual(params['sid'], [reality['short_id']])
                else:
                    self.assertEqual(parsed.hostname, xhttp['domain'])
                    self.assertEqual(params['security'], ['tls'])
                    self.assertEqual(params['type'], ['xhttp'])
                    self.assertEqual(params['mode'], ['stream-one'])
                    self.assertEqual(params['alpn'], ['h2'])
                    self.assertEqual(params['path'], [xhttp['path']])
                    self.assertIn('%2Fhello+world%2F', parsed.query)
            self.assertEqual(urls, connections.links(state))


    def test_fresh_client_uses_the_export_and_changes_only_uuid_for_negative_probe(self):
        client = 'a7d00195-6f9d-4c62-9a7d-f26a50620d47'
        state = {'client': {'uuid': client},
                 'xhttp': {'domain': 'xhttp.lite.example', 'path': '/endpoint+literal/'}}
        uri, = connections.links(state)
        probe = fixture('probe')
        exported = probe.outbound(uri, 'xhttp')
        changed = probe.outbound(uri, 'xhttp', wrong_uuid=True)
        self.assertEqual(exported['streamSettings']['xhttpSettings']['path'], state['xhttp']['path'])
        self.assertEqual(exported['streamSettings']['xhttpSettings']['mode'], 'stream-one')
        self.assertEqual(exported['streamSettings']['tlsSettings']['certificates'],
                         [{'certificateFile': probe.ISSUER, 'usage': 'verify'}])
        identity = changed['settings']['vnext'][0]['users'][0]
        self.assertNotEqual(identity['id'], client)
        identity['id'] = client
        self.assertEqual(exported, changed)

    def test_fresh_failure_output_keeps_only_safe_component_and_exit(self):
        failure = fixture('acceptance').installer_failure
        payload = (b'vless://test-uuid@example.test/?path=%2Fsecret\n'
                   b'LITE phase: ACME webroot\n'
                   b'LITE failure: {"type":"FileNotFoundError","file":"install.py","line":478,"errno":2,"exit":null}\n'
                   b'XRAY AUTO LITE: secret content\n')
        self.assertEqual(failure(payload), 'ACME webroot: FileNotFoundError at install.py:478, errno=2')


    def test_fresh_manager_waits_for_menu_before_sending_next_action(self):
        session = fixture('acceptance')
        child = r"""
import select
import sys
print('  MAIN MENU', flush=True)
assert sys.stdin.readline() == 'install\n'
assert not select.select([sys.stdin], [], [], 0.1)[0], 'followup arrived during installation'
print('  MAIN MENU', flush=True)
assert sys.stdin.readline() == '2\n'
assert sys.stdin.readline() == '0\n'
print('followup received')
"""
        result = session.manager_session([sys.executable, '-c', child], b'install\n', timeout=5)
        self.assertEqual(result.returncode, 0)
        self.assertIn(b'followup received', result.stdout)

    def test_fresh_timeout_keeps_partial_output_and_reports_only_last_safe_stage(self):
        session = fixture('acceptance')
        child = ("import sys, time; sys.stdin.readline(); "
                 "print('LITE phase: APT install\\nvless://fixture-secret@localhost', flush=True); time.sleep(10)")
        with self.assertRaises(subprocess.TimeoutExpired) as failure:
            session.manager_session([sys.executable, '-c', child], b'install\n', timeout=0.8)
        self.assertIn(b'fixture-secret', failure.exception.stdout)
        self.assertEqual(session.timeout_stage(failure.exception.stdout), 'APT install')

    def test_qemu_failure_categorizes_stderr_without_printing_private_data(self):
        diagnose = fixture('acceptance').qemu_failure
        self.assertEqual(diagnose(b'Could not set up host forwarding rule: private details'),
                         'host forwarding setup failed')
        self.assertEqual(diagnose(b'Failed to get "write" lock: /tmp/private'),
                         'disk is still locked for writing')
        self.assertEqual(diagnose(b'qemu: failed to initialize kvm: Device or resource busy\nprivate'),
                         'KVM initialization failed (device or resource busy)')
        self.assertEqual(diagnose(b'unrecognized private message'), 'unclassified QEMU error')

    def test_cold_boot_restores_lost_kvm_access_before_launch(self):
        from unittest.mock import patch

        fresh = fixture('acceptance')
        with patch.object(fresh.os, 'access', side_effect=[True, False, True]), \
             patch.object(fresh.subprocess, 'run') as command:
            fresh.require_kvm_access()
            command.assert_not_called()
            fresh.require_kvm_access()
            command.assert_called_once_with(
                ['sudo', '-n', 'setfacl', '-m', f'u:{fresh.os.getuid()}:rw', '/dev/kvm'],
                capture_output=True, check=True)
