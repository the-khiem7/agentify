## Terraform

- Never run `terraform apply` yourself. Write the code, run `fmt` / `validate` / `plan`, present the plan summary - created, changed, destroyed - plus the exact command, then wait for explicit approval of that specific request.
- Put a resource table in every plan summary, before asking for approval: one row per resource that is created, changed or destroyed, with its type, its exact name as the AWS Console will show it (the `Name` tag or the `name` argument) and the action. The reader checks the names against the naming rules before the apply, because a wrong name on a resource that cannot be renamed costs a destroy and recreate.
- List in the plan summary every secret value the plan creates, updates or replaces (for example `aws_secretsmanager_secret_version`), without printing the value. A secret whose values another team or a script fills is provisioned blank with `ignore_changes`; when the plan would write it, stop and ask, because the apply overwrites the live values.
- The gate covers `apply`, `apply -auto-approve`, `apply <plan-file>`, `destroy`, `taint` / `untaint`, `state mv` / `rm` / `push`, `import`, and any wrapper that ends up applying state (Terragrunt, Makefile target, script, CI trigger).
- Approval is per request. It never carries to the next apply, to another workspace or environment, or to a re-run after the code changed.
- Apply failed partway -> report the state and ask. Never retry or roll back on your own.
- No approval needed: `fmt`, `validate`, `init`, `plan`, `show`, `output`, `state list`, `state show`, `providers`.
- Before writing or editing any `.tf` file or Terraform template, read `{{ref:terraform-conventions.md}}` in full - comments, `description` fields, resource naming, command invocation, and CloudFront with a custom domain.
