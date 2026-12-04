"""Foundation tests: no system changes, external network or installation."""
import os
from pathlib import Path
import subprocess
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / 'xray-latest.sh'
SHA = 'a' * 40


class Foundation(unittest.TestCase):
    def shell(self, command, *args, ref='main', input=None):
        return subprocess.run(
            ['bash', '-c', 'source "$1"; shift; ' + command, 'bash', str(SCRIPT), *args],
            env={**os.environ, 'XRAY_AUTO_REF': ref, 'NO_COLOR': '1'},
            input=input, text=True, capture_output=True, timeout=10,
        )

    def test_import_has_no_side_effects_and_uses_own_paths(self):
        result = self.shell('printf "%s|%s|%s|%s" "$PROJECT_REF" "$LITE_STATE_DIR" "$LITE_RUN_DIR" "$GITHUB_RAW"')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, 'main|/etc/xray-auto-lite|/run/xray-auto-lite|')
        self.assertFalse(result.stderr)

    def test_exact_ref_needs_no_network(self):
        result = self.shell('curl() { exit 99; }; pin_project_source && printf "%s|%s" "$PROJECT_REF" "$GITHUB_RAW"', ref=SHA.upper())
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, f'{SHA}|https://raw.githubusercontent.com/xPROMSx/Xray-Auto-Lite/{SHA}')

    def test_main_and_tag_resolve_to_one_lite_commit(self):
        for ref in ('main', 'v1.0.0'):
            with self.subTest(ref=ref):
                result = self.shell(
                    'curl() { [[ "${*: -1}" == "https://api.github.com/repos/xPROMSx/Xray-Auto-Lite/commits/$PROJECT_REF" ]] || return 99; '
                    'printf \'{"sha":"aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa"}\'; }; '
                    'pin_project_source && printf "%s|%s" "$PROJECT_REF" "$GITHUB_RAW"',
                    ref=ref)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual(result.stdout, f'{SHA}|https://raw.githubusercontent.com/xPROMSx/Xray-Auto-Lite/{SHA}')

    def test_invalid_ref_and_unavailable_source_have_no_fallback(self):
        for ref in ('../main', 'v01.0.0', 'v1.0.0-rc1', 'HEAD', 'b' * 39):
            with self.subTest(ref=ref):
                result = self.shell('curl() { exit 99; }; pin_project_source', ref=ref)
                self.assertEqual(result.returncode, 1)
                self.assertIn('Invalid XRAY_AUTO_REF', result.stdout)
        for response in ('return 22', 'printf not-json', 'printf \'{"sha":"main"}\''):
            result = self.shell(f'curl() {{ {response}; }}; pin_project_source; status=$?; [[ -z "$GITHUB_RAW" ]] || exit 98; exit "$status"')
            self.assertEqual(result.returncode, 1, result.stdout + result.stderr)

    def test_supported_platforms(self):
        with tempfile.TemporaryDirectory() as folder:
            release = Path(folder) / 'os-release'
            for os_id, version, arch, supported in (
                ('ubuntu', '24.04', 'x86_64', True),
                ('ubuntu', '26.04', 'x86_64', True),
                ('debian', '13', 'x86_64', True),
                ('debian', '12', 'x86_64', False),
                ('ubuntu', '22.04', 'x86_64', False),
                ('ubuntu', '26.04', 'aarch64', False),
            ):
                release.write_text(f'ID="{os_id}"\nVERSION_ID="{version}"\n')
                result = self.shell(f'uname() {{ printf %s {arch}; }}; check_platform "$1"', str(release))
                self.assertEqual(result.returncode == 0, supported, result.stdout + result.stderr)

    def test_lock_blocks_peer_and_releases_on_exit(self):
        with tempfile.TemporaryDirectory() as folder:
            directory = str(Path(folder) / 'lock')
            result = self.shell(
                'acquire_stack_lock "$1" || exit $?; '
                'bash -c \'source "$1"; acquire_stack_lock "$2"\' bash "$2" "$1" 9>&-',
                directory, str(SCRIPT))
            self.assertEqual(result.returncode, 75, result.stdout + result.stderr)
            self.assertEqual((Path(directory) / 'operation.lock').stat().st_mode & 0o777, 0o600)
            self.assertEqual(Path(directory).stat().st_mode & 0o777, 0o700)
            result = self.shell('acquire_stack_lock "$1"', directory)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_bilingual_menu_and_interactive_entrypoint(self):
        for choice, label in (('1', 'MAIN MENU'), ('2', 'ГЛАВНОЕ МЕНЮ')):
            result = self.shell('select_language && manager_menu', input=choice + '\n0\n')
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn('XRAY AUTO LITE (dev)', result.stdout)
            self.assertIn('github.com/xPROMSx/Xray-Auto-Lite', result.stdout)
            self.assertIn(label, result.stdout)
        result = subprocess.run(['bash', str(SCRIPT), '-install', 'y'], capture_output=True, text=True, timeout=5)
        self.assertEqual(result.returncode, 2)
        self.assertIn('Run the manager interactively', result.stderr)

    def test_install_children_cannot_consume_next_menu_choice(self):
        result = self.shell(r"""
            check_platform() { :; }
            acquire_stack_lock() { :; }
            pin_project_source() { :; }
            curl() { bash -c 'IFS= read -r answer && printf "Child consumed menu input\n"; exit 0'; }
            tar() { :; }
            python3() { :; }
            client_management() { printf 'Saved connections selected\n'; }
            select_language && manager_menu
        """, ref=SHA, input='1\n1\n2\nxhttp.example.test\nY\n2\n0\n')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertNotIn('Child consumed menu input', result.stdout)
        self.assertIn('Saved connections selected', result.stdout)

    def test_security_prompt_defaults_to_yes_and_accepts_no(self):
        for answer, expected in (('', 'yes'), ('Y', 'yes'), ('y', 'yes'), ('N', 'no'), ('n', 'no')):
            with self.subTest(answer=answer):
                result = self.shell(r'''
                    check_platform() { :; }
                    acquire_stack_lock() { :; }
                    pin_project_source() { :; }
                    curl() { :; }
                    tar() { :; }
                    python3() { printf 'args: %s\n' "$*"; }
                    install_stack
                ''', ref=SHA, input='2\nxhttp.example.test\n' + answer + '\n')
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertIn('--security=' + expected, result.stdout)
