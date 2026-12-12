# Lesson 03: Kubernetes basics

## Goal and status

Reuse the Lesson 01 image in a local Kubernetes cluster, run two application
Pods, observe automatic Pod replacement, and access a Service from inside the
cluster. Read each section before running it. All deployment results are pending.

This is a guided learning exercise on one laptop. It does not demonstrate
resilience to loss of the host or cluster node. Workload sizing, probes, HPA,
monitoring, and automated fault injection are later topics.

## 1. Connect the concepts to Lesson 02

| Concept | Meaning in this exercise |
| --- | --- |
| Cluster | The Kubernetes environment managing our application. |
| Node | A machine environment belonging to the cluster; Kind runs it as a Docker container. |
| Pod | The unit Kubernetes schedules; here each Pod contains one application container. |
| Deployment | Declares the application template and desired replica count. Its ReplicaSet maintains the Pods. |
| Service | A stable internal address selecting our application Pods by label. |
| Namespace | A named scope grouping the lesson's application resources. |
| `kubectl` | The command-line client communicating with the Kubernetes API. |
| Kubeconfig | A local file containing cluster connection and authentication information. |

In Lesson 02, we explicitly created another container after stopping A. Here,
we declare `replicas: 2` and observe the controller creating a replacement when
one managed Pod is deleted. This maintains a fixed count; it is not autoscaling.

## 2. Check the starting environment

Open Docker Desktop and wait for its Linux engine. In PowerShell, run:

```powershell
docker version
docker ps
kind version
kubectl version --client
kind get clusters
```

Docker should return client and server information. Record the tool versions
and existing clusters. If `tfg-learning` already exists, pause and inspect it
before continuing. Existing clusters from other projects must remain untouched.
If the engine is unavailable or existing clusters consume significant resources,
resolve that before adding this cluster.

From the repository root, enter this lesson's folder:

```powershell
cd lessons/03-kubernetes-basics
```

Run the remaining commands from this directory. Read `kind-config.yaml`: it
defines one node with a node image pinned to the digest published for Kind
v0.31.0. The installed tools were Kind v0.31.0 and kubectl v1.36.1 during the
assistant's preparation check; record what your terminal reports now.

## 3. Create the learning cluster

```powershell
kind create cluster --name tfg-learning --config .\kind-config.yaml --kubeconfig .\kubeconfig.local.yaml --wait 120s
```

The first creation needs network access to download the node image if absent.
Wait for successful completion; if it fails, save the error before changing
versions or retrying. This command creates the `tfg-learning` cluster and writes
its connection settings to a separate local kubeconfig file.

The generated kubeconfig contains credentials and is excluded from Git. Every
`kubectl` command below explicitly selects this file, rather than relying on a
previously selected project context. Cluster creation uses the same dedicated
file so it does not replace the default kubeconfig's current context.

```powershell
kubectl --kubeconfig .\kubeconfig.local.yaml config current-context
kubectl --kubeconfig .\kubeconfig.local.yaml get nodes -o wide
kubectl --kubeconfig .\kubeconfig.local.yaml version --output=yaml
docker stats --no-stream tfg-learning-control-plane
```

Expect context `kind-tfg-learning` and one Ready node. Record actual versions
and the initial Docker resource snapshot. Docker's node-container memory is not
the total Windows/WSL/Docker Desktop memory footprint or a workload capacity test.

## 4. Make the application image available to the node

```powershell
docker image inspect tfg-hello:lesson-01 --format '{{.Id}}'
kind load docker-image tfg-hello:lesson-01 --name tfg-learning
```

The Kind node has its own image store. A local Docker image is not automatically
available to Kubernetes. This command imports it into the named cluster; it does
not rebuild the application or upload it to a registry.

If the image is missing, rebuild it using the Lesson 01 Dockerfile and record
the new image ID before loading it. The recorded previous ID is in the study log.

## 5. Read and apply the application manifest

Open `app.yaml` first. The three YAML documents describe a Namespace, a Deployment,
and a Service. The Deployment requests two Pods, each running our original
application image. `imagePullPolicy: Never` requires the image loaded in step 4.
The `app: tfg-hello` labels connect the Deployment's Pods to the Service selector.

The Service listens on port 80 inside the cluster and targets the container port
named `http`, which is 8000. `containerPort` documents the application port; it
does not publish a Windows port or change the Python program's listening socket.

```powershell
kubectl --kubeconfig .\kubeconfig.local.yaml apply -f .\app.yaml
kubectl --kubeconfig .\kubeconfig.local.yaml -n tfg-learning rollout status deployment/tfg-hello --timeout=120s
kubectl --kubeconfig .\kubeconfig.local.yaml -n tfg-learning get deployments,replicasets,pods,services -o wide
```

Expect a Deployment with two ready replicas and two application Pods. Record
their names and UIDs before continuing. This basic manifest has no readiness or
liveness probes yet, so Ready status alone does not validate application health.

If a Pod is not ready, inspect its state instead of proceeding:

```powershell
kubectl --kubeconfig .\kubeconfig.local.yaml -n tfg-learning describe pods -l app=tfg-hello
```

## 6. View the application from the browser

```powershell
kubectl --kubeconfig .\kubeconfig.local.yaml -n tfg-learning port-forward --address 127.0.0.1 service/tfg-hello 8000:80
```

Keep this terminal open and visit <http://localhost:8000/>. Record the JSON.
Stop forwarding with Ctrl+C before the Pod deletion exercise.

Port-forward selects one backing Pod. It is a debugging tunnel, not a way to
measure Service traffic distribution or failover; its session ends if that Pod
terminates. Use the internal client in the next section to reach the ClusterIP.

## 7. Make requests through the Service inside the cluster

Read `service-client.py`. It makes twelve separate requests and counts the
responding hostnames. Run it inside one of the application Pods as a separate
Python process, using `kubectl exec` and standard input:

```powershell
Get-Content -Raw .\service-client.py | kubectl --kubeconfig .\kubeconfig.local.yaml -n tfg-learning exec -i deployment/tfg-hello -- python -
```

Inside this namespace, `http://tfg-hello/` resolves to the Service. Each request
uses a fresh connection. Multiple backend hostnames may appear; equal counts or
strict alternation are not guaranteed. Record the actual counts and any failures.
This is a small functional check, not a load test or availability measurement.

Inspect the Service's backing endpoints and the node's resource snapshot:

```powershell
kubectl --kubeconfig .\kubeconfig.local.yaml -n tfg-learning get endpointslices -l kubernetes.io/service-name=tfg-hello -o wide
docker stats --no-stream tfg-learning-control-plane
```

## 8. Observe automatic Pod replacement

List current Pods, including their UIDs:

```powershell
kubectl --kubeconfig .\kubeconfig.local.yaml -n tfg-learning get pods -l app=tfg-hello -o custom-columns=NAME:.metadata.name,UID:.metadata.uid,PHASE:.status.phase
```

Start a watch in the current terminal before deletion so fast replacement events
can be observed:

```powershell
kubectl --kubeconfig .\kubeconfig.local.yaml -n tfg-learning get pods -l app=tfg-hello --watch
```

Open a second PowerShell terminal and change to this lesson's directory. Copy
exactly one application Pod name from the initial listing into the variable
below. Do not use a node name, another namespace's Pod, or an invented example:

```powershell
$lessonPodToDelete = "paste-one-application-pod-name-here"
kubectl --kubeconfig .\kubeconfig.local.yaml -n tfg-learning delete pod $lessonPodToDelete
```

In the first terminal, observe the replacement being created and becoming ready,
then stop watching with Ctrl+C. A deleted Pod is replaced by a new Pod, not
revived under the same UID. Controller reconciliation is asynchronous; two ready
replicas need not be present at every instant during replacement. Watch output
contains successive events; use a fresh listing to check the final state.

Wait for the Deployment and repeat the UID listing and internal Service check:

```powershell
kubectl --kubeconfig .\kubeconfig.local.yaml -n tfg-learning rollout status deployment/tfg-hello --timeout=120s
kubectl --kubeconfig .\kubeconfig.local.yaml -n tfg-learning get pods -l app=tfg-hello -o custom-columns=NAME:.metadata.name,UID:.metadata.uid,PHASE:.status.phase
Get-Content -Raw .\service-client.py | kubectl --kubeconfig .\kubeconfig.local.yaml -n tfg-learning exec -i deployment/tfg-hello -- python -
```

Record the replacement UID and responses. These before/after requests do not
establish uninterrupted availability during deletion or quantify recovery time.
The single node and laptop remain shared failure points for both replicas.

## 9. Finish and record the result

Stop any port-forward or watch sessions with Ctrl+C. After recording the results,
stop the application replicas while keeping the learning cluster available:

```powershell
kubectl --kubeconfig .\kubeconfig.local.yaml -n tfg-learning scale deployment/tfg-hello --replicas=0
kubectl --kubeconfig .\kubeconfig.local.yaml -n tfg-learning get pods -l app=tfg-hello
```

Pods may briefly appear as Terminating. The cluster node and control plane still
consume resources after scaling the application to zero. Reapplying `app.yaml`
restores the declared count of two when returning to the lesson. Decide with the
guide whether to retain or remove this named cluster before a larger benchmark.

Record tool and server versions, the application image ID, initial and replacement
Pod names/UIDs, HTTP responses, resource snapshots, errors, and final replica state.
Separate the expected behavior above from what was actually observed.

The [observed results](results.md) document the user's execution separately from
these reproduction instructions.

## References

- [Kind quick start and local image loading](https://kind.sigs.k8s.io/docs/user/quick-start/)
- [Kind v0.31.0 node images](https://github.com/kubernetes-sigs/kind/releases/tag/v0.31.0)
- [Kubernetes Deployments](https://kubernetes.io/docs/concepts/workloads/controllers/deployment/)
- [Kubernetes Services](https://kubernetes.io/docs/concepts/services-networking/service/)
- [kubectl port-forward semantics](https://kubernetes.io/docs/reference/kubectl/generated/kubectl_port-forward/)
