# Contributing to XRAY AUTO LITE

**Development status:** the first installer requires CI and clean-VPS acceptance before release. Do not run the inherited AUTO NGINX installer or publish LITE before acceptance.

## Development

Branch from main and open one Draft PR per agreed task. Keep scope focused. Read AGENTS.md and docs/ARCHITECTURE.md. Do not change README or support assets without the owner's separate permission. Preserve attribution and licensing; see docs/NOTICE.md and THIRD_PARTY_NOTICES.md.

Use repository-local Git identity xPROMSx <102687702+xPROMSx@users.noreply.github.com>; verify both author and committer. Keep PR and commit text free of generator attribution trailers. Mark Ready only after the final commit is pushed and necessary local checks pass. No merge, tags, releases, GitHub settings changes or VPS operations without explicit owner permission.

## Tests

LITE CI runs on Draft PRs to main, pushes to main and manual dispatch with read-only permissions. Foundation validates commit identity, shell and workflow syntax, test completeness, common cover content and nonroot tests. The six Covers jobs each render and verify 432 combinations. The three Fresh jobs perform one installation each using KVM guests, real systemd and UFW, and Pebble HTTP-01. The mapping is Ubuntu 24.04 / REALITY, Ubuntu 26.04 / both, and Debian 13 / XHTTP. The VM harness requires hosted KVM and has no TCG fallback. Fresh verifies the pinned Pebble archive before starting the ACME and DNS fixtures. It uses the emitted client links via SSH stdin. CI reports the phase, component and exit status on failure where available. Raw guest logs, credentials and certificate keys stay in the temporary working directory and are not uploaded.

On a development machine, run only safe tests (not an installer):

```bash
mapfile -d '' -t scripts < <(git ls-files -z -- '*.sh')
for script in "${scripts[@]}"; do bash -n "$script"; done
shellcheck --severity=error "${scripts[@]}"
python3 tests/run_ci.py --check-completeness
python3 tests/run_ci.py --suite nonroot
python3 tests/run_ci.py --suite covers
git diff --check
```

Use the canonical runner, not unittest discover. Register each active TestCase in exactly one suite. Targeted tests: python3 tests/run_ci.py --suite nonroot --test test_foundation.Foundation. Use `--suite covers --test test_cover_sites.CoverVariants.test_a1` for one cover shard. The Fresh workflow invokes `bash tests/fresh/run.sh <image> <profile>` on hosted runners only.

For bugs: reproduce RED, minimal fix, same test GREEN, then applicable suite. Do not weaken assertions or skip tests to obtain green. CI at final HEAD and the agreed acceptance level are required before merge. Report PASS / FAIL / IN PROGRESS / NOT RUN / BLOCKED accurately.

## Historical implementation

The pre-foundation snapshot is available at https://github.com/xPROMSx/Xray-Auto-Lite/tree/e15eae411671d6ea069f67f29bad8f40cbdcf897. Old scripts, tests and workflows describe the panel-based implementation, not supported LITE behavior. Reuse relevant code and port its applicable coverage when the corresponding feature is implemented. Do not retain obsolete feature contracts or re-enable old publication workflows.

## Release

No release procedure is active yet. Before the first release, implement a verified reproducible asset, complete CI and real clean-VPS acceptance on the exact main SHA, and obtain owner approval. Do not change README installation instructions or publish automatically.
