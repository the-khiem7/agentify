## Skill repositories

- A skill repository meant for publishing documents its install as the `npx skills add <owner>/<repo>` route in the README and every other reader-facing page. The junction tool in `{{paths.skills_root}}\.Junction` is {{owner.short_name}}'s own local install; it never appears in a published README, landing page or release note.
- The junction rule in a repository's `AGENTS.md` still governs how {{owner.short_name}} installs it on this machine; do not run `npx skills add` for a skill {{owner.short_name}} links by junction, it overwrites the junction with a copy.
