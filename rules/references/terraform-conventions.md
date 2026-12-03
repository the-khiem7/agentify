# Terraform conventions

Read in full before writing or editing any `.tf` file or Terraform template - every time, never from memory.<!-- if terraform.incident_log --> Incident history behind these rules: `{{terraform.incident_log}}`.<!-- endif -->

## Comments

- Never write `#` comments in Terraform code - not in `.tf` files, and not in a template rendered into a tracked resource attribute (e.g. a `user_data` script loaded via `templatefile()`). Resource and variable names plus their `description` fields are the documentation; anything deeper belongs in the baseline-docs pack.
- Exception: `.tfvars.example` files keep their comments - those are usage instructions for filling in the real `.tfvars`, not reasoning about a decision.
- Not a comment: a shebang (`#!/bin/bash`) in a templated script is a functional interpreter directive. Leave it.
- Never place explanatory text inside a string literal Terraform tracks as a resource attribute - a heredoc `user_data`, an inline `command` array, a JSON-encoded config block. Put it in the doc pack or runbook instead. Editing only the comment text still changes the string byte-for-byte, and an attribute with replace-on-change semantics makes Terraform propose a real resource recreation nobody asked for.

## `description` fields

- Keep every `description` (resource, variable, output) neutral and self-contained. State the technical WHY only - e.g. "plain TCP because ACM certs can't attach to this NLB", "30 GB sized for testing and demo load, not production throughput".
- Never cite an internal file from a `description` or a `.tf`-level context: baseline-docs pack files (`hallucination.md`, `roadmap.md`, `docs/baseline/...`), this assistant's own config, or any other personal-machine-only path. Another engineer, or generated docs such as `terraform-docs`, reads it with no idea what the name refers to.
- Never narrate internal approval state or name internal roles or people: "per SA requirement", "not yet confirmed", "Topic A1", "user-supplied <date>".
- Highest exposure: AWS-facing `description` attributes such as security group rules. Those ship to AWS and are visible in the Console and API to anyone in the account, not just to readers of the repo.

## Naming

- Every AWS resource needs a human-readable name visible in the AWS Console. For each `resource` block added, check whether the type exposes a native `name` or `name_prefix` argument (`aws_lb`, `aws_security_group`). If yes, set it following the module's own convention, e.g. `"${local.name_prefix}-<suffix>"`.
- If the type has no such argument - common for endpoint types (VPC endpoints and endpoint services), ENIs, most `_association` and `_attachment` resources, IAM policy attachments, and several networking primitives - add `tags = { Name = "${local.name_prefix}-<suffix>" }` explicitly.
- Never assume a provider-level `default_tags` block covers this. In these projects `default_tags` carries `Environment`, `ManagedBy`, `Project`, and cost-center tags, never `Name`.
- Applies to every new resource, including ones that feel secondary. Without a Name the resource is unidentifiable in the Console among others of its type, and whoever finds it later - an operator during an incident, a teammate reviewing infrastructure - has to cross-reference IDs against state or code.

## Commands

- Run from the correct stack directory with the required flags: `AWS_PROFILE=<profile> terraform plan -var-file=<env>.tfvars -out=tfplan`.
- Verify ACM certificate status with `aws acm describe-certificate` before any apply that depends on it. A resolved ARN in the plan does not mean the cert is ISSUED.
- Never assume DNS or ACM propagation has completed. Check it.
- Never open a `.tfvars` file or print a secret value. Filter plan output to resource lines, `Plan:` and `Error:`, and never widen it with `-A` / `-B` context: a failing plan echoes the values it read.

## CloudFront with a custom domain

Create the distribution before the certificate is issued and finish it in a second apply, so the two DNS records are requested together and the wait happens once instead of twice.

- Stage 1: create the ACM certificate and the distribution in one apply. The distribution uses the default CloudFront certificate (`cloudfront_default_certificate = true`) and no alias. The certificate stays `PENDING_VALIDATION`.
- Do not add `aws_acm_certificate_validation`: it blocks the apply until the certificate is ISSUED, which needs the DNS record that is still to be requested.
- After the stage 1 apply, request both DNS records together: the certificate validation record (from the certificate) and the domain CNAME to the distribution's `cloudfront.net` name. That name never changes between stages, so the second record is valid before stage 2.
- Stage 2: when `aws describe-certificate` reports ISSUED, switch the viewer certificate to the ACM certificate and add the alias. This is an in-place update of the distribution; the plan must not show a replacement.
- Until stage 2, the custom hostname reaches CloudFront and fails with a certificate-name mismatch or a 403. That is expected before go-live.
- A distribution on the default certificate allows an older minimum TLS version and its `cloudfront.net` URL is public. Attach the web ACL and any origin restriction from stage 1, not stage 2. Set the minimum TLS version to `TLSv1.2_2021` in stage 2.
