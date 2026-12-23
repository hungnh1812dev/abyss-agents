# graphify
- **graphify** (`.claude/skills/graphify/SKILL.md`) - any input to knowledge graph. Trigger: `/graphify`
When the user types `/graphify`, use the installed graphify skill or instructions before doing anything else.

# Paths
- Paths come from `AGENTS-SETUP.md` at the repo root: `<status_dir>`, `<docs_dir>`, `<e2e_dir>`, `<local_env>`, `<code_graph>`, `<module_index>`. A `null` key means the feature is off. Agents never hard-code a path from that file.
- The same file holds the agents' settings: `models`, `commit_ask`, `session_break` (with the `session_*` limits) and `test_tiers`. A missing one takes the default named in the agent or skill that uses it.
