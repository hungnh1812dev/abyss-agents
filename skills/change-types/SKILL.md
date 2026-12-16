---
name: change-types
description: The four change types (Feature, BugFixed, Chore, Break) - who sets the type, the branch each one uses, the CHANGELOG line, the commit type and the release bump it implies. Use when triaging or planning a request, opening a feature or fix, writing a CHANGELOG line, or choosing a release version bump.
---

# Change Types

Every request is exactly one type. The `request-validator` proposes it, the `planner` confirms it in the plan, the manager applies it. Nobody else decides it.

| Type | Use when | Branch | Commit type | Release bump |
|---|---|---|---|---|
| `Feature` | new or changed behaviour users or callers get | `feature/<slug>` | `feat` | minor |
| `BugFixed` | the code does not do what the spec says; the spec stays as it is | `fixed/<slug>` | `fix` | patch |
| `Chore` | no behaviour change: docs, config, tooling, refactor, tests, deps | none (stay on the current branch) | `chore`, `docs`, `refactor`, `test`, `build`, `ci` | none |
| `Break` | existing users or callers must change something: removed or renamed public interface, incompatible API, schema, config or event shape | `break/<slug>` | `feat!` or `fix!` plus a `BREAKING CHANGE:` footer | major |

Rules:
- Pick by what the change does to callers, not by size. A small interface removal is `Break`; a large refactor with no visible change is `Chore`.
- Doubt between two types: the higher bump wins (`Break` > `Feature` > `BugFixed` > `Chore`), and the validator asks the user when it matters.
- A bug whose fix needs a spec or design change is no longer `BugFixed`: it is `Feature` (or `Break`).
- `<slug>`: lowercase kebab-case of the title, at most 40 characters. A branch already named that is reused, never recreated.

## Branch

Branches are made by the manager, locally, never pushed unless the user asks, only on a clean tree, from the integration branch (`Release:` `Branches:` in `project.md`; missing: ask the user once and write it there).
- `Feature` / `Break`: one branch per feature, made when the feature opens. Its tasks and direct requests all commit there.
- `BugFixed` through the independent fix route: made when the fix starts; after the fix commit, switch back to the branch the session was on.
- `Chore`: no branch. It commits on the branch the session is on.

## CHANGELOG line

One line per change under `## Unreleased` in the changelog (`Release:` `Changelog:` in `project.md`; none: skip), written by the manager in the commit that closes the change (the feature close, the fix commit, the chore commit):

```
- Feature(<scope>): <what a user gets> - branch: feature/<slug>
- BugFixed(<scope>): <what was wrong, now right> - branch: fixed/<slug>
- Chore(<scope>): <what changed> - no branch
- Break(<scope>): <what callers must change> - branch: break/<slug>
```

`<scope>` is the bare app or package name, as in `commit-convention`; the parentheses may be dropped when no single app fits.

## Release

`scripts/release.sh spec` suggests each bump from the `## Unreleased` types: any `Break` → major, else any `Feature` → minor, else any `BugFixed` → patch, else (only `Chore`) none. The user confirms each level. Never "minor because it is the usual".
