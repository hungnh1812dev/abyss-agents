---
name: test-tiers
description: How much runtime testing a unit or checklist needs - tier 1 unit + integration, tier 2 e2e against the apps in dev mode, tier 3 the full production-like stack - when each tier runs and who starts which stack. Project-agnostic; the commands come from `<status_dir>/project.md`. Preloaded by the manager, planner, builders, qc and security-qc. Checklist format, access preflight and progress file - `checklist-runs`; `<local_env>` and git in scratch copies - `local-env`.
---

# Test Tiers

The full stack is slow to build and start. Use the lowest tier that can show the change.

## Settings

`test_tiers` in `AGENTS-SETUP.md` (repo root) sets which tiers each check may use. Read it before you pick, draft or run a tier. A missing key takes its default; where a tier list or a number elsewhere in the agents and skills differs, the setting wins.

| Key | Sets | Default |
|---|---|---|
| `unit` | tiers of one unit: the builder's `Checks needed` and the per-unit security-qc review | `[1, 2, 3]` |
| `checkpoint` | tiers of a phase checkpoint's checklist | `[1, 2, 3]` |
| `feature` | tiers of the feature checks and the feature checklist | `[1, 2]` |
| `focus_specs_max` | most focus specs in a gate row | `8` |
| `session_report_min` | minutes before a qc or security-qc session reports (`slow: yes`) | `35` |

- Tier 1 always runs, listed or not.
- **A tier not in the list is off for that check:** no stack is started for it. A checklist row only that tier can show is still written, with `Status` `n/a` and `Note` `tier <n> off` (the gate row too), so the gap stays visible; never move it to a lower tier that cannot show it. In a unit, report it as `not verified dynamically (tier <n> off)`; it is no question and does not hold the commit.
- Bug reproduction and its re-check use the tier their brief names, whatever the lists say.

## The tiers

| Tier | What runs | Enough for |
|---|---|---|
| **1** | The `unit test` and `integration test` commands. No stack | A behavior-preserving change (refactor, move, internal logic) with no change to a user flow, page or API response |
| **2** | e2e single specs against the apps in dev mode (`dev stack`: backing services from ready images, no image build). For UI, qc also walks the changed screens with the browser tool `project.md` names MCP | A changed user flow, page, endpoint or API response |
| **3** | The `full stack` (built images, proxy, production build and settings) with its stack checks, and the e2e specs of the run: the gate set at a phase checkpoint (the full suite is run by the user by hand) | What dev mode cannot show (below); every phase checkpoint (gate run); once per feature (final run) |

Tiers 2 and 3 start from a green tier 1.

**Tier 3 is required when the diff touches:** container, image, compose, infrastructure or proxy files; the env schema, config loading or a new startup config key; CORS, cookies and their flags, security headers, CSP, redirects; sessions or auth shared across apps or origins; deploy, migration or init entry points; production-only behavior; anything under `Tier 3 also when` in `project.md`.

## When each tier runs

| Check | Tiers |
|---|---|
| Phase checkpoint (one per phase, at its end) | the tiers its rows hold within `test_tiers.checkpoint`, lowest first; tier 3 is a gate run |
| Feature checks (once per feature, after its last phase checkpoint) | the `test_tiers.feature` tiers of its rows; no full e2e suite (the user runs it by hand, `apps/e2e/README.md`) |
| Feature checklist | the `test_tiers.feature` tiers of its rows, lowest first; without tier 3 in the list, no tier 3 row runs ("Carried results") |
| One unit (builder's checks, per-unit security-qc review) | the lowest in `test_tiers.unit` that can show it |

Checklist rows run grouped by tier, never row by row or checkpoint by checkpoint: each row runs only at the tier in its `Method`. Take the tiers present in the checklist (all its rows, whatever checkpoint they came from), lowest first; run every tier 1 row in **one** tier 1 run, then every tier 2 row in one tier 2 run, then every tier 3 row in one tier 3 run (one stack start each), qc first, then security-qc on the same stack. A tier no row holds is not run (rows only at T1 and T2 → tier 1 then tier 2, no tier 3). A failed row does not stop higher tiers; its fix is re-checked in a later run of its own tier (tier 3: "Tier 3 re-test rounds" below).

## Gate runs and carried results

A phase checkpoint runs a small e2e set; the whole suite runs once per feature.

- **Gate set:** the e2e specs of a phase checkpoint, the union without repeats of:
  1. the smoke set (`project.md` `e2e smoke set`);
  2. every e2e spec added or changed in the phase diff (`<phase base>..HEAD`);
  3. the focus specs the planner names in the checkpoint's gate row (at most `focus_specs_max`). A row with none: qc picks at most `focus_specs_max` specs that cover the phase's Outputs, and any tier 3 area in the diff.
  qc widens the set with the `affected-e2e` selector (`pnpm e2e:affected --base <phase base> --list`, AE-2 and AE-11 point 1), and by no other means: not the import graph, not app tags. It writes the set and the selector's reasons under the checklist header (`checklist-runs`). If the selector selects the full suite (an unknown file, or a module with no flow and no own spec), the full suite is not run at the checkpoint: the gate row waits for the feature's final run, and qc writes the reason. No runtime file in the diff: the set is empty and the gate row passes with `Note` `scope empty: <reason>`.
- **Gate run:** the tier 3 run of a phase checkpoint: a fresh `full stack` in kept mode with its stack checks but without the e2e suite, then the gate set with the `e2e single spec` command, then every other tier 3 row and the browser rows on that same kept stack.
- **Full suite:** not part of any run. The user runs every e2e spec by hand (`apps/e2e/README.md`, "Run the full suite by hand").
  - **Fail fast:** none. `project.md` `e2e fail-fast: none`: the run goes to the end. A run stopped by hand leaves the row `failed` with the `Record` note below.
  - **Order:** when the runner takes a spec list, the smoke set and the specs added or changed in the feature diff run first.
  - **Record:** a run that stopped leaves the row `failed`, `Note` `stopped at <n> failures after <k> of <total> specs, not run <m>`; qc keeps the not-run list in the run's report file. The row passes only when every spec of the suite has passed in some round.
- **Carried results:** every phase checkpoint passed its tier 3 rows, so the feature checklist keeps each passed phase row `pass` (`Note` `phase <checkpoint> <date>`) and never resets one; its own tier 3 rows are `n/a` (`Note` naming the phase rows that cover them) unless `test_tiers.feature` lists 3. No task and no phase checkpoint runs the full suite unless the user asks.
- **Older checklists:** a `Scoped e2e suite green on the full stack` row, whatever command it names, runs as the gate row, `Note` `gate set`.

## Tier 3 re-test rounds

- **First run:** the first tier 3 run of a checklist: the gate run of a phase checkpoint.
- **Re-test round:** each later tier 3 run of the same checklist after a fix (`RECHECK tier=3`). The first run's stack stays up between rounds; a stack that died is started fresh. qc takes the **fix kind** of the fix commits since the last green round, the first that fits:

| Fix kind | The fix commits change | Re-test round |
|---|---|---|
| `stack` | anything in "Tier 3 is required when" above or `Tier 3 also when` in `project.md` | a fresh run: stack checks and the run's suite |
| `app` | product code of one or more apps or packages, nothing of `stack` | a fresh run; once `project.md` has an `in-place rebuild` command: rebuild and recreate only the changed apps on the kept stack, then the run's suite on it with the `e2e single spec` command |
| `test-only` | only the e2e test package | the **retry set** on the kept stack with the `e2e single spec` command: the failed specs plus every spec that imports a changed shared e2e file (outside the spec files); no rebuild, no restart |

- **The run's suite** of a re-test round: the failed specs and the specs the fix commits add or change; fix kind `stack` or `app` also runs the smoke set. After a run that stopped early ("Fast final run"), the first re-test round also runs the specs it did not reach, so the suite completes without rerunning the specs that passed (a failure late in the run leaves few not-run specs; an early one leaves many, the same work the unstopped run would have done). The gate set and the full suite are never run a second time.
- qc writes the fix kind and what it ran in the row `Note`: `retry set: <specs>`, `in-place: <apps>, <suite>` or `fresh, <suite>`.
- **Full suite limit:** no run starts the full suite. The user starts a full run by hand, outside qc and security-qc.
- **Progress every 10 minutes:** while a qc or security-qc session runs, its `qc-progress.md` line is updated at least every 10 minutes (`checklist-runs`), so the manager sees the session's progress.
- **Session time report:** a qc or security-qc session that has been running for more than `session_report_min` minutes (from its first command) reports at once. At the first step boundary after that (a finished run or a wait), it stops, starts no new run, and returns its report with `slow: yes` and one ledger line per run, even when its checklist is not done. A run still going is reported with its start time and the specs it has so far. Ledger line: `run <k> · <HH:MM–HH:MM> (<m> min) · <n> specs · why: <the selection reason>`, where the reason names the gate set parts or the selector's reasons (`selected.txt` and the selector summary). The manager then decides the next step.
- **Infrastructure failure in a run:** a failure caused by the stack or the machine, not by a spec's assertion: the stack dies or refuses connections, Docker stops, the stack's port closes, or the log has no new line for 10 min. It is never a product failure. qc does not count the spec as failed: it writes `Note` `infra: <reason>, stopped at <n> failures after <k> of <total> specs, not run <m>`, starts a fresh stack from the same commit, and runs only the specs it did not reach (the early-stop rule above). This continues the run; it is not a second full suite run, and the full-suite limit still holds. The same infrastructure failure twice in a row → `blocked` with the log tail.
- Coverage: a regression outside a gate set is found only when the user runs the full suite by hand; a checkpoint does not show it.

## E2E setup (once per project)

Runs before the first tier 3 `CHECK` of a project whose `project.md` `Commands:` has neither an `e2e shard` nor an `e2e fail-fast` line (each is a command or `none: <reason>`; a line, even `none`, means it was decided and is not run again).

- **Who:** qc (`E2E-SETUP`), on the kept `full stack`; it edits only the e2e test dir and writes nothing in `project.md`; the manager records the result there after the user's yes.
- **Scan, no full read:** the runner's config (workers and max-failures flags), then `grep` for shared state: fixed ports, one shared test account or database, serial blocks, global setup that writes data.
- **Trial:** the smoke set (none: the gate set), once serial and once sharded. A spec that passes serial and fails sharded shares state; fix only those specs (isolate their data or accounts). More than 3 such specs, or a fix that needs product code → `blocked` with the list and options; never guess.
- **Result:** the proposed `project.md` lines: `e2e shard: <command> (workers <n>)` or `none: <reason>`; `e2e fail-fast: <flag, N=5>` or `none: <reason>`; plus the spec changes made.

## One stack per tier 3 run

The stack build takes minutes; the e2e run takes most of a tier 3 run. Start the full stack once per tier 3 run and reuse it for everything on the same commit.
- **Start:** kept mode without the e2e suite (`project.md`); no run starts the full suite.
- **Reuse:** before a start, check that the stack runs (`project.md` running check). Reuse it when the `Stack:` line of `handoff.md` (or the `Notes` of the job) names the current `HEAD` and no runtime file changed since (`git status`, `git diff --name-only <its HEAD>..HEAD`); otherwise stop it and start fresh (a re-test round: its fix kind).
- **Record:** who starts, reuses or stops it reports `stack: up <url> HEAD <hash>` or `stack: down`; the manager keeps it as `Stack: up, HEAD <hash>` / `Stack: down` in `handoff.md` `## In progress / next`.
- **Session break:** the stack stays up; the next session reuses it by its `Stack:` line.

## Who does what

- **Builder:** writes the unit's tier and reason in `Checks needed` (`worker-flow`). Never starts the full stack: tier 1 and the dev stack only; a fix only tier 3 shows is proven by qc's re-test round.
- **Planner:** names the focus specs of each phase checkpoint's gate row.
- **qc:** the only one that starts the full stack for a checklist run; stops it when its run and security-qc's are done, keeps it up between tier 3 re-test rounds, works out the gate set of each gate run and picks each round's fix kind. It may add a higher-tier row when the diff touches a tier 3 area; it never lowers a row's tier.
- **security-qc:** never starts or stops a stack. Tier 1: static review. Tier 2: authz, object access, input validation and error bodies on the dev stack. Tier 3: headers, CSP, cookies, CORS, redirects, proxy routing, production-only behavior. A tier 3 item checked while only a lower tier runs is reported `not verified dynamically (needs tier 3)`, never passed.
- **Manager:** runs checklists tier by tier, has qc keep the stack up when security-qc has rows at that tier, stops it after both (a tier 3 stack stays up while a failed row waits for its re-test round). Never starts the full stack for a checklist run; starts it (kept mode without e2e, or reuses a running one) only for a per-unit security-qc review or a `needs tier 3` recheck.

## Missing commands

From `project.md` `Commands:`. When one is missing:
- No `integration test`: tier 1 is the unit tests.
- No `dev stack`: tier 2 runs on the `full stack`; say so in the report. If this keeps happening, the manager suggests a dev-stack task.
- No `full stack`: tier 3 runs the local production build if `project.md` has a command for it; otherwise `blocked`.
- No e2e runner: tiers 2 and 3 are manual or CLI checks; the report says so.
- No `e2e shard` / `e2e fail-fast` line at all: the project was never set up; run "E2E setup" below before its first tier 3 run. A line `none: <reason>`: the gate runs are serial; say so in the report.
- No smoke set: the gate set is the changed and focus specs; the report says so.
