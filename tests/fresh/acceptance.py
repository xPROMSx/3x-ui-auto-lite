"""Run one installation in a disposable KVM guest and reboot its disk."""
# Based on the boot/SSH boundary in 3x-ui Auto Nginx tests/fresh/acceptance.py.
# Copyright (C) 2026 xPROMSx contributors
# SPDX-License-Identifier: GPL-3.0-only
from pathlib import Path
import re
import shlex
import subprocess
import sys
import time

WORK = None


def ssh(command, *, timeout=25, input=None, tty=False):
    return subprocess.run(['ssh', *(['-tt'] if tty else []),
                           '-i', str(WORK / 'ssh'), '-o', 'BatchMode=yes',
                           '-o', 'StrictHostKeyChecking=accept-new',
                           '-o', f'UserKnownHostsFile={WORK / "known_hosts"}',
                           '-o', 'ConnectTimeout=3', '-p', '22220', 'root@127.0.0.1',
                           command], input=input, capture_output=True, timeout=timeout)


def boot():
    log = (WORK / 'vm.private.log').open('ab')
    with log:
        return subprocess.Popen(['qemu-system-x86_64', '-accel', 'kvm', '-cpu', 'host',
                                 '-m', '3072', '-smp', '2', '-nodefaults', '-no-reboot',
                                 '-display', 'none', '-serial', 'stdio', '-monitor', 'none',
                                 '-drive', f'file={WORK / "disk.raw"},format=raw,if=virtio',
                                 '-netdev', 'user,id=n0,hostfwd=tcp:127.0.0.1:22220-:2222,hostfwd=tcp:127.0.0.1:18080-:80',
                                 '-device', 'virtio-net-pci,netdev=n0',
                                 '-kernel', str(WORK / 'kernel'), '-initrd', str(WORK / 'initrd'),
                                 '-append', 'root=/dev/vda rw rootfstype=ext4 console=ttyS0 net.ifnames=0'],
                                stdout=log, stderr=log)


def wait_ssh(vm):
    deadline = time.monotonic() + 180
    while time.monotonic() < deadline:
        if vm.poll() is not None:
            raise RuntimeError(f'KVM guest exited during boot ({vm.returncode})')
        if ssh('test "$(cat /proc/1/comm)" = systemd').returncode == 0:
            return
        time.sleep(1)
    raise RuntimeError('SSH on guest port 2222 did not become ready')


def require(command, phase, **kwargs):
    result = ssh(command, **kwargs)
    if result.returncode:
        # Keep raw output private. Report only fixed probe names / source lines.
        (WORK / 'probe.private.log').write_bytes(result.stdout + result.stderr)
        frames = re.findall(rb'File "/root/lite/probe.py", line ([0-9]+)', result.stderr)
        where = f' (probe.py:{frames[-1].decode()})' if frames else ''
        raise RuntimeError(f'{phase} failed{where} (exit {result.returncode})')
    print(f'{phase}: PASS', flush=True)
    return result.stdout


def installer_failure(output):
    # Report only fixed labels and numeric status from the captured terminal.
    parts = (
        (rb'APT (?:update|install)', 'APT package operation'),
        (rb'ACME HTTP-01', 'Certbot HTTP-01 certificate issuance'),
        (rb'Nginx staged (?:TLS|HTTP-01) configuration', 'Nginx staged configuration'),
        (rb'Xray staged config.json', 'Xray staged configuration'),
        (rb'systemctl (?:restart|enable --now) [a-z.-]+', 'systemd service operation'),
        (rb'xray-auto-lite.service (?:exited before opening|did not open)', 'Xray listener startup'),
        (rb'Xray Xray-linux-64.zip: SHA256 mismatch', 'Xray archive integrity'),
        (rb'Download https://', 'component download'),
    )
    for line in output.splitlines():
        if line.startswith(b'XRAY AUTO LITE: '):
            for pattern, component in parts:
                if re.match(pattern, line[len(b'XRAY AUTO LITE: '):]):
                    code = re.search(rb'\(exit ([0-9]+)\)', line)
                    return component + (f' (component exit {int(code[1])})' if code else '')
            return 'installer rejected an operation'
    if b'Cannot download LITE source' in output:
        return 'LITE source download failed'
    return 'manager did not emit matching installed links'


def main():
    global WORK
    WORK, sha, profile = Path(sys.argv[1]), sys.argv[2], sys.argv[3]
    vm = boot()
    try:
        wait_ssh(vm)
        require('update-ca-certificates', 'guest ACME trust setup')
        require('python3 /root/lite/probe.py seed', 'foreign fixtures')
        choice, names = {
            'reality': ('1', ['reality.lite.example']),
            'both': ('3', ['reality.lite.example', 'xhttp.lite.example']),
            'xhttp': ('2', ['xhttp.lite.example']),
        }[profile]
        # Capture interactive output privately and confirm that the manager emitted links.
        result = ssh('XRAY_AUTO_REF=' + shlex.quote(sha) +
                         ' bash /root/lite/xray-latest.sh',
                         timeout=720, tty=True, input=('\n'.join(['1', '1', choice, *names, '2', '0']) + '\n').encode())
        output = result.stdout + result.stderr
        links = re.findall(rb'vless://[^\s]+', output)
        if result.returncode or len(links) != 2 * len(names) or links[:len(names)] != links[len(names):]:
            (WORK / 'installer.private.log').write_bytes(output)
            status = ssh('systemctl show xray-auto-lite.service -p Result -p ExecMainCode -p ExecMainStatus')
            outcome = re.findall(rb'(?m)^(?:Result=[a-z-]+|ExecMain(?:Code|Status)=[0-9]+)$', status.stdout)
            suffix = ', '.join(item.decode() for item in outcome)
            raise RuntimeError(f'interactive installer: {installer_failure(output)} (SSH exit {result.returncode})'
                               + (f'; Xray {suffix}' if suffix else ''))
        print('interactive installer: PASS', flush=True)
        require(f'python3 /root/lite/probe.py verify {profile} {sha}', 'TLS, firewall, transports and renewal', timeout=360,
                input=b'\n'.join(links[:len(names)]) + b'\n')
        ssh('systemctl poweroff')
        vm.wait(timeout=45)
        vm = boot()
        wait_ssh(vm)
        require(f'python3 /root/lite/probe.py reboot {profile} {sha}', 'reboot and saved service state', timeout=180)
    finally:
        if vm.poll() is None:
            vm.terminate()
            vm.wait(timeout=15)


if __name__ == '__main__':
    main()
