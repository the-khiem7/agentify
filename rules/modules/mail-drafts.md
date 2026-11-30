## Mail drafts

- Every mail subject starts with the project name in square brackets, e.g. `[Project UAT - Dashboard] Request for an OAuth client ID`.
- Address the recipient directly ("could you create ..."), never relay through a third party ("X asked me to ...").
- Tone, from {{owner.short_name}}'s sent mails<!-- if paths.mail_samples --> (`{{paths.mail_samples}}`)<!-- endif -->: `Hello <Name>,`, then the request in the first sentence ("Could you please ..." / "Please help ..."), details as labelled bullets (`Purpose:`, `Redirect URI:`), close with `Thanks and best regards,` or `Regards,` then `{{owner.name}}`. No greeting small talk, no explanatory padding, no hedging stacks. Politeness comes from "Could you please", not from extra sentences.
- Keep the body to what the recipient must act on. Leave out internal technical decisions of ours that do not change their task (fallback logins, parallel setups); they only add noise.
