#!/bin/bash
# Run one Fresh scenario or the complete local matrix in isolated containers.
set -Eeuo pipefail

workspace=$(git rev-parse --show-toplevel)
cd "$workspace"
if [[ -n $(git status --porcelain --untracked-files=normal) ]]; then
    echo 'Local Fresh requires a clean worktree: commit the exact test candidate first.' >&2
    exit 1
fi
sha=$(git rev-parse HEAD)
[[ -r /dev/kvm && -w /dev/kvm ]] || { echo 'KVM device unavailable or inaccessible' >&2; exit 1; }
wall_started=$SECONDS
archive_started=$SECONDS
tools_id=$(docker image inspect xui-systemd-tools:latest --format '{{.Id}}')
cache=${LITE_LOCAL_CACHE:-$HOME/.cache/3x-ui-auto-nginx/lite-fresh}
fixture_cache=${LITE_FIXTURE_CACHE:-$HOME/.cache/3x-ui-auto-nginx/lite-tls-fixture}
mkdir -p "$cache" "$cache/kernel" "$fixture_cache"
mount_type=$(findmnt -n -o FSTYPE -T "$cache")
mount_source=$(findmnt -n -o SOURCE -T "$cache")
if [[ $mount_type != ext4 || $mount_source == *: ]]; then
    echo "Local Fresh cache must be on native ext4 (found $mount_type $mount_source)" >&2
    exit 1
fi

if [[ ${1:-} == --all ]]; then
    scenarios=("ubuntu:24.04 reality compatibility" "ubuntu:26.04 both compatibility" "debian:13 xhttp clean")
else
    scenarios=("${1:?expected --all or distro} ${2:?expected profile} ${3:-compatibility}")
fi

cpu_total=$(nproc)
cpu_quota=$(awk '$1 != "max" { value=$1 / $2; printf "%d", (value == int(value) ? value : int(value) + 1) }' /sys/fs/cgroup/cpu.max 2>/dev/null || true)
[[ -z $cpu_quota ]] || cpu_total=$(( cpu_quota < cpu_total ? cpu_quota : cpu_total ))
mem_available_kib=$(awk '/MemAvailable:/ {print $2}' /proc/meminfo)
mem_limit=$(cat /sys/fs/cgroup/memory.max 2>/dev/null || echo max)
if [[ $mem_limit != max ]]; then
    mem_limit_kib=$((mem_limit / 1024))
    (( mem_limit_kib < mem_available_kib )) && mem_available_kib=$mem_limit_kib
fi
reserve_kib=$((4 * 1024 * 1024))
available_for_vms=$((mem_available_kib - reserve_kib))
jobs_by_mem=$((available_for_vms / (6 * 1024 * 1024)))
jobs_by_cpu=$((cpu_total / 4))
max_jobs=$((jobs_by_mem < jobs_by_cpu ? jobs_by_mem : jobs_by_cpu))
(( max_jobs > 0 )) || { echo 'Insufficient free host resources for one Fresh VM (need 4 vCPU and 6 GiB plus 4 GiB host reserve)' >&2; exit 1; }
(( max_jobs > ${#scenarios[@]} )) && max_jobs=${#scenarios[@]}
printf 'Host resources: %s vCPU available, %s MiB RAM available; VM concurrency=%s\n' \
    "$cpu_total" "$((mem_available_kib / 1024))" "$max_jobs"

source_dir=$(mktemp -d)
declare -a pids=() results=()
cleanup() {
    local pid
    for pid in "${pids[@]}"; do kill "$pid" 2>/dev/null || true; done
    for pid in "${pids[@]}"; do wait "$pid" 2>/dev/null || true; done
    while IFS= read -r name; do docker rm -f "$name" >/dev/null 2>&1 || true; done < <(docker ps -aq --filter "name=lite-fresh-${run_id}-")
    rm -rf -- "$source_dir"
}
trap cleanup EXIT
trap 'exit 130' INT
trap 'exit 143' TERM
run_id=${BASHPID}-$(date +%s%N)
git archive --format=tar.gz --prefix=xray-auto-lite/ "$sha" > "$source_dir/source.tar.gz"
tar -xzf "$source_dir/source.tar.gz" -C "$source_dir"
printf '%s\n' "$sha" > "$source_dir/sha"
chmod 0444 "$source_dir/source.tar.gz" "$source_dir/sha"
printf 'Local Fresh commit: %s\n' "$sha"
printf 'Archive duration: %ss\n' "$((SECONDS - archive_started))"
cache_started=$SECONDS

pids=()
for index in "${!scenarios[@]}"; do
    read -r distro profile mode <<<"${scenarios[index]}"
    name=${distro//:/-}
    dockerfile_sha=$(sha256sum tests/fresh/rootfs.Dockerfile | cut -d' ' -f1)
    if ! docker image inspect "$distro" >/dev/null 2>&1; then docker pull "$distro"; fi
    base_id=$(docker image inspect "$distro" --format '{{.Id}}')
    key=$(printf '%s\n%s\n%s\n%s\n' "$dockerfile_sha" "$base_id" "$distro" "$tools_id" | sha256sum | cut -c1-24)
    rootfs="$cache/rootfs-$name-$key.tar"
    lock="$cache/rootfs-$key.lock"
    flock "$lock" bash -c '
        rootfs=$1 cache=$2 key=$3 distro=$4
        if [[ ! -s $rootfs ]]; then
            tmp=$(mktemp "$cache/rootfs-$key.XXXXXX")
            image="lite-rootfs-local:$key"
            docker build --pull=false --build-arg "DISTRO=$distro" -t "$image" -f tests/fresh/rootfs.Dockerfile .
            cid=$(docker create "$image")
            trap '\''docker rm -f "$cid" >/dev/null 2>&1 || true; docker image rm "lite-rootfs-local:$key" >/dev/null 2>&1 || true; rm -f "$tmp"'\'' EXIT
            docker export "$cid" -o "$tmp"
            docker rm "$cid" >/dev/null
            docker image rm "$image" >/dev/null
            chmod 0444 "$tmp"
            mv -f "$tmp" "$rootfs"
            trap - EXIT
        fi
    ' bash "$rootfs" "$cache" "$key" "$distro" &
    pids+=("$!")
    results+=("$distro/$profile: IN PROGRESS")
done

cache_failed=0
for i in "${!pids[@]}"; do
    if ! wait "${pids[i]}"; then cache_failed=1; results[i]="${results[i]%IN PROGRESS}FAIL (rootfs cache)"; else results[i]="${results[i]%IN PROGRESS}READY"; fi
done
pids=()
if (( cache_failed )); then printf '%s\n' "${results[@]}"; exit 1; fi
printf 'Rootfs cache/preparation duration: %ss\n' "$((SECONDS - cache_started))"

for ((batch=0; batch<${#scenarios[@]}; batch+=max_jobs)); do
    batch_end=$((batch + max_jobs))
    (( batch_end > ${#scenarios[@]} )) && batch_end=${#scenarios[@]}
    pids=()
    for ((index=batch; index<batch_end; index++)); do
        read -r distro profile mode <<<"${scenarios[index]}"
        name=${distro//:/-}
        dockerfile_sha=$(sha256sum tests/fresh/rootfs.Dockerfile | cut -d' ' -f1)
        base_id=$(docker image inspect "$distro" --format '{{.Id}}')
        key=$(printf '%s\n%s\n%s\n%s\n' "$dockerfile_sha" "$base_id" "$distro" "$tools_id" | sha256sum | cut -c1-24)
        rootfs_name="rootfs-$name-$key.tar"
        (
            docker run --rm --name "lite-fresh-${run_id}-${index}" --device=/dev/kvm -w /workspace \
                -v "$source_dir/xray-auto-lite:/workspace:ro" -v "$source_dir:/lite-source:ro" -v "$cache:/lite-local-cache" \
                -v "$cache:/lite-cache:ro" -v "$cache/kernel:/lite-kernel-cache" -v "$fixture_cache:/lite-fixtures:ro" \
                -v /etc/ssl/certs/ca-certificates.crt:/etc/ssl/certs/ca-certificates.crt:ro \
                -e LITE_LOCAL_SOURCE_DIR=/lite-source -e LITE_FIXTURE_CACHE=/lite-fixtures \
                -e "LITE_ROOTFS_CACHE=/lite-cache/$rootfs_name" -e "LITE_TOOLS_IMAGE_ID=$tools_id" \
                -e LITE_KERNEL_CACHE=/lite-kernel-cache -e LITE_WORKDIR_ROOT=/lite-local-cache/work \
                -e LITE_VM_CPUS=4 -e LITE_VM_RAM_MIB=6144 \
                xui-systemd-tools:latest bash /workspace/tests/fresh/run.sh "$distro" "$profile" "$mode"
        ) >"$source_dir/job-$index.log" 2>&1 &
        pids+=("$!")
    done
    for ((offset=0; offset<${#pids[@]}; offset++)); do
        index=$((batch + offset))
        if wait "${pids[offset]}"; then results[index]="${scenarios[index]}: PASS"; else results[index]="${scenarios[index]}: FAIL"; fi
    done
done
status=0
for result in "${results[@]}"; do [[ $result == *': PASS' ]] || status=1; done
printf '\nFresh matrix (%s), wall %ss\n' "$sha" "$((SECONDS - wall_started))"
printf '%s\n' "${results[@]}"
for index in "${!scenarios[@]}"; do
    printf '\n--- %s ---\n' "${scenarios[index]}"
    rg 'duration:|PASS|FAIL|APT |cache:|VM resources:|RuntimeError:|Fresh failed|Boot diagnostic:|Kernel diagnostic:'  "$source_dir/job-$index.log" | tail -35 || true
done
exit "$status"
