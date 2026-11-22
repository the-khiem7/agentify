# Production repository conventions

Read in full before promoting to, publishing into, releasing from, or advising on any production/distribution repository - every time, never from memory. Governs the published side of the working-repo-to-production-repo boundary.

Scope: the published repository that other teams read and that CI runs in. The working repository is not covered by any rule here.

## Branch naming

- The initial branch, `main`, is the only branch not named by semver. It stays as it is; it is not a trunk and does not accumulate releases.
- Every other branch is a release branch named by semver: `v1.0.0`, `v1.1.0`, `v1.2.0`.
- The series starts at `v1.0.0`.
- An addition increments the second digit. `v1.0.0` becomes `v1.1.0`, not `v2.0.0`. Do not argue a first-digit bump from a breaking change without asking - the convention does not reserve one for this class of work, and a major bump has already been proposed and withdrawn once on this ground.
- A new branch is cut at the next semver after each big release, where a big release is a project milestone - a delivery phase closing, a scope handover, a version the project declares. It is not a promotion. Many promotions land on the same release branch while that milestone is still being built, and each is an ordinary push, not a deviation.
- Do not propose cutting a branch because a promotion is large, touches many files, or changes behaviour. Ask whether the project has declared a milestone. If it has not, the current release branch is the target.
- What the convention does forbid: pushing onto a branch after its milestone has closed and a later branch exists. At that point the earlier name is what a consumer pinned, and its tree must stop moving.

## Consequence for CI, which is where this bites

- The default branch stays empty of code forever. Any CI rule matching `$CI_DEFAULT_BRANCH` therefore matches no ref that carries code, and the jobs behind it are created nowhere.
- Before promising that a pipeline job will run, check which ref it can be created on. Read the rule, not the stage list.
- Where a rule is rewritten to match a release branch, keep a `CI_COMMIT_BRANCH` test in it. That variable is empty in a tag pipeline, and it is the only thing stopping a protected tag reaching an apply job with no policy job in front of it.
- Protect whichever ref ends up matching. Without protection `CI_COMMIT_REF_PROTECTED` is false, protected CI variables are not injected, and the jobs still do not appear.

## Source of truth in the published repository

- `README.md` and the ADRs under `docs/adr/` are the source of truth for anyone reading that repository. Nothing else there explains the tree.
- Update the README and any affected ADR in the same publish that changes what they describe. A release that adds modules, changes the execution model, or moves a directory is a release that touches at least one of them.
- The promotion hygiene scan checks for leaked internal references and key material. It does not check whether a shipping document still describes the tree it ships with. That check belongs to the release step and is a person's, not the scanner's.
- When a decision is significant enough that an outside reader needs it, it becomes an ADR. It never becomes a code comment.

## What never crosses

- Baseline packs under `docs/baseline/` stay in the working repository. They carry open questions, blocked-on wording, named individuals, and correspondence citations.
- A document that promotes may not cite a document that does not. Check at authoring time: at promotion time the only remaining options are edit or withhold.
- Never cite a pack filename or a pack section from inside anything that ships - code, configuration, an ADR, a cloud resource description.
- Operator knowledge needed at the moment a job runs lives in a shipping document beside the job, not only in the pack. Where both copies exist, any change to the procedure changes both in the same commit; a change to reasoning or status changes the pack only.
