# Lesson 04: Choose and deploy a microservices application

## Goal and status

Evaluate Online Boutique as a reference workload on the existing laptop and Kind
cluster. Read the [selection rationale](selection.md) before running commands.
The assistant has prepared and statically checked the files. **Deployment,
image pulls, user journeys, and runtime measurements are pending.**

Work through the sections with the guide, one stage at a time. Reuse the existing
cluster and kubeconfig; no additional cluster or cloud account is required.
Prebuilt public images are used rather than compiling the application sources.

## 1. Understand what will run

Read `selection.md` and `resource-budget.md`. The ten application services and
Redis initially run one Pod each. The load-generator Deployment is present with
zero replicas. The app already has resource requests/limits and readiness and
liveness probes; we preserve these settings for the first pilot.

`vendor/online-boutique-v0.10.7.yaml` is the unchanged upstream manifest.
`kustomization.yaml` describes the small local overlay: apply the namespace,
disable the load generator, and use ClusterIP for the external frontend alias.
Kustomize is built into kubectl. `apply -k` renders that overlay and applies its
resources; `apply -f` reads a manifest file directly, as in Lesson 03.

There are twelve Deployment objects but eleven intended active Pods in this
profile. A 0/0 load generator is deliberate, not a failed twelfth application Pod.

## 2. Check the starting state

From the repository root, enter this directory:

```powershell
cd lessons/04-microservices
docker version
kind get clusters
kubectl --kubeconfig ..\03-kubernetes-basics\kubeconfig.local.yaml get nodes
kubectl --kubeconfig ..\03-kubernetes-basics\kubeconfig.local.yaml -n tfg-learning get deployments,pods
kubectl --kubeconfig ..\03-kubernetes-basics\kubeconfig.local.yaml get namespace online-boutique --ignore-not-found
```

Expect a Ready `tfg-learning` node, the previous learning Deployment scaled to
zero, and no existing `online-boutique` namespace on the first attempt. If that
namespace already exists, inspect it with the guide before applying over it.
Other project clusters and namespaces must remain untouched.

Inspect node allocatable and already requested resources:

```powershell
kubectl --kubeconfig ..\03-kubernetes-basics\kubeconfig.local.yaml describe node tfg-learning-control-plane
```

Compare the declared active workload budget with the node's allocatable
resources and existing system workloads. Requests are scheduler inputs; they
are not a prediction of runtime use. Stop here if the available budget is unclear.

## 3. Capture a baseline before deployment

Close or keep a consistent set of other applications and record what is open.
Take at least three timestamped snapshots, approximately thirty seconds apart,
before applying Online Boutique:

```powershell
Get-Date -Format o
docker stats --no-stream tfg-learning-control-plane
Get-CimInstance Win32_OperatingSystem | Select-Object @{Name='TotalRAMGiB';Expression={[math]::Round($_.TotalVisibleMemorySize / 1048576, 2)}}, @{Name='AvailableRAMGiB';Expression={[math]::Round($_.FreePhysicalMemory / 1048576, 2)}}
```

The Windows memory fields originate in KiB; the expressions convert them to GiB.
They describe physical memory, not Docker's configured maximum. Docker statistics
describe the node container, not the complete Windows/WSL/Docker footprint.
Record both views rather than treating the node's usage as whole-laptop usage.

## 4. Review the rendered resources

```powershell
kubectl kustomize . | Set-Content -LiteralPath .\rendered.local.yaml -Encoding utf8
```

Open the generated file. It is ignored by Git because the overlay and pinned
vendor source are the maintained inputs. Review the frontend, checkout, and
cart resource blocks, their dependency addresses, and their requests/limits.
Confirm `loadgenerator` has zero replicas and all Services are ClusterIP.

The preparation inventory reports 1270m CPU and 1112 MiB memory requested by
active regular containers, with 2325m CPU and 2030 MiB memory limits in total.
System components and future monitoring/chaos tools are additional to these
values. Totals are not actual use or proof of sufficient memory headroom.

## 5. Deploy the initial profile

Only after reviewing the preceding checks, apply the overlay:

```powershell
kubectl --kubeconfig ..\03-kubernetes-basics\kubeconfig.local.yaml apply -k .
kubectl --kubeconfig ..\03-kubernetes-basics\kubeconfig.local.yaml -n online-boutique get deployments,pods,services
kubectl --kubeconfig ..\03-kubernetes-basics\kubeconfig.local.yaml -n online-boutique get pods --watch
```

The node downloads prebuilt images from public registries as needed. This is
distinct from loading the locally built image in Lesson 03. Downloads and
startup may temporarily increase CPU, disk, and memory use. Stop the watch with
Ctrl+C once the eleven intended Pods are ready, then inspect a fresh listing.

If a Pod remains Pending, cannot pull an image, or repeatedly restarts, preserve
the error before making changes:

```powershell
kubectl --kubeconfig ..\03-kubernetes-basics\kubeconfig.local.yaml -n online-boutique get events --sort-by=.metadata.creationTimestamp
kubectl --kubeconfig ..\03-kubernetes-basics\kubeconfig.local.yaml -n online-boutique describe pods
```

Image-pull, scheduling, and application errors need different responses; a failed
startup is also evidence for the feasibility study. Do not repeatedly recreate
the cluster to hide the original error. If the laptop becomes unresponsive or
memory pressure is severe, stop the application profile with:

```powershell
kubectl --kubeconfig ..\03-kubernetes-basics\kubeconfig.local.yaml -n online-boutique scale deployment --all --replicas=0
```

## 6. Check actual versions and user operations

Once ready, record the resolved image identities:

```powershell
kubectl --kubeconfig ..\03-kubernetes-basics\kubeconfig.local.yaml -n online-boutique get pods -o 'custom-columns=NAME:.metadata.name,IMAGE:.spec.containers[0].image,RESOLVED:.status.containerStatuses[0].imageID'
```

The source is commit-pinned, but some image tags (including `redis:alpine`) are
mutable. Resolved IDs are necessary evidence for later reproduction and pinning.

Open a browser tunnel:

```powershell
kubectl --kubeconfig ..\03-kubernetes-basics\kubeconfig.local.yaml -n online-boutique port-forward --address 127.0.0.1 service/frontend 8080:80
```

Keep it running and visit <http://localhost:8080/>. Check and record each user
operation separately: browse the catalog, open a product, add it to the cart,
view the cart, and complete a mock checkout with demonstration data. Payment,
shipping, and email are demo behavior. A working home page alone does not prove
the purchase workflow works.

This tunnel selects one frontend Pod and is a functional access path, not a
failover or throughput test. No synthetic traffic is running in this profile.

## 7. Observe the application profile without automated load

After readiness and startup have settled, repeat the timestamped node and host
memory snapshots from section 3 at least three times. Record sampling times,
whether you were browsing, and Pod restart counts. Record any evictions, OOM
events, sustained host memory pressure, and noticeable loss of responsiveness.

Compare these with the same-session baseline. They are exploratory observations,
not a rigorous steady-state or maximum-capacity benchmark. Image cache, system
activity, and host applications can affect the difference. Per-Pod CPU/memory
usage and Prometheus monitoring will be added in a later step.

## 8. Finish and evaluate

Stop port-forward with Ctrl+C. Stop this namespace's application Deployments:

```powershell
kubectl --kubeconfig ..\03-kubernetes-basics\kubeconfig.local.yaml -n online-boutique scale deployment --all --replicas=0
kubectl --kubeconfig ..\03-kubernetes-basics\kubeconfig.local.yaml -n online-boutique get pods
```

Wait for the application Pods to disappear. The namespace, Service accounts,
Services, image cache, and Kind node remain. Before applying the overlay again,
remember it restores one replica for each application/Redis Deployment and zero
for the load generator.

Fill the [observations record](observations.md) using the actual outputs. Decide
whether the app is a workable candidate, whether any component needs investigation,
and what remains uncertain about adding traffic, monitoring, and controlled faults.
Retain failures and changes in the record rather than replacing them with the
guide's expected output.
