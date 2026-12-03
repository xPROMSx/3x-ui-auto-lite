#!/bin/bash
# Adapted from tests/fresh/{run,prepare}.sh in 3x-ui Auto Nginx.
# Copyright (C) 2026 xPROMSx contributors
# SPDX-License-Identifier: GPL-3.0-only
set -Eeuo pipefail

[[ -r /dev/kvm && -w /dev/kvm ]] || { echo 'KVM device unavailable or inaccessible'; exit 1; }
distro=$1 profile=$2
workspace=$(git rev-parse --show-toplevel)
sha=$(git rev-parse HEAD)
work=$(mktemp -d)
container=
cleanup() {
    docker rm -f lite-pebble >/dev/null 2>&1 || true
    if [[ -n $container ]]; then docker rm -f "$container" >/dev/null 2>&1 || true; fi
    sudo rm -rf -- "$work"
}
trap cleanup EXIT

rootfs=${LITE_ROOTFS_CACHE:-"$work/rootfs.tar"}
if [[ ! -s $rootfs ]]; then
    docker build --build-arg "DISTRO=$distro" -t lite-rootfs -f tests/fresh/rootfs.Dockerfile .
    container=$(docker create lite-rootfs)
    mkdir -p "$(dirname "$rootfs")"
    docker export "$container" -o "$rootfs.tmp"
    mv "$rootfs.tmp" "$rootfs"
fi
mkdir "$work/root"
sudo tar -xf "$rootfs" -C "$work/root"
kernel=$(find /boot -maxdepth 1 -name 'vmlinuz-*-generic' -type f | sort -V | tail -1)
version=${kernel##*/vmlinuz-}
test -n "$version"
sudo mkinitramfs -o "$work/initrd" "$version"
sudo cp "$kernel" "$work/kernel"
sudo chmod 0644 "$work/initrd" "$work/kernel"
ssh-keygen -q -t ed25519 -N '' -f "$work/ssh"
mkdir "$work/pebble"
openssl req -x509 -newkey rsa:2048 -nodes -days 2 -keyout "$work/pebble/acme.key" \
    -out "$work/pebble/acme.crt" -subj /CN=10.0.2.2 -addext 'subjectAltName=IP:10.0.2.2' >/dev/null 2>&1
cat > "$work/pebble/pebble.json" <<'PEBBLE'
{"pebble":{"listenAddress":"0.0.0.0:14000","managementListenAddress":"0.0.0.0:15000",
"certificate":"/fixture/acme.crt","privateKey":"/fixture/acme.key","httpPort":18080,"tlsPort":18443,"retryAfter":{"authz":1,"order":1}}}
PEBBLE
docker run -d --name lite-pebble --network host \
    --add-host reality.lite.example:127.0.0.1 --add-host xhttp.lite.example:127.0.0.1 \
    -e PEBBLE_VA_NOSLEEP=1 -e PEBBLE_AUTHZREUSE=0 \
    -v "$work/pebble:/fixture:ro" ghcr.io/letsencrypt/pebble:v2.10.3 -config /fixture/pebble.json >/dev/null
curl -fsS --noproxy '*' --cacert "$work/pebble/acme.crt" --retry 10 --retry-connrefused \
    --connect-to 10.0.2.2:15000:127.0.0.1:15000 https://10.0.2.2:15000/roots/0 -o "$work/issuer.crt"

sudo bash -s -- "$work" "$workspace" "$version" <<'ROOT'
set -euo pipefail
work=$1 workspace=$2 version=$3
root=$work/root
rm -f "$root"/{.dockerenv,usr/sbin/policy-rc.d,etc/apt/apt.conf.d/docker-clean}
mkdir -p "$root"/{root/lite,etc/systemd/network,etc/systemd/system/multi-user.target.wants,etc/letsencrypt,etc/ssh/sshd_config.d,usr/lib/modules,usr/local/share/ca-certificates}
cp -a "/lib/modules/$version" "$root/usr/lib/modules/"
cp "$workspace/xray-latest.sh" "$workspace/tests/fresh/probe.py" "$work/issuer.crt" "$root/root/lite/"
cp "$work/pebble/acme.crt" "$root/usr/local/share/ca-certificates/lite-acme.crt"
install -d -m 0700 "$root/root/.ssh"
install -m 0600 "$work/ssh.pub" "$root/root/.ssh/authorized_keys"
printf 'PermitRootLogin prohibit-password\nPort 2222\n' > "$root/etc/ssh/sshd_config.d/lite.conf"
printf 'server = https://10.0.2.2:14000/dir\n' > "$root/etc/letsencrypt/cli.ini"
printf 'lite-fresh\n' > "$root/etc/hostname"
printf '/dev/vda / ext4 defaults 0 1\n' > "$root/etc/fstab"
printf 'nameserver 10.0.2.3\n' > "$root/etc/lite-resolv.conf"
ln -sf lite-resolv.conf "$root/etc/resolv.conf"
printf '[Match]\nName=eth0\n[Network]\nDHCP=no\nAddress=10.0.2.15/24\nGateway=10.0.2.2\n' \
    > "$root/etc/systemd/network/10-lite.network"
for unit in systemd-networkd ssh; do
    ln -sf "/usr/lib/systemd/system/$unit.service" "$root/etc/systemd/system/multi-user.target.wants/$unit.service"
done
chroot "$root" ssh-keygen -A >/dev/null
chroot "$root" update-ca-certificates >/dev/null
truncate -s 8G "$work/disk.raw"
mkfs.ext4 -q -F -d "$root" "$work/disk.raw"
chmod 0666 "$work/disk.raw"
ROOT
python3 tests/fresh/acceptance.py "$work" "$sha" "$profile"
