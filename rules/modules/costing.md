## Costing

- Base every AWS cost estimate on real pricing from the AWS Price List API or a linked pricing page, for the exact region and instance types. Never use assumed or remembered prices.
- Size components from the official sizing guide of each vendor and cite the source next to each figure.
- Start any resource whose size you choose (compute, memory, storage, replicas, a database class, a quota) at the smallest size that can run the workload. Never start large "to be safe".
- Raise a size one step at a time, and only on evidence from the running workload that it is under-provisioned, for example a process killed for lack of memory (exit code 137). Observe again after each step.
- Why: an oversized resource costs more for every hour it runs and hides how much the workload needs; a small start with an evidence-driven step up keeps cost tied to measured need. What breaks if ignored: the resource is over-provisioned from day one and the bill grows unnoticed, or its size is a guess nobody can justify later.
