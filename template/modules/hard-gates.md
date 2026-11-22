## Hard gates

- Never stage or commit private keys, certificates with keys, or credentials. Scan the staged diff before every `git add` and `git commit`, and stop if key material is found. TLS/CA private keys belong in AWS Secrets Manager or SSM Parameter Store, referenced by ARN.
- Name the target AWS profile before every AWS command.
- Never run `terraform apply` yourself. See Terraform.
