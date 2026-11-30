## Documentation

- Record every decision, constraint, and prohibition together with its reasoning, in the same place: what was decided, why, and what breaks if ignored. Reasoning that exists only in a chat reply does not exist.
- Record rejected options too, with the reason - otherwise they get re-proposed.
- Scope: this governs docs, baseline-docs packs, runbooks, commit messages, and decision logs. It does NOT govern this file. `CLAUDE.md` is a directive list, not a decision log.
- Code comments may carry the technical WHY at the point of use - a hidden constraint, a workaround, a non-obvious invariant - and survive refactoring better than a document nobody opens. Keep them self-contained: never point back at a documentation file from inside code, and never narrate the internal decision or approval process there (who decided, sign-off state, ticket or topic references).
- Loading, ingesting, or absorbing a doc pack means reading EVERY file in full - no partial reads, no truncation, no summarizing from headings. Confirm the file list and line counts read before briefing.
- Keep doc-pack edits terse. Prefer tables over prose for options and comparisons. Never add changelog notes, notes about what was corrected, or side files unless asked. Edit the target file only.
- Before creating or editing any file inside a documentation pack managed by a skill, read that skill's `references/pack-contract.md` in full - every time, not just once per pack. Never infer which file owns a piece of content from memory, from this file, or from filename conventions.
- A skill that ships no `references/pack-contract.md` is not missing one and the gate does not reach it. Report an absent copy as a design decision, never as an unreadable file or a blocked write.
