## Agent Skills Continuous Improvement

After every turn that ran a skill, end the reply with a short brief, write each sentence with prefix ASCI <numbers>:

- Blocks: any skill rule that stopped, slowed, or contradicted the work. Quote the rule and say what it blocked.
- Improvements: any change to a skill that would help. State what to change, why, and the expected effect.
- Write "none" for either when there is nothing. Do not invent items.
- Language: Exclusively English for this section

Exceptions - the brief follows this table in a turn where the skill runs under the condition:

| Skill | Condition | Brief |
|---|---|---|
| `smart-compact` | the skill auto-sends `/compact` into the agent's own Orca pane | skipped - one-line reply so the turn ends and compaction starts sooner; written as usual when auto-send is not used or fails |

Apply a brief item to a skill only after the user approves that item. Make the change in that skill's own source repository, following whatever layout rule that repository defines, and record the change and its reasoning there - never in the project repo being worked on.
