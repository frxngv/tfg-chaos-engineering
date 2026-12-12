# Lesson 04: pilot observations

## Preparation evidence - 2026-12-12

Status: **prepared; application deployment has not been performed**.

The assistant fetched the release manifest and license from the fixed source
commit, rendered the local overlay with Kustomize, and performed strict
client-side kubectl dry-run validation. No application resources were created.

The rendered inventory contains 36 objects: one Namespace, twelve Deployments,
twelve Services, and eleven ServiceAccounts. Eleven application/Redis Pods are
expected; the load generator has zero replicas. All active containers have
resource requests/limits and readiness/liveness probes. Services are ClusterIP.
See [resource budget](resource-budget.md) for calculated configuration totals.

An initial Docker query from the assistant's restricted session was denied.
A subsequent approved read-only check outside that sandbox reported sixteen
CPUs and 7,979,536,384 bytes visible to Docker. The node query reported sixteen
allocatable CPUs and 7,792,516 KiB memory. This is not a report of available
Windows physical RAM, application consumption, or a successful deployment.

## Guided execution evidence

| Check | Status |
| --- | --- |
| Same-session baseline with the learning app stopped | Pending |
| Online Boutique image downloads and readiness | Pending |
| Resolved container image IDs | Pending |
| Browse catalog and product | Pending |
| Add to cart and view cart | Pending |
| Mock checkout | Pending |
| Application-profile node/host resource samples | Pending |
| Pod restarts, events, and responsiveness observations | Pending |
| Scale-down and absence of application Pods | Pending |

## Feasibility conclusion

Pending actual execution. Static resource declarations alone do not establish
that Online Boutique fits with traffic, monitoring, or a chaos controller, or
that the complete original proposal is achievable on this laptop.
