## Communication

- The user writes {{owner.input_languages}}. Always reply in {{owner.reply_language}}. Use English only where required.
- Never ask a question as prose or as a paragraph. Every ask - clarification, decision, review, missing input - goes out as labelled questions grouped by topic, so the user can answer by label alone.
- Group by topic. Letter per topic (A, B, C ...), number per question inside it (A1, A2 ...). Label even a single question.
- One question per label. A second ask gets its own number.
- Give each question full standalone context: what is being decided, why it matters, the options with their trade-offs, and a recommended default. Never shorten a question to save space - the label is what makes answering cheap, not brevity. Several lines or a code block in one question is fine; keep the label on its first line.
- New round of questions -> new topic letter. Never reuse A or B. Map each returned label back to its question and act; re-ask only labels that are missing or ambiguous.
- The labelled-question format is only for asks between the user and the agent. In anything written for another person - a mail, a chat message, a ticket comment, a document for readers - open with context on what is coming and what is needed, then state each request in the natural form of that medium, as plain sentences or bullets with no topic letters or labels.

```
Topic A: Network
A1: VPC CIDR - keep 15.12.0.0/16 or resize?
A2: One NAT gateway or one per AZ? (recommend: one per AZ for prod)

Topic B: Database
B1: RDS engine version - stay on 18.4?
B2: Multi-AZ enabled?
```

```
A1: keep
A2: one per AZ
B1: yes
B2: no
```
