# AGENTS.md - rules for any coding agent

This is the single shared rules file for this repository. CLAUDE.md points here and adds only Claude Code specifics (Plan mode).
Do not edit AGENTS.md or CLAUDE.md unless the owner's task says so.

## 1. What this project is (threat model)

- A tool for ONE administrator on THEIR OWN VPS. Not a multi-user service. Not military data.
- A Backup archive is created and restored by the same administrator: it is a TRUSTED input.
  Detect corruption, wrong OS or wrong architecture. Do not defend against a hostile archive author.
- The goal is: it works, and it is easy to maintain. Fewer lines beat more checks.
- 3X-UI AUTO LITE is an independent project. The target is a clean personal proxy installation: one hostname for the LITE stack, RAW REALITY Vision and XHTTP, optional WARP, mandatory Security, native subscriptions, Update and Backup/Restore. Keep real cover sites and operational health checks. Do not manage unrelated software or restrict native panel capabilities.
- The imported AUTO NGINX snapshot is development material, not a supported LITE installation. Do not install it or publish a LITE release until its isolation and acceptance are complete.
- No migration, adoption, Update or Restore of AUTO NGINX installations or archives. Give LITE its own ownership identity and refuse conflicting installations before destructive changes; preserve other applications and SSH. Keep TWPM compatibility through shared nginx routing without taking ownership of TWPM resources.

## 2. Simplicity rules (highest priority, above "be careful")

1. Before adding code ask: can I delete or simplify instead? A PR that only removes
   redundant checks is a valid PR.
2. A new check, guard, validation or fail-closed branch is allowed ONLY for a defect
   reproduced on a real case or a fixture (RED test), cited in the PR.
   "It could theoretically happen" is not a reason.
3. Whose data is it?
   - OWN data (created by this project): validate as needed.
   - FOREIGN data (other software on the VPS: Telegram Web Proxy Manager, the admin's own
     certificates, nginx rules, hooks): NEVER block the operation. Recognize by name or marker,
     then skip or exclude. No byte-exact comparison of foreign generated output.
     No pinned digests of foreign files.
4. One failure = one specific message: which check, which file, which value.
   No generic "incomplete / changed / shared" text covering many checks.
5. One source of truth. Do not create a second copy of a contract (renderer, list of
   versions, expected config text). If a second copy already exists, prefer removing it.
6. No hash or version pins of this project's own files inside this project's own code.
7. No new compatibility layers for old archive or config formats without the owner's approval.
8. If two PRs in a row fixed the same function, STOP. Do not write a third patch.
   Report that the mechanism itself should be simplified and propose a deletion.
9. If a diff adds more lines than it removes, explain why in the report.

## 3. Keep (these protect real data, do not remove)

- Secrets (panel credentials, client UUIDs, keys, tokens, subscription URLs, Backup contents)
  never go to logs, argv, commits, PR text or screenshots. The repository is public.
- Private files stay private (0600 / 0700, root-owned).
- Backup archive integrity, SQLite quick_check, nginx -t before replacing config,
  restoring previous service states on failure, minimal tar path hygiene (no "..", no absolute paths).
- Installation is destructive: never run it on the development machine.
- Never touch a production VPS.

## 4. Workflow

- Work only from the owner's task: Goal / Context / Do / Do NOT / Criterion / Report.
  Do not widen scope. If the task seems to need more, say so in the report instead of doing it.
- Feature branch, focused PR, created as Draft. Local git identity (not global):
  user.name=xPROMSx, user.email=102687702+xPROMSx@users.noreply.github.com.
  Verify author and committer of every new commit. Outside Codex, the owner also permits Proms with the same exact noreply email when the connector cannot set xPROMSx.
- Commit messages and PR text contain no Co-Authored-By, Claude-Session or "Generated with" lines
  (the repository is public). If the platform adds them by default, remove them; this rule
  overrides the default. Re-read the PR description after creating it.
- Mark the PR Ready for review only after the final commit is pushed and local checks pass.
- NEVER, without explicit owner permission: merge, create tags or releases, run Prepare Release,
  change GitHub settings or rulesets, force-push, rewrite history, operate any VPS.
- Bug fix: reproducing RED test -> minimal fix -> same test GREEN -> full suite GREEN.
  Do not weaken assertions, add retries or skip tests to get green.
- When removing a check, remove only the tests that assert the removed behaviour, and list them
  (names and why) in the report. Keep every other test green.
- Tests: run through tests/run_ci.py only (never unittest discover). Register every new test class
  and run --check-completeness. Exact commands are in CONTRIBUTING.md.
- CI, required checks and protected job names: see CONTRIBUTING.md.
- Changes to tests and workflows always run full CI once the LITE workflows are adapted and active. Until then, report unavailable checks as NOT RUN or BLOCKED. Do not activate inherited publication workflows.
- Report honestly: exact HEAD, CI state per job as PASS / FAIL / IN PROGRESS / NOT RUN,
  what was read, what was not, which test level the change needs
  (0: CI only; 1: one command on a ready test server; 2: full clean-VPS test).

## 5. Project facts that must not drift

- Project-owned assets follow one selected ref (PROJECT_REF: main, a 40-hex SHA, or vX.Y.Z tag).
  No per-file fallback to main.
- Panel and Xray versions: read verified_panel_release() in x-ui-latest.sh. Do not copy them elsewhere.
- Keep attribution and licenses (lineage GFW4Fun/x-ui-pro -> mozaroc/x-ui-pro -> mozaroc/3x-ui-pro, MHSanaei/3x-ui, LibreSpeed LGPL, GPL-3.0-only notices, additional terms in docs/NOTICE.md). Keep the credit line from docs/NOTICE.md in the installer start screen and main menu.
- For every original website article (including `docs-site/start.md` and individual guides under `docs-site/guides/`), keep a visible attribution notice in the Markdown source at the end of the article: copyright and authorship, the original public article URL derived from `site_url` in `zensical.toml`, and a link to the website's terms page (`docs-site/terms.md`). Follow the existing article notice format. `docs/NOTICE.md` is the source of the additional legal terms; the website terms page explains them in Russian. Do not replace the original public URL with a preview URL or add copy restrictions or clipboard modifications. Preserve attribution of third-party material and do not extend our terms to material we cannot license.
- For procedural website guides, explain the goal and expected result, then prerequisites, steps in execution order and a concrete success check. Give direct links to alternative scenarios near the beginning. Each independent scenario must be usable from preparation to verification without switching to another scenario; shared prerequisites and a clearly linked common verification are fine when genuinely identical. Put warnings and required commands before the actions they concern. State the machine and account for commands and the exact UI labels. Separate optional maintenance and rollback from the normal success path. Re-read the final guide as a novice before reporting completion. Preserve existing public anchors and attribution.
- The old installer identifiers are not LITE compatibility contracts. Replace project-owned identities consistently across code, Backup/Restore, Update and tests; do not rename foreign resources or shared upstream paths indiscriminately.
- Do not modify, delete, rename or translate any README or localized README without the owner's separate explicit instruction. General documentation, cleanup or refactoring permission is not README permission. Preserve donation/support pages, funding configuration, links and resources. Report outdated README claims rather than editing them.
- Architecture description: docs/ARCHITECTURE.md. Release process and local commands: CONTRIBUTING.md.
  Vulnerability reports: SECURITY.md.
