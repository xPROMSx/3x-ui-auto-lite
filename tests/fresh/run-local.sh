#!/bin/bash
# Run the existing Fresh harness in the prepared local tools image.
set -Eeuo pipefail

distro=${1:?expected distro, for example ubuntu:26.04}
profile=${2:?expected profile: reality, xhttp or both}
mode=${3:-compatibility}
workspace=$(git rev-parse --show-toplevel)
cd "$workspace"
if [[ -n $(git status --porcelain --untracked-files=normal) ]]; then
    echo 'Local Fresh requires a clean worktree: commit the exact test candidate first.' >&2
    exit 1
fi
sha=$(git rev-parse HEAD)
[[ -r /dev/kvm && -w /dev/kvm ]] || { echo 'KVM device unavailable or inaccessible' >&2; exit 1; }
docker image inspect xui-systemd-tools:latest >/dev/null
cache=${LITE_LOCAL_CACHE:-$HOME/.cache/3x-ui-auto-nginx/lite-fresh}
fixture_cache=${LITE_FIXTURE_CACHE:-$HOME/.cache/3x-ui-auto-nginx/lite-tls-fixture}
mkdir -p "$cache" "$fixture_cache"
name=${distro//:/-}
dockerfile_sha=$(sha256sum tests/fresh/rootfs.Dockerfile)
rootfs=$cache/rootfs-$name-${dockerfile_sha:0:16}.tar
rootfs_name=${rootfs##*/}
image=lite-rootfs-local:${distro#*:}
if [[ ! -s $rootfs ]]; then
    if ! docker image inspect "$image" >/dev/null 2>&1; then
        docker build --build-arg "DISTRO=$distro" -t "$image" -f tests/fresh/rootfs.Dockerfile .
    fi
    container=$(docker create "$image")
    trap 'docker rm -f "$container" >/dev/null 2>&1 || true' EXIT
    docker export "$container" -o "$rootfs.tmp"
    mv "$rootfs.tmp" "$rootfs"
    docker rm "$container" >/dev/null
    trap - EXIT
fi
source_dir=$(mktemp -d)
trap 'rm -rf -- "$source_dir"' EXIT
git archive --format=tar.gz --prefix=xray-auto-lite/ "$sha" > "$source_dir/source.tar.gz"
printf '%s\n' "$sha" > "$source_dir/sha"
printf 'Local Fresh commit: %s\n' "$sha"
docker run --rm --device=/dev/kvm -w /workspace \
    -v "$workspace:/workspace:ro" -v "$source_dir:/lite-source:ro" \
    -v "$cache:/lite-cache" -v "$fixture_cache:/lite-fixtures:ro" \
    -v /etc/ssl/certs/ca-certificates.crt:/etc/ssl/certs/ca-certificates.crt:ro \
    -e LITE_LOCAL_SOURCE_DIR=/lite-source -e LITE_FIXTURE_CACHE=/lite-fixtures \
    -e "LITE_ROOTFS_CACHE=/lite-cache/$rootfs_name" \
    xui-systemd-tools:latest bash /workspace/tests/fresh/run.sh "$distro" "$profile" "$mode"
