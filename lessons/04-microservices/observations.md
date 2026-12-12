# Lesson 04: pilot observations

## Preparation evidence - 2026-12-12

Status: **initial pilot complete, including user feedback and confirmed
application scale-down**.

The assistant fetched the release manifest and license from the fixed source
commit, rendered the local overlay with Kustomize, and performed strict
client-side kubectl dry-run validation. No application resources were created
during preparation; the subsequent user deployment is recorded below.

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
| Same-session baseline with the learning app stopped | Three user samples collected; see below |
| Online Boutique image availability and readiness | Eleven Pods confirmed ready; zero restarts at initial check |
| Resolved container image IDs | Recorded in the initial read-only API snapshot |
| Browse catalog and product | User confirmed both operations worked |
| Add to cart and view cart | User completed the guided shopping workflow |
| Mock checkout | User confirmed order confirmation was obtained |
| Application-profile node/host resource samples | Three user samples collected; see below |
| Pod state and restarts after functional checks | Eleven Pods 1/1 Ready and Running; zero restarts in supplied listing |
| Detailed events and responsiveness observations | User reported normal responsiveness; detailed event history not collected |
| Scale-down and absence of application Pods | Confirmed by scale output and an empty namespace Pod listing |

## Before-deployment baseline - 2026-12-12

The user first confirmed the existing node was Ready and the previous learning
Deployment was scaled to 0/0 with no application Pods listed. The user then
provided three screenshots of timestamped node and Windows memory observations.
Times below are the printed start of each command block, in Europe/Madrid
(UTC+01:00), shown to the second; the subsequent commands were not simultaneous.

| Sample | Time | Node memory usage (MiB) | Node CPU reported by Docker | Windows total RAM (GiB) | Windows available RAM (GiB) |
| --- | --- | ---: | ---: | ---: | ---: |
| 1 | 18:27:11 | 637.7 | 17.78% | 15.35 | 3.15 |
| 2 | 18:28:15 | 647.6 | 17.70% | 15.35 | 3.12 |
| 3 | 18:29:33 | 630.8 | 16.52% | 15.35 | 3.12 |

Simple arithmetic means across these three observations are 638.7 MiB node
memory, 17.33% Docker-reported node CPU, and 3.13 GiB available physical RAM in
Windows. These are descriptive sample means, not time-weighted averages or
evidence of long-term steady state. Samples were approximately 64 and 78 seconds
apart, rather than at an exact thirty-second cadence.

All three Docker outputs displayed the same 7.432 GiB memory denominator. That
figure is not additional free Windows memory. The node's usage and Windows's
available physical RAM are different measurements and must not be added as
independent capacity. No Online Boutique Pods were deployed during this baseline.
Other open host applications were not enumerated in the supplied evidence.

For comparison, collect the same measurements after deployment and startup have
settled, recording traffic state and retaining a consistent host workload. This
baseline alone does not demonstrate that the complete monitoring/chaos stack fits.

## Initial application readiness - 2026-12-12

The user reported all eleven Pods Running and Ready and shared the startup watch
output. The output showed intermediate ContainerCreating and Running-but-not-ready
states followed by readiness transitions. The displayed Pod ages are not a
controlled measurement of total deployment duration.

The assistant subsequently made a read-only Kubernetes API query and saved the
resolved image identities and deployment counts in
[initial-image-identities.json](evidence/initial-image-identities.json). The query
confirmed eleven Pods, eleven ready application containers, and zero recorded
container restarts. All eleven intended Deployments were 1/1 Ready; loadgenerator
remained at zero desired and zero ready replicas. No resources were changed by
that verification.

This establishes image availability and Kubernetes-reported readiness. The
subsequent browser operations and measurements are recorded below. Health probes
alone do not demonstrate that every shopping operation works.

## Functional user checks

The user accessed the frontend through a loopback port-forward at
`http://localhost:8080/` and confirmed that the catalog and product-detail pages
worked. After being guided through the cart and mock checkout, the user confirmed
that order confirmation was obtained. These are user reports in chat, not an
automated transaction log. An order identifier was not recorded.

This demonstrates one successful manual shopping journey with the selected
profile. It does not measure purchase success rate, latency, throughput, or
behavior under a fault. The synthetic load generator remained disabled in the
configured profile; exact background/probe traffic was not measured.

## Application-profile samples - 2026-12-12

The user was instructed to stop browsing, allow recent activity to settle, and
retain the same host applications before taking these observations. Times below
are the printed starts of the command blocks in Europe/Madrid (UTC+01:00), shown
to the second. The Docker and Windows queries followed each timestamp.

| Sample | Time | Node memory usage (GiB) | Node CPU reported by Docker | Windows total RAM (GiB) | Windows available RAM (GiB) |
| --- | --- | ---: | ---: | ---: | ---: |
| 1 | 18:59:52 | 1.180 | 23.60% | 15.35 | 1.48 |
| 2 | 19:01:27 | 1.167 | 12.19% | 15.35 | 1.41 |
| 3 | 19:03:03 | 1.168 | 18.93% | 15.35 | 1.41 |

The first Docker memory value was displayed as 1.18 GiB; the trailing zero above
is formatting, not additional measurement precision. All three samples showed
579 PIDs and a 7.432 GiB memory denominator. Samples were approximately 95 and
96 seconds apart, not at an exact thirty-second cadence.

A subsequent user-supplied Pod listing showed all eleven application/Redis Pods
Running and 1/1 Ready, with zero recorded restarts and displayed ages of about
24 minutes. This is a point check, not continuous monitoring of every condition
throughout that period. Detailed event history was not inspected.

### Exploratory comparison

| Measurement | Before deployment: three-sample mean | After functional checks: three-sample mean |
| --- | ---: | ---: |
| Node-container memory | 638.7 MiB (about 0.624 GiB) | About 1199.8 MiB (1.172 GiB) |
| Node CPU reported by Docker | 17.33% | 18.24% |
| Windows available physical RAM | 3.13 GiB | About 1.43 GiB |

Means are simple arithmetic means of the rounded displayed values, not
time-weighted averages. The sampled node-memory increase is approximately
561.1 MiB (0.548 GiB). Available Windows physical RAM decreased by approximately
1.70 GiB. Those two changes describe different scopes and must not be added
together or treated as identical measures of application memory.

In particular, the host-memory change may include WSL/Docker behavior, image
cache and other system or application activity. The set of other open host
applications was not independently verified. These exploratory samples cannot
isolate a causal per-service memory cost, establish steady state, or determine
the maximum sustainable workload. CPU values varied substantially within the
postdeployment samples, and no controlled CPU-cost conclusion is drawn.

## User-reported responsiveness and cleanup

The user assessed that the laptop had responded normally throughout the test.
This is subjective usability feedback, not a measured UI-latency, paging, or
host-pressure result.

The user stopped the application profile with:

```powershell
kubectl --kubeconfig ..\03-kubernetes-basics\kubeconfig.local.yaml -n online-boutique scale deployment --all --replicas=0
```

The screenshot confirmed scaling all twelve Deployment objects, including the
already disabled load generator. The subsequent namespace Pod query returned
`No resources found in online-boutique namespace.` This confirms that no
application Pods remained in that namespace at the check.

The namespace, Services, ServiceAccounts, cached images, and Kind node were not
deleted. Redis's upstream `emptyDir` data is temporary and is not preserved
across Pod removal. Reapplying the local overlay restores the initial profile.

## Feasibility conclusion

**Provisional result:** Online Boutique v0.10.7 is a workable candidate for the
next pilot stage on this setup: all eleven intended Pods became ready, a manual
shopping journey completed, no restarts appeared in the supplied checks, and
the user reported normal laptop responsiveness. Cleanup also completed.

The host had only 1.41-1.48 GiB available physical RAM in the later samples.
Additional traffic, monitoring, and a chaos controller have not been tested
together. Their incremental consumption must be measured before accepting the
full proposed tool stack. This result supports a bounded next experiment, not
a conclusion that the entire original proposal fits or that performance SLOs
have been met.

Lesson 04 is complete for the initial profile without automatic user traffic.
The next step is a bounded traffic/observability pilot, measuring its additional
resource use before combining further components.
