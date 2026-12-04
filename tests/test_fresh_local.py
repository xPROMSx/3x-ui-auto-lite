"""Local Fresh runner contracts: cache publication and matrix failure handling."""
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
RUNNER = ROOT / 'tests/fresh/run-local.sh'


class FreshLocalRunner(unittest.TestCase):
    def test_rootfs_cache_key_cannot_reuse_stale_tag_when_archive_is_missing(self):
        source = RUNNER.read_text()
        self.assertIn('dockerfile_sha=$(sha256sum tests/fresh/rootfs.Dockerfile', source)
        self.assertIn("base_id=$(docker image inspect \"$distro\" --format '{{.Id}}')", source)
        self.assertRegex(source, r'if \[\[ ! -s \$rootfs \]\]; then[\s\S]*?docker build[\s\S]*?docker export')
        self.assertIn('flock "$lock" bash -c', source)
        self.assertIn('mv -f "$tmp" "$rootfs"', source)
        self.assertNotIn('image="lite-rootfs-local:${distro#*:}"', source)

    def test_matrix_waits_all_jobs_and_returns_failure(self):
        source = RUNNER.read_text()
        self.assertIn('for ((offset=0; offset<${#pids[@]}; offset++))', source)
        self.assertIn('wait "${pids[offset]}"', source)
        self.assertIn("[[ $result == *': PASS' ]] || status=1", source)
        self.assertIn('trap cleanup EXIT', source)
        self.assertIn("trap 'exit 130' INT", source)
        self.assertIn("trap 'exit 143' TERM", source)
        self.assertIn('docker rm -f "$name"', source)

    def test_waits_for_failed_peer_and_preserves_nonzero_result(self):
        runner = """
            set +e
            pids=()
            (sleep 0.02; exit 0) & pids+=("$!")
            (sleep 0.01; exit 7) & pids+=("$!")
            status=0
            for pid in "${pids[@]}"; do wait "$pid" || status=1; done
            test "$status" -eq 1
            test "${#pids[@]}" -eq 2
        """
        import subprocess
        result = subprocess.run(['bash', '-c', runner], capture_output=True, check=False)
        self.assertEqual(result.returncode, 0, result.stderr.decode())

    def test_matrix_uses_one_archive_and_readonly_snapshot(self):
        source = RUNNER.read_text()
        self.assertEqual(source.count('git archive --format=tar.gz'), 1)
        self.assertIn('chmod 0444 "$source_dir/source.tar.gz" "$source_dir/sha"', source)
        self.assertIn('-v "$source_dir:/lite-source:ro"', source)
        self.assertIn('"ubuntu:24.04 reality compatibility"', source)
        self.assertIn('"ubuntu:26.04 both compatibility"', source)
        self.assertIn('"debian:13 xhttp clean"', source)
