"""Release preparation uses the exact tagged tree and never overwrites output."""
import hashlib
import os
from pathlib import Path
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
BUILDER = ROOT / 'tools/prepare_release.py'


class Release(unittest.TestCase):
    def test_build_reproducibility_and_rejections(self):
        with tempfile.TemporaryDirectory() as folder:
            repo = Path(folder)
            def git(*args):
                return subprocess.check_output(['git', *args], cwd=repo, stderr=subprocess.PIPE).decode().strip()
            git('init', '-q')
            git('config', 'user.name', 'test')
            git('config', 'user.email', 'test@example.invalid')
            (repo / 'assets/lite').mkdir(parents=True)
            for name in ('xray-latest.sh', 'assets/lite/manager_metadata.py'):
                (repo / name).write_bytes((ROOT / name).read_bytes())
            git('add', '.')
            git('commit', '-qm', 'fixture')
            sha = git('rev-parse', 'HEAD')
            git('tag', 'v1.2.3')
            (repo / 'xray-latest.sh').write_text('uncommitted change')
            def build(tag, revision, output):
                return subprocess.run(['python3', str(BUILDER), tag, revision, str(repo / output)], cwd=repo,
                                      capture_output=True, text=True, env=os.environ.copy())
            for output in ('one', 'two'):
                result = build('v1.2.3', sha, output)
                self.assertEqual(result.returncode, 0, result.stderr)
            asset = (repo / 'one/xray-latest.sh').read_bytes()
            self.assertEqual(asset, (repo / 'two/xray-latest.sh').read_bytes())
            self.assertEqual((repo / 'one/xray-latest.sh.sha256').read_text(),
                             hashlib.sha256(asset).hexdigest() + '  xray-latest.sh\n')
            for override, expected, version in ((None, sha, 'v1.2.3'), ('main', 'main', '(dev)'),
                                                ('v2.0.0', 'v2.0.0', 'v2.0.0')):
                env = os.environ.copy()
                env.pop('XRAY_AUTO_REF', None)
                if override is not None:
                    env['XRAY_AUTO_REF'] = override
                command = "source /dev/stdin; curl() { printf '%s' '{\"sha\":\"aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa\"}'; }; printf '%s|' \"$PROJECT_REF\"; pin_project_source; printf '%s' \"$PROJECT_VERSION\""
                result = subprocess.run(['bash', '-c', command], input=asset, env=env, capture_output=True)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual(result.stdout.decode(), f'{expected}|{version}')
            for tag, revision, output in (('v1.2.3', sha, 'one'), ('v01.2.3', sha, 'bad'),
                                          ('v1.2.3', 'a' * 40, 'bad'), ('v1.2.3', 'main', 'bad')):
                self.assertNotEqual(build(tag, revision, output).returncode, 0)
            self.assertEqual((repo / 'one/xray-latest.sh').read_bytes(), asset)
