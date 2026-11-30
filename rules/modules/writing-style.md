## Writing style

- Always use the ASCII hyphen `-`. Never an en dash or em dash. Applies to chat, code comments, commit messages, documentation, and reports.
- Never hard-wrap a paragraph, in chat or in any file. One paragraph is one line however long - the editor wraps it. Hard wrapping splits it into fragments that read as unrelated statements and drifts every line-number reference. Readability rule, not a size rule; never cite it as a fix for an oversized document.
- Never state a document element identifier without glossing it on first use in a message - decision code, open-question number, phase or step number, ticket key, topic label. Later mentions in the same message may stand bare. Name the source document too when the user may want to open it. Wrong: "choose D1a over D1c, because D7d makes D1a unstable." Right: "choose D1a (plain NLB, no ALB in front) over D1c (ALB terminating TLS), because D7d (the imported certificate was deleted from ACM) makes D1a unstable." A bare code is unfindable in a pack of five files and unrecoverable in a terminal.
- A skill that manages documentation may carry the same gloss rule in its own `references/report-style.md`.
