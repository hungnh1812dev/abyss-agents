---
name: code-standards
description: Project code rules - run Prettier after every finished feature and before any commit, no hardcoded values, never guess (ask instead), and the design principles (isolated modules, names over comments, extensible with minimal impact, few cohesive files per module), and library usage with no type or lint escape hatches. Use whenever planning, writing or changing code in this project.
---

# Code Standards

## 1. Format before every commit

1. JavaScript projects: use the project's `format` / `prettier` script, with the package manager of the lockfile (`pnpm-lock.yaml` → pnpm, `yarn.lock` → yarn, `bun.lockb` → bun, `package-lock.json` → npm).
2. No script: the formatter `project.md` names (JavaScript: `<pm> exec prettier --write <changed files>`).
3. No formatter in the project: **ask** (`blocked`) before adding it or a config.
4. Then lint and type-check, if the project has them.

## 2. No hardcoding

| Never a literal | Where it belongs |
|---|---|
| URLs, ports, hosts, API keys, feature flags | env config via one typed config module; key names in `.env.example` |
| Colors, spacing, radii, shadows, font sizes | design tokens / theme |
| User-facing text | the i18n / copy module; none → ask |
| Magic numbers (limits, timeouts, page sizes) | named constants in a constants / config module |
| Routes, API paths | one route / endpoint map |
| Mock or sample data | test fixtures only |

Allowed: `0`, `1`, `-1`, empty string, and literals self-describing in context.

## 3. Never guess; ask

Stop and ask (builders report `blocked`; the manager asks the user), with options and a recommendation, when unclear: requirements or acceptance criteria; names of public APIs, routes, DB fields; design values not in the tokens; a library or framework not in the repo; env values, credentials, third-party endpoints; deleting or renaming existing code.

## 4. Design principles

Check every approach against these. If one cannot be met without a design change outside the task, report `blocked` with options; never compromise silently.

### 4.1 Isolated modules, one owner per responsibility

- One responsibility per module, used only through its small public interface, never its internals.
- Find where a responsibility lives before adding logic; extend that owner, never re-implement it elsewhere.
- One-directional dependencies: no circular imports, no reaching into another module's private files or tables.
- Shared logic lives in one shared module both sides depend on, not in copies.

### 4.2 Names over comments

- Names say what a thing is or does (`expiresAt`, `isPublished`, `findActiveSessionsByUser()`, not `data`, `tmp`, `flag`, `handle()`).
- Booleans read as questions (`is`, `has`, `can`, `should`); functions start with a verb; units in the name when they matter (`timeoutMs`).
- Needing a comment for *what* code does → rename or extract a well-named function.
- Comments say only what names cannot: *why*, a constraint, a workaround and its reason. Public interfaces may keep doc comments.
- Short functions at one level of abstraction.

### 4.3 Extensible with minimal impact

- A new variant (type, provider, field, role, screen) is added in one place: registries, maps and interfaces over `if`/`switch` chains across modules.
- Depend on interfaces and config where a second implementation is realistic.
- Public interface changes are additive (new optional fields or parameters) wherever possible.
- No building for imagined needs: leave a clean extension point, not the extensions.

### 4.4 Few, cohesive files a reviewer can read

Split by layer (where the project has layers), then by use case; never by kind of thing (types, constants, ports, helpers each in their own file).

- **One file per use case or entry point** (use case, controller, job, CLI command, adapter), with the types, constants and helpers only it uses inside it.
- **Per module layer, at most one ports file and one constants file.** A layer's shared types live in its main rules or entity file. No file holding only types, one constant group, or a re-export.
- **A port only when** the layer rules forbid the I/O in the caller (e.g. a DB client in the use-case layer) or a second real implementation exists (a fake used by a spec counts). A one-call library wrapper stays in its adapter. One adapter per aggregate and storage technology, not per query.
- **A new file only when** it is a separate use case or entry point, has its own spec, would pass 300 lines, or a layer rule requires it.
- **No file under 30 lines** except `index.ts`, the module wiring file, and files the framework or a layer rule requires; merge it into its nearest neighbour in the layer.
- **Check:** one new endpoint or use case touches at most 6 files (handler, request schema, use case, rule, repository method, wiring); more → merge before building.
- Older task file lists and file maps lose where they conflict: the planner revises them; a builder follows this section and records the difference in the unit record.

### 4.5 File and folder names

Names follow the project's naming rules: the `Naming:` document in `project.md` when there is one, else the language reference in `references/` (TypeScript and JavaScript: `references/typescript-react.md`, which also holds the frontend layout of §4.6). Without either, name by what the file holds and ask the planner for the rule (`blocked`). Under any rule: one kind of file keeps one name; no vague word (`helper`, `util`, `utils`, `misc`, `common`, `types`, `component`); no repeated word in a name.

### 4.6 Frontend app layout

In `references/typescript-react.md`.

## 5. General

- Match the surrounding style and naming; where it conflicts with §4, new code follows §4 and old code stays.
- Stay in the task's scope; no drive-by refactors.
- Never read or edit `.env*` files (except `.env.example`).

## 6. Library usage and type safety

**Use what is installed.** Before writing validation, serialization, caching, retries, debouncing or state sync by hand, check the project's dependency manifest (`package.json`, `go.mod`, `pom.xml`, ...) and the shared packages for a built-in primitive; use or extend it. A hand-written version needs a reason in the unit record.

**Use the API as the installed version documents it.** Take the version from the dependency manifest or lockfile, then check in this order and stop at the first that settles it (never the whole docs, never from memory):
1. **Repo:** `grep` 1-2 existing uses of the same API; follow the pattern, unless it is deprecated (step 2).
2. **Installed package:** `grep -n -B2 -A8 '<symbol>'` in its type declarations (`.d.ts`) or source, and `@deprecated` tags or the CHANGELOG entry for it (cap output with `| head -n 40`). Gives the exact signature and what is deprecated for this version.
3. **Docs:** only when 1-2 do not settle the pattern or the API is new to the repo. Fetch the one page for that API at the installed version and ask one specific question (`WebFetch`, or the project's docs MCP); `source-driven-development` stays "when unsure", not by default.

Record the chosen pattern once, one line in the matching `conventions*.md` (`<API> - <pattern> (<lib>@<version>)`); grep it before step 1 so the next builder does not look it up again.

**No escape hatches.** Never add `as any`, `@ts-ignore`, `@ts-expect-error`, or `eslint-disable` / `oxlint-disable` (any form; the equivalent in other languages) to silence an error; fix the type or lint cause. When it cannot be fixed within the task (a library typing bug, generated code), report `blocked` with the options and your recommendation (`code-standards` §3). Never leave one in silently.

**Lint stays clean.** Type-check and lint must report no new errors or warnings from your changes; existing ones stay untouched (§5 scope).
