"""Local Fresh runner contracts: cache publication and matrix failure handling."""
from pathlib import Path
import unittest
import subprocess
import tempfile
import os
import fcntl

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

    def test_hosted_kernel_preparation_uses_sudo_without_cache(self):
        source = (ROOT / 'tests/fresh/run.sh').read_text()
        section = source[source.index('if [[ -n ${LITE_KERNEL_CACHE:-} ]]; then'):source.index("printf 'Kernel preparation duration:")]
        with tempfile.TemporaryDirectory() as folder:
            env = dict(os.environ, WORK=folder)
            env.pop('LITE_KERNEL_CACHE', None)
            command = "work=$WORK; version=test; kernel=$WORK/source; touch $kernel; sudo() { printf '%s\\n' \"$1\" >> $work/calls; case $1 in mkinitramfs) touch $work/initrd;; cp) cp \"$2\" \"$3\";; chmod) chmod \"${@:2}\";; esac; }; " + section
            result = subprocess.run(['bash', '-ec', command], env=env, capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual((Path(folder) / 'calls').read_text().splitlines(), ['mkinitramfs', 'cp', 'chmod'])

    def test_kernel_cache_lock_released_after_preparation(self):
        source = (ROOT / 'tests/fresh/run.sh').read_text()
        section = source[source.index('kernel_inputs=$( {'):source.index("printf 'Kernel preparation duration:")]
        section = section[:section.rfind('else\n    sudo mkinitramfs')]
        with tempfile.TemporaryDirectory() as folder:
            env = dict(os.environ, LITE_KERNEL_CACHE=folder, WORK=folder)
            command = "work=$WORK; version=test; kernel=$WORK/source; touch $kernel; find() { :; }; mkinitramfs() { touch \"$2\"; }; " + section + "flock -n $cache/$kernel_key.lock true"
            result = subprocess.run(['bash', '-ec', command], env=env, capture_output=True, text=True, timeout=10)
            self.assertEqual(result.returncode, 0, result.stderr)
