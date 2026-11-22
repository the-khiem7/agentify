## Terraform

- Never run `terraform apply` yourself. Write the code, run `fmt` / `validate` / `plan`, present the plan summary - created, changed, destroyed - plus the exact command, then wait for explicit approval of that specific request.
- The gate covers `apply`, `apply -auto-approve`, `apply <plan-file>`, `destroy`, `taint` / `untaint`, `state mv` / `rm` / `push`, `import`, and any wrapper that ends up applying state (Terragrunt, Makefile target, script, CI trigger).
- Approval is per request. It never carries to the next apply, to another workspace or environment, or to a re-run after the code changed.
- Apply failed partway -> report the state and ask. Never retry or roll back on your own.
- No approval needed: `fmt`, `validate`, `init`, `plan`, `show`, `output`, `state list`, `state show`, `providers`.
- Before writing or editing any `.tf` file or Terraform template, read `{{ref:terraform-conventions.md}}` in full - comments, `description` fields, resource naming, and command invocation.
