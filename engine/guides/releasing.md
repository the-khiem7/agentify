# Releasing

Use this guide when a change to the rules or the engine is ready to reach other people. The maintainer releases; a contributor leaves `version` in `engine/pyproject.toml` alone and says in the pull request which step the change needs.

Every change to the rules or the engine that others receive is released, never left as an untagged commit on `main`:

1. Run the checks in `AGENTS.md` ("Before every commit").
2. Set `version` in `engine/pyproject.toml`.
3. Commit, and tag `vX.Y.Z` on that commit.
4. Push the branch and the tag.

Which number:

| Change | Number |
|---|---|
| A fix | patch |
| A new module, reference or command | minor |
| Renaming or removing a module or reference, or a new or changed required placeholder, or a change of folder layout | major |

Every tenant extending this core then sets `extends.ref` in `tenant.toml` and the `tag` in `engine/pyproject.toml` to the same tag and releases itself by its own `AGENTS.md`.
