# Contributing to XRAY AUTO LITE

**Development status:** the foundation is not an installable release. Do not run the inherited AUTO NGINX installer or publish LITE before acceptance.

## Development

Branch from main and open one Draft PR per agreed task. Keep scope focused. Read AGENTS.md and docs/ARCHITECTURE.md. Do not change README or support assets without the owner's separate permission. Preserve attribution and licensing; see docs/NOTICE.md and THIRD_PARTY_NOTICES.md.

Use repository-local Git identity xPROMSx <102687702+xPROMSx@users.noreply.github.com>; verify both author and committer. Keep PR and commit text free of generator attribution trailers. Mark Ready only after the final commit is pushed and necessary local checks pass. No merge, tags, releases, GitHub settings changes or VPS operations without explicit owner permission.

## Tests

The current active workflow is LITE CI / Foundation. It runs on PRs to main (Draft included), pushes to main and manual dispatch, with read-only permissions. All current active tests run; no legacy jobs or publication workflows are enabled. Add real integration and clean-VPS coverage together with implemented features. No claim of installation acceptance at this stage.

On a development machine, run only safe tests (not an installer):

```bash
mapfile -d '' -t scripts < <(git ls-files -z -- '*.sh')
for script in "${scripts[@]}"; do bash -n "$script"; done
shellcheck --severity=error "${scripts[@]}"
python3 tests/run_ci.py --check-completeness
python3 tests/run_ci.py --suite nonroot
git diff --check
```

Use the canonical runner, not unittest discover. Register each active TestCase in exactly one suite. Targeted tests: python3 tests/run_ci.py --suite nonroot --test test_foundation.Foundation. Use a disposable environment for future privileged/systemd tests.

For bugs: reproduce RED, minimal fix, same test GREEN, then applicable suite. Do not weaken assertions or skip tests to obtain green. CI at final HEAD and the agreed acceptance level are required before merge. Report PASS / FAIL / IN PROGRESS / NOT RUN / BLOCKED accurately.

## Historical implementation

The pre-foundation snapshot is available at https://github.com/xPROMSx/Xray-Auto-Lite/tree/e15eae411671d6ea069f67f29bad8f40cbdcf897. Old scripts, tests and workflows describe the panel-based implementation, not supported LITE behavior. Reuse relevant code and port its applicable coverage when the corresponding feature is implemented. Do not retain obsolete feature contracts or re-enable old publication workflows.

## Release

No release procedure is active yet. Before the first release, implement a verified reproducible asset, complete CI and real clean-VPS acceptance on the exact main SHA, and obtain owner approval. Do not change README installation instructions or publish automatically.
