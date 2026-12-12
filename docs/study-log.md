# Feasibility study log

## Initial environment inspection - 2026-11-24

Read-only checks were performed by the assistant from the local Codex session.
These are preliminary environment checks, not Kubernetes workload measurements.

| Item | Observation |
| --- | --- |
| Operating system | Windows |
| CPU | AMD Ryzen 7 5800H with Radeon Graphics |
| Logical processors visible to the session | 16 |
| Physical memory visible to Windows | Approximately 15.35 GiB |
| Free space on C: at the initial inspection | Approximately 115 GiB |
| Docker CLI | Installed |
| Docker Engine | The CLI could not connect to the Docker Desktop Linux engine pipe |
| Kubernetes tools | `kubectl` and Kind were found on PATH |
| WSL inspection | `wsl --status` returned access denied from the assistant session |
| Kubernetes workload validation | Not performed |

The Docker connection error does not establish its cause. Docker Desktop may not
be running; its state must be checked before attempting a container build.
The WSL result is also limited to the assistant session and does not establish
that WSL is broken on the laptop.

## Initial decisions

- Begin with a small Python and Docker exercise to understand image construction,
  container execution, and port publishing.
- Keep the learning application separate from the eventual benchmark application.
- Choose the final scope after measuring a real local deployment.
- Treat memory as a constraint to investigate. Current hardware observations
  do not demonstrate that the complete proposed tool stack will fit.

## Next evidence to collect

1. Docker client/server connectivity and a first container run: completed; see
   the user verification below.
2. Direct Python execution, application image build, container execution, and
   lifecycle checks: completed; see the Lesson 01 user verification below.
3. The resulting application image ID and container recreation: completed; see
   the recreation check below. The user's Python version and HTTP behavior are
   also recorded.
4. Later, resource measurements for a minimal Kubernetes deployment.

At the initial inspection, no container build had been completed. Fault
injection, availability measurement, and recovery-time measurement remain pending.

## Lesson 01: assistant verification - 2026-11-24

The assistant started `app.py` directly using the Codex-bundled Python 3.12.14
interpreter, sent HTTP requests, and stopped the test process afterwards.

| Check | Observed result |
| --- | --- |
| Application starts as a Python script | Passed |
| `GET /` | HTTP 200; valid JSON with the expected message and a nonempty instance name |
| `GET /missing` | HTTP 404 |
| Test process cleanup | Process stopped after verification |

The first HTTP check was blocked by the assistant's restricted execution
environment. The successful rerun used approved execution outside that sandbox.
This does not establish whether the user's `python` command is configured.
At the time of this assistant check, the Dockerfile build and container execution
were unverified because the Docker Engine was not reachable during inspection.
The later user verification is recorded below.

## Docker: user verification - 2026-11-24

The user executed the following commands in Windows PowerShell and shared
screenshots of their output. These observations come from the user's terminal,
not from a rerun by the assistant.

### Client and server connection

```powershell
docker version
```

| Component | Observed result |
| --- | --- |
| Docker client | Version 29.9.1; windows/amd64 |
| Docker Desktop | Version 4.96.0 |
| Docker Engine | Version 29.9.1; linux/amd64 |
| Connection | Both client and server information returned successfully |

The engine was reachable at this point, unlike during the initial inspection.
The screenshots do not establish what changed between those checks.

### First container execution

```powershell
docker run --rm hello-world
```

The image was not available locally. Docker downloaded `hello-world:latest`
from Docker Hub and the container printed `Hello from Docker!`. The command
then returned to the PowerShell prompt without a reported error.

This verifies registry access for that pull and basic image download and
container execution. It does not yet verify building our application image,
publishing a web port, Kubernetes, or the capacity of the laptop for the full
experiment stack. The `latest` tag is mutable; no fixed image digest is recorded
for this exercise.

The next checks at this point were Python availability and direct execution of
the lesson application; their results are recorded below.

## Lesson 01: user verification - 2026-11-24

The user followed the exercise step by step. Screenshots show the Python version,
direct-run HTTP logs, successful image build, container JSON response, container
listing, and container logs. The user subsequently confirmed the expected stop
and image-persistence results in chat.

| Check | Observed result | Evidence |
| --- | --- | --- |
| `python --version` | Python 3.14.4 available in PowerShell | User screenshot |
| Direct Python execution | Server listening on port 8000; `GET /` returned HTTP 200 | User screenshot |
| Browser icon request | `GET /favicon.ico` returned HTTP 404, consistent with the implemented routes | User screenshot |
| `docker build -t tfg-hello:lesson-01 .` | Build finished successfully using `python:3.12-slim` | User screenshot |
| Container HTTP response | Expected message and instance hostname `eec264b69abd` | User screenshot |
| `docker ps --filter name=tfg-hello` | Container running from `tfg-hello:lesson-01`, command `python -u app.py`, port mapping `127.0.0.1:8000->8000/tcp` | User screenshot |
| `docker logs tfg-hello` | Startup message and `GET /` with HTTP 200 | User screenshot |
| `docker stop tfg-hello`, then filtered `docker ps -a` | Container stopped and no matching container remained, as expected with `--rm` | User confirmation in chat |
| `docker image ls tfg-hello` | Application image remained after the container was removed | User confirmation in chat |

The observed container response was:

```json
{"message": "Hello from the TFG application!", "instance": "eec264b69abd"}
```

The local Python interpreter was version 3.14.4, whereas the Dockerfile selects
the separate Python 3.12 image family. These checks demonstrate basic execution
in both environments; they are not a general cross-version compatibility study.
The full image ID was subsequently recorded in the recreation check below. The
exact Python patch version inside the image has not been collected. Native-run
hostname and raw JSON were not captured in the evidence.

### Findings and next step

- The laptop can build and run this small application image and publish its HTTP
  port locally.
- The running application's logs can be inspected using Docker.
- Removing the container leaves the image available for another run.
- This result does not establish Kubernetes or microservices benchmark capacity.
- The recreation check below completes the first lesson's execution steps.
  Multiple simultaneous replicas and traffic distribution remain untested.

### Image identity and container recreation - 2026-11-24

After being instructed to inspect the image and create another container from
the existing tag without rebuilding it, the user supplied this image ID in chat:

```text
sha256:ed597ae786096700a3a8531ee18552791327dea6bcebc0ad4bfe536467f25edb
```

The user also shared a browser screenshot showing this response:

```json
{"message": "Hello from the TFG application!", "instance": "3aee0cb33eea"}
```

The message is unchanged and the instance hostname differs from the first
container's `eec264b69abd`. This is consistent with creating a new container
from the existing application image. No image ID was captured before the first
run, so this is not a before/after comparison of image IDs.

The image ID identifies the local application image content. It is separate
from both the container hostname and a registry repository digest.

Lesson 01 execution is complete. The final shutdown of the recreated container
has not yet been confirmed. Next: stop that container, then study simultaneous
replicas and the distinction between host ports and container ports.

## Lesson 02: planned exercise - 2026-11-24

The [second lesson](../lessons/02-replicas-and-ports/README.md) has been prepared
for guided execution. It reuses the existing image and introduces two detached
containers with separate published host ports, inspection of their image IDs,
a manual stop of one replica, independent endpoint checks, manual replacement,
and cleanup.

At preparation time, all execution results were pending. The user subsequently
performed the checks recorded below. This guide does not configure a shared
entry point, automatic traffic redistribution, or automatic replica replacement.
The assistant has not run the lesson's containers on the user's behalf.

## Lesson 02: user verification - 2026-11-24

The user shared screenshots of the commands and responses while following the
exercise. The following are observed results, not expected output copied from
the guide.

### Initial replicas and image identity

The starting `docker ps` output showed no running containers. The user then
created two containers with `docker run -d --rm`, using `tfg-hello:lesson-01`:

| Container | Initial hostname | Published host endpoint | Internal application port |
| --- | --- | --- | --- |
| `tfg-replica-a` | `3e2c39b77530` | `127.0.0.1:8001` | 8000/TCP |
| `tfg-replica-b` | `e66b9c1c39d0` | `127.0.0.1:8002` | 8000/TCP |

Both browser endpoints returned the application message with their respective
hostnames. The container listing showed both instances running simultaneously.

The user checked their image identities with:

```powershell
docker inspect --format '{{.Name}} -> {{.Image}}' tfg-replica-a tfg-replica-b
```

Both containers referenced the same image ID, also matching the Lesson 01 value:

```text
sha256:ed597ae786096700a3a8531ee18552791327dea6bcebc0ad4bfe536467f25edb
```

### Manual stop and independent endpoint checks

The user ran `docker stop tfg-replica-a`, which returned the container name, then
made fresh requests using `Invoke-RestMethod` with a three-second timeout.

| Request after stopping A | Observed result |
| --- | --- |
| `http://localhost:8001/` | PowerShell reported that the operation exceeded its timeout |
| `http://localhost:8002/` | Application message returned with instance `e66b9c1c39d0` |

The timeout was a client-side request failure, not an HTTP error response from
the application. B remained reachable at its separate endpoint. Requests to A's
published port were not automatically redirected to B.

### Manual replacement

The user explicitly created another container named `tfg-replica-a` from the
existing image tag, again publishing host port 8001 to container port 8000.
The subsequent request to port 8001 returned:

```json
{"message": "Hello from the TFG application!", "instance": "994d5d2b84e0"}
```

The new hostname differed from the original A. A subsequent `docker ps` output
showed the new A and the original B running simultaneously with their expected
port mappings. The image ID of the replacement A was not separately inspected.

### Findings and remaining checks

- Two instances of this small application ran simultaneously on the laptop.
- Both instances used the same image while exposing different host ports.
- During the observed manual stop of A, B continued serving a direct request.
- An explicit creation command restored access through A's host port.
- There was no automatic failover or controller maintaining a replica count.
- This was a controlled manual stop and manual recovery, not an automated chaos
  experiment. Availability and recovery time have not been measured.
- The user later supplied a screenshot of `docker stop tfg-replica-a tfg-replica-b`
  returning both names, confirming shutdown. Their separate application logs were
  not supplied as part of the Lesson 02 evidence.
- Kubernetes capacity and behavior remain to be evaluated in the next stage.

## Lesson 03: preparation and resumption - 2026-12-04

Read-only checks on resumption found Kind v0.31.0 and kubectl v1.36.1 installed.
The Docker CLI still reported version 29.9.1, but could not connect to its Linux
engine from the assistant's session. Docker Desktop startup must be checked
before the user creates a learning cluster. This is not a new successful engine
or container execution test.

The default kubeconfig referenced an earlier context, `kind-cluster-gitops-pro`.
The lesson therefore specifies a named cluster, `tfg-learning`, and a separate
ignored local kubeconfig file for all Kubernetes operations.

The prepared guide includes a single-node Kind configuration, an application
Deployment with two replicas, a ClusterIP Service, an internal HTTP client,
manual Pod deletion to observe controller-driven replacement, and resource
snapshots. The Kind node image is pinned to a digest documented for v0.31.0.

The application manifests were rendered offline with `kubectl kustomize`, and the
Python client's syntax was parsed successfully. The Kind configuration was
reviewed against the official configuration and release documentation. These
checks do not validate the Kubernetes API schema or run an experiment.

At preparation time, no cluster had been created or manifests deployed for this
lesson. Static checks do not establish that the lesson works on the laptop.
The subsequent user execution is recorded below.

## Lesson 03: cluster creation and initial snapshot - 2026-12-04

The user supplied screenshots showing Docker client and server information
(Engine 29.9.1), `kind get clusters` reporting no Kind clusters, and successful
publication of the lesson's preparation commit to GitHub. The user then created
`tfg-learning` with the supplied Kind configuration and a separate local
kubeconfig. Kind completed successfully and reported `Ready after 14s`; this is
tool output, not an independently measured creation or recovery time.

### Node and infrastructure checks

The screenshot of `kubectl get nodes -o wide` showed one Ready control-plane
node named `tfg-learning-control-plane`, running Kubernetes v1.35.0, Debian
GNU/Linux 12, a WSL2 Linux kernel, and containerd 2.2.0.

`kubectl get pods -A` showed nine infrastructure Pods, all Running and 1/1 Ready
with zero restarts at that snapshot: two CoreDNS Pods, etcd, kindnet, the API
server, controller manager, kube-proxy, scheduler, and local-path provisioner.
No lesson application Pods were deployed yet.

### Initial node-container resource snapshot

The user ran:

```powershell
docker stats --no-stream tfg-learning-control-plane
```

| Field | Observed value |
| --- | --- |
| CPU reported by Docker | 19.36% |
| Memory usage reported by Docker | 550.6 MiB |
| Memory limit denominator displayed by Docker | 7.432 GiB |
| Memory percentage reported by Docker | 7.24% |
| PIDs reported by Docker | 317 |

This is one initial snapshot, not an idle-state average, load-test result, or
capacity limit measurement. The memory denominator is not the memory consumed
or a demonstrated reservation. These statistics describe the Kind node container,
not the complete Windows/WSL/Docker Desktop footprint. The PIDs field is not a
count of Kubernetes Pods.

At this point, image loading and application deployment were still pending.
Their subsequent results are recorded below.

## Lesson 03: application deployment and pause checkpoint - 2026-12-04

The user supplied a screenshot of local image inspection returning the recorded
Lesson 01 image ID, followed by `kind load docker-image` loading that image into
`tfg-learning-control-plane` without a reported error.

After reviewing `app.yaml`, the user applied it. The screenshot showed creation
of the Namespace, Deployment, and Service, followed by a successful Deployment
rollout. The subsequent resource listing showed:

| Resource | Observed state |
| --- | --- |
| Deployment `tfg-hello` | 2/2 Ready; two up-to-date and available replicas |
| Managed ReplicaSet | Desired 2, Current 2, Ready 2 |
| Application Pods | Two Pods, each Running and 1/1 Ready with zero restarts |
| Placement | Both application Pods on `tfg-learning-control-plane` |
| Service `tfg-hello` | ClusterIP `10.96.177.177`, port 80/TCP, selector `app=tfg-hello` |

This verifies resource creation and Kubernetes-reported readiness. It does not
yet verify an application HTTP response, Service routing, or Pod replacement.

### Historical pause checkpoint (2026-12-04)

The user paused before starting `kubectl port-forward`. The Deployment's desired
replica count remains two; no scale-down or cluster deletion was requested.
No shutdown or restart outcome has yet been observed.

After restarting the laptop, start Docker Desktop and wait for its engine.
From the lesson directory, inspect the existing environment before attempting
to recreate anything:

```powershell
cd C:\Users\frxng\Downloads\uni\tfg\lessons\03-kubernetes-basics
docker version
kind get clusters
kubectl --kubeconfig .\kubeconfig.local.yaml get nodes
kubectl --kubeconfig .\kubeconfig.local.yaml -n tfg-learning get deployments,pods,services
```

If the engine, node, or API is unavailable, inspect the existing node container
and error before taking recovery actions. Retain the local kubeconfig file.
Once the node and application are ready, continue at section 6 of the lesson
guide: browser access using port-forward. Internal Service requests, Pod UID
capture and replacement, comparison resource snapshots, and cleanup follow.

## Lesson 03: resumption and automatic Pod replacement - 2026-12-12

The detailed [observed results](../lessons/03-kubernetes-basics/results.md) record
the user's screenshots and HTTP response from the resumed session.

- Initial Docker-engine and Kubernetes-API connection errors were followed by
  successful access to the existing cluster. The node was Ready and both
  application containers had one recorded restart.
- Browser access through port-forward returned the expected application JSON.
- An internal Service request sample returned twelve responses: seven from
  `...nqv8g` and five from `...92cpl`, with zero reported failures.
- A second node-container snapshot showed 650.3 MiB usage and 15.27% CPU. Its
  99.7 MiB difference from the earlier snapshot is not an isolated application
  memory measurement.
- The user captured Pod UIDs and EndpointSlice destinations, started a watch,
  and explicitly deleted `tfg-hello-896db89b4-92cpl`.
- The controller-created replacement `tfg-hello-896db89b4-mfk4n` reached 1/1 Ready.
  A successful rollout and fresh listing confirmed its new UID and the unchanged
  UID of the other Pod.
- The post-replacement Service sample returned eight responses from `...nqv8g`
  and four from `...mfk4n`, with zero reported failures.

No requests were sampled continuously during deletion, so availability during
the transition and MTTR have not been measured.

### Final scale-down and completion

The user supplied a screenshot confirming a successful scale of the learning
Deployment to zero. Repeated `get pods -l app=tfg-hello` queries progressed from
terminating Pods to no matching resources. The observed `Error` status occurred
while an old Pod was being removed; its exit code was not inspected.

Lesson 03 is complete. The application has zero requested replicas, and the
Kind cluster is retained. The next stage is feasibility evaluation of an existing
microservices application before agreeing on the revised TFG proposal scope.

## Lesson 04: candidate selection and preparation - 2026-12-12

Online Boutique v0.10.7 was selected as the first reference-application candidate
after comparing the official repositories suggested by the supervisors. The
original Sock Shop repository is archived and marked deprecated; no comparative
runtime test was performed. See the [selection rationale](../lessons/04-microservices/selection.md).

The official release tag resolved to commit
`5b608cb1dfe317d05e4f1bb8c99b7618452fde87`. Its manifest and license were saved
unchanged with source URLs and file hashes. The local overlay uses a separate
namespace, disables the load generator, and changes frontend-external to
ClusterIP. It retains upstream application code, health probes, and resources.

Static rendering and strict client-side dry-run validation succeeded. The
profile declares eleven active Pods, requesting 1270m CPU and 1112 MiB memory
in total, with 2325m CPU and 2030 MiB memory limits. Those are configuration
values, not runtime consumption. The assistant's approved read-only inspection
reported sixteen CPUs and approximately 7.43 GiB visible to Docker/the Kind node.

No Online Boutique resources have been deployed during preparation. Image pulls,
user journeys, same-session node/host resource samples, and cleanup remain
pending in the [pilot observations record](../lessons/04-microservices/observations.md)
at preparation time. The user subsequently collected the baseline below.

### Same-session predeployment baseline

The user confirmed the node was Ready and the Lesson 03 Deployment remained at
zero replicas. Three screenshots between 18:27 and 18:30 Europe/Madrid showed
node-container memory of 637.7, 647.6, and 630.8 MiB; Docker-reported CPU of
17.78%, 17.70%, and 16.52%; and Windows available physical RAM of 3.15, 3.12,
and 3.12 GiB out of 15.35 GiB total. The individual samples and sampling limits
are recorded in the pilot observations file.

The simple sample means are 638.7 MiB node memory and 3.13 GiB available host
RAM. These are baseline observations, not proof of capacity for the proposed
stack. Online Boutique deployment and the postdeployment comparison remain
pending.

### Initial Online Boutique readiness

The user deployed the local profile and supplied watch output, reporting all
eleven intended Pods Running and Ready. A subsequent assistant read-only API
check confirmed eleven ready containers, zero recorded restarts, and a disabled
load generator (0/0). Resolved image IDs and the queried replica counts were
saved in the lesson's [evidence snapshot](../lessons/04-microservices/evidence/initial-image-identities.json).

The next step is browser access through the frontend Service, followed by user
journey checks and postdeployment resource samples. Readiness alone does not
establish that those operations succeed or that the full planned stack fits.

### Functional checks and resource comparison

The user subsequently confirmed successful catalog and product-detail browsing,
followed by completion of the cart/mock-checkout workflow and order confirmation.
These are functional user confirmations, not automated success-rate or latency
measurements.

Three screenshots between 18:59 and 19:04 Europe/Madrid showed node memory of
1.180, 1.167, and 1.168 GiB; Docker-reported CPU of 23.60%, 12.19%, and 18.93%;
and Windows available physical RAM of 1.48, 1.41, and 1.41 GiB. A fresh Pod
listing showed all eleven Pods 1/1 Ready and Running with zero recorded restarts.

The simple node-memory mean was about 1.172 GiB, approximately 561.1 MiB above
the sampled baseline. Mean available Windows RAM decreased from 3.13 GiB to
about 1.43 GiB. These are different measurement scopes; neither their difference
nor the Windows change alone isolates application memory consumption. Full
sample tables and interpretation limits are in the pilot observations file.

This supports Online Boutique as a provisional candidate for the next local
experiment. Traffic, monitoring, and chaos tooling have not been tested together,
and the observed host-memory margin makes incremental measurements important.

### Responsiveness, cleanup, and lesson completion

The user reported that the laptop had responded normally. This is user-assessed
responsiveness, not instrumented host-performance evidence. A subsequent
screenshot confirmed scaling all twelve Deployments in `online-boutique` to
zero and a namespace query returning no Pods.

Lesson 04 is complete for the initial profile with automatic load disabled. The
application is stopped and the Kind cluster retained. Online Boutique remains
the candidate for a bounded traffic/observability experiment; the combined tool
stack and performance under faults are not yet validated.
