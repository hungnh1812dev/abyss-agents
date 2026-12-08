---
name: release-tag
description: Tag a release of this repo in two sittings - review the changes of each app since its previous app tag, pick the repo and app version bumps, write the CHANGELOG.md entry and the release commit on develop, then on main create the <app>@<x.y.z> app tags (no repo tag) and push them after the user's yes. Use when the user says "tag a release", "release-tag" or "cut a release".
---

# Release Tag

Decision record: `docs/adr/0031-app-tag-release.md` (decision 5). Change log format: `docs/global/FLOW.md` "Versions and change log" rule 2.

All version and tag work goes through `scripts/release.sh`. A release is app tags only; no `v*` tag is created anywhere. Never edit a version or create a tag by hand, never read `.env*`, never push without the user's yes. Stop at the first refusal of the script and show its message.

## Which sitting

Run `git rev-parse --abbrev-ref HEAD`, then:

- **On `develop`**: sitting 1, steps 1-5.
- **On `main`**: if `CHANGELOG.md` has a `## <root version>` heading and at least one app has a version at `HEAD` with no `<app>@<version>` tag (`git tag -l '<app>@<version>'` is empty), go straight to step 6. Otherwise say there is nothing to tag (a release that bumps no app has no sitting 2) and stop.
- **Any other branch**: say the release runs on `develop` (sitting 1) or `main` (sitting 2), and stop.

## Sitting 1 (develop)

1. **Audit, then changes.** First run `pnpm audit --prod --audit-level high` with output to a scratch file. Exit 0: go on. Non-zero: show each high or critical advisory (package, advisory id, dependency path) and stop before any bump. Say the fix is its own change in `pnpm-workspace.yaml` (a range-scoped `overrides` entry when a fixed version exists, `auditConfig.ignoreGhsas` only when none is published and the path takes no untrusted input), never an `--audit-level` or CI flag, and that the release resumes after it is committed. Then run `scripts/release.sh changes`. Show, per app (`cms-api`, `cms-admin`, `web`, `e2e`): current version, its base tag (`previous_tag`), `has_changes` and its commits (subject lines). Show `repo_commits` apart. An app with an empty `previous_tag` has never been tagged: say every commit is listed and its first app tag publishes it.
2. **Repo bump.** Ask major, minor or patch. Recommend from the commit prefixes: `!` or `BREAKING CHANGE` major, `feat` minor, else patch.
3. **App bumps.** For each app ask major, minor, patch or none, recommending from that app's commits (`none` when it has none). When the user picks `none` for an app with `has_changes`, warn that its changes will not be published and ask once more.
4. **Submit.** Show the planned versions (old -> new for the repo and each app, unchanged marked "kept") and ask to submit.
5. **Changelog and release commit.**
   - Draft the full `CHANGELOG.md` entry: repo version and date, the versions table of apps and packages, New features, Changes, Bug fixes and DevOps patches (links to this release's `patch-*.md` files), built from the `## Unreleased` items plus the commits. Show it in full and ask to write it.
   - On yes: run `scripts/release.sh bump --repo <level> [--app <app>=<level>]...` (apps left at none are not passed), then write the entry under the new heading and move the `## Unreleased` items into it.
   - Run `.claude/bin/module-index --check` and `pnpm format:check`.
   - Propose the release commit with the `commit-convention` skill (`chore(root): release <x.y.z>`), asking the user before committing. Tell the user it reaches `main` through the normal develop -> staging -> main pull requests, then to run this skill again on `main`.

## Sitting 2 (main)

6. **Tags.**
   - Run `scripts/release.sh tag`. It fetches `origin/main`, requires `HEAD` to equal it, a clean tree and the `CHANGELOG.md` heading, checks each deployed app with `release-apps.sh`, then creates an annotated `<app>@<version>` for every app whose tag does not exist (none: it refuses). It creates no `v*` tag and never pushes.
   - Show the tags created and the push commands it printed (at most three tags each, deployed apps first, `e2e` last). Ask once before pushing.
   - On yes: run the printed push commands in order, one at a time, and tell the user each pushed deployed tag starts its own release run.
