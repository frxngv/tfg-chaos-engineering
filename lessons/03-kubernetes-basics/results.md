# Lesson 03: observed results

## Scope and evidence

The user executed the lesson on 2026-12-04 and 2026-12-12 and shared terminal
screenshots and an HTTP response in chat. The assistant documented those
observations; it did not perform the cluster operations on the user's behalf.
See the [guide](README.md) for reproduction instructions.

The experiment uses one Kind node on one laptop. It checks Kubernetes basics
with the learning application, not the eventual microservices benchmark.

## Environment and deployment

- Cluster: `tfg-learning`; one Ready control-plane node.
- Kubernetes server: v1.35.0; runtime: containerd 2.2.0.
- Namespace: `tfg-learning`.
- Deployment: `tfg-hello`, with two replicas of the same application image.
- Service: `tfg-hello`, ClusterIP `10.96.177.177`, port 80 targeting port 8000.
- Image tag: `tfg-hello:lesson-01`.

The local image inspection returned:

```text
sha256:ed597ae786096700a3a8531ee18552791327dea6bcebc0ad4bfe536467f25edb
```

On 2026-12-04, manifest application and Deployment rollout completed successfully.
Both application Pods were 1/1 Ready and Running, with zero restarts at that
snapshot.

## Resumption and HTTP checks

On 2026-12-12, the initial Docker check could not reach the engine, and Kubernetes
API connections were refused. Subsequent user output showed the existing cluster
Ready, the Deployment 2/2 Ready, and both original Pod names still present. Each
container had one recorded restart. The Service retained its ClusterIP. No
cluster recreation was shown, and the precise cause of each container restart
was not investigated.

Browser access through `kubectl port-forward` returned:

```json
{"message": "Hello from the TFG application!", "instance": "tfg-hello-896db89b4-92cpl"}
```

This verifies the selected Pod's HTTP response through the debugging tunnel.
It does not test Service load distribution. That was checked separately by
running the Python client inside an application Pod and requesting
`http://tfg-hello/` using fresh connections.

## Pod identity and automatic replacement

Before deletion, the user captured these identities:

| Pod | UID | Observation |
| --- | --- | --- |
| `tfg-hello-896db89b4-92cpl` | `aa3b33e3-730e-4a43-9cc3-51a0ab7618b2` | Original Pod selected for deletion |
| `tfg-hello-896db89b4-nqv8g` | `24d640e5-c31e-493c-8d19-30a6df0f08dc` | Other original Pod |

The EndpointSlice listed two IPv4 destinations, `10.244.0.6` and `10.244.0.2`,
on port 8000. This was the endpoint snapshot before the deletion exercise.

The user started a Pod watch before issuing:

```powershell
kubectl --kubeconfig .\kubeconfig.local.yaml -n tfg-learning delete pod tfg-hello-896db89b4-92cpl
```

The command confirmed deletion. The watch showed the original Pod terminating
and a new Pod, `tfg-hello-896db89b4-mfk4n`, progressing through Pending and
ContainerCreating to Running with 1/1 Ready. Some subsequent watch rows displayed
`Error` for the old Pod; that was not the replacement Pod, and no termination
exit-code investigation was performed.

The subsequent rollout check succeeded. A fresh Pod listing showed:

| Pod | UID | Phase |
| --- | --- | --- |
| `tfg-hello-896db89b4-mfk4n` | `582b9411-db28-4ce5-b2f4-0bc3b7c943c4` | Running |
| `tfg-hello-896db89b4-nqv8g` | `24d640e5-c31e-493c-8d19-30a6df0f08dc` | Running |

The replacement has a new name and UID, while the other Pod retains its UID.
There was no explicit replacement creation command from the user. This is
consistent with the Deployment's ReplicaSet reconciling its desired replica
count after a managed Pod was deleted.

## Service request samples

Each client execution sent twelve requests. The observed response counts were:

| Pod | Before deletion | After replacement |
| --- | ---: | ---: |
| Original `...92cpl` | 5 | 0 |
| Unchanged `...nqv8g` | 7 | 8 |
| Replacement `...mfk4n` | Not created yet | 4 |
| Failed requests | 0 | 0 |

Both samples obtained twelve successful application responses through the same
Service name. The later sample included the replacement Pod. These counts do
not establish equal distribution, fairness, or a particular routing algorithm.

The samples were taken before deletion and after recovery, not continuously
during deletion. They do not prove uninterrupted availability or measure MTTR.
The new Pod's displayed age is not a measured end-to-end recovery time.

## Node-container resource snapshots

The user captured `docker stats --no-stream tfg-learning-control-plane`:

| Snapshot | Date | Memory usage | CPU reported by Docker | PIDs |
| --- | --- | ---: | ---: | ---: |
| Infrastructure only | 2026-12-04 | 550.6 MiB | 19.36% | 317 |
| Application deployed, before Pod deletion | 2026-12-12 | 650.3 MiB | 15.27% | 344 |

Both snapshots displayed a 7.432 GiB memory denominator. This is not memory
consumed or evidence of a reservation. The numerical usage difference is
99.7 MiB, but the snapshots occurred on different dates, across a shutdown and
restart, and were not a controlled comparison. The increment cannot be assigned
entirely to the application Pods.

These statistics cover the node container rather than the whole Windows, WSL,
and Docker Desktop footprint. They are point observations, not steady-state
averages or maximum-capacity measurements.

## Final scale-down

The user ran:

```powershell
kubectl --kubeconfig .\kubeconfig.local.yaml -n tfg-learning scale deployment/tfg-hello --replicas=0
```

Kubernetes confirmed the Deployment was scaled. Successive filtered Pod listings
showed the application Pods terminating, then an `Error` status for the remaining
old Pod, and finally `No resources found in tfg-learning namespace.` The final
query selected `app=tfg-hello`, confirming that no matching application Pods
remained. No termination exit code was inspected.

This changes the desired replica count instead of deleting Pods while requesting
replacement. The Deployment, Service, namespace, and Kind node were not targeted
for deletion. The application is stopped; the retained cluster infrastructure
can still consume resources. Reapplying `app.yaml` declares two replicas again.

## Outcome and remaining work

- A two-replica Deployment and a ClusterIP Service were created successfully.
- Both application Pods answered requests through the Service.
- One manual Pod deletion was followed by automatic replacement with a new UID.
- The Service answered requests from both surviving and replacement Pods after
  recovery.
- Both replicas share the single node and host; node or laptop failure resilience
  has not been demonstrated.
- Probes, resource requests/limits, HPA, monitoring, and automated fault injection
  have not been evaluated.
- Scale-down to zero completed, and no matching application Pods remained.

Lesson 03 is complete. The next step is to evaluate an existing microservices
application's local resource requirements for the feasibility study and revised
project proposal.
