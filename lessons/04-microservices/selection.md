# Reference application selection

## Decision - 2026-12-12

Select **Online Boutique v0.10.7** as the first candidate for local feasibility
evaluation. This selects a reference application for a pilot, not a confirmed
final experimental scope or a claim that the full proposed platform will fit.

The two applications suggested by the supervisors were compared using their
official repositories and deployment documentation:

| Criterion | Online Boutique | Original Sock Shop repository |
| --- | --- | --- |
| Upstream status observed | Published release v0.10.7; repository not marked archived | Archived on 2023-12-29; README marked deprecated |
| Kubernetes material | Released manifests, prebuilt images, and local Kind documentation | Deployment scripts and configuration available in the archived project |
| Application | Shop with catalog, cart, checkout, and distributed service dependencies | Shop selling socks, also split into services |
| First-pilot choice | Selected, subject to runtime evidence | Retained as a considered alternative; not deployed or measured |

Choosing the maintained candidate first is an engineering judgement intended to
reduce compatibility and maintenance work. No comparative performance or memory
advantage over Sock Shop has been demonstrated.

## Version and local profile

The source is fixed to commit `5b608cb1dfe317d05e4f1bb8c99b7618452fde87`
(tag `v0.10.7`). See [vendor provenance](vendor/README.md).

The upstream release contains twelve Deployments: ten application services,
Redis, and a load generator. Our initial profile runs eleven Pods:

- One replica of each application service and Redis.
- Zero replicas of the load generator, so it does not generate traffic at startup.
- A dedicated `online-boutique` namespace on the existing learning cluster.
- The upstream external frontend Service changed to ClusterIP for local access.

The application code, resource requests/limits, and health probes are unchanged.
The local changes are visible in `kustomization.yaml`; the vendor YAML remains
unchanged. No service mesh, cloud database, cloud cluster, or AI add-on is added.

Read-only preparation checks reported sixteen CPUs and approximately 7.43 GiB
visible to Docker and the Kind node. The [declared resource budget](resource-budget.md)
is below that memory figure, but runtime use, host pressure, image downloads,
and headroom for monitoring and chaos tools still require measurement.

## Architecture to understand first

The frontend serves browser requests and calls catalog, cart, currency,
recommendation, shipping, checkout, and advertising services. The cart service
uses Redis. Checkout coordinates calls to catalog, cart, currency, shipping,
payment, and email services. These addresses are visible in the containers'
environment variables in the upstream manifest.

| Component | Purpose |
| --- | --- |
| `frontend` | User-facing web application |
| `productcatalogservice` | Product listing and lookup |
| `cartservice` | Cart operations backed by Redis |
| `redis-cart` | Cart data store |
| `checkoutservice` | Purchase workflow coordination |
| `paymentservice` | Mock payment processing |
| `shippingservice` | Shipping cost and mock shipping |
| `emailservice` | Mock order confirmation |
| `currencyservice` | Currency conversion |
| `recommendationservice` | Product recommendations |
| `adservice` | Contextual advertising |
| `loadgenerator` | Synthetic shopping traffic; disabled in this pilot |

Multiple services create opportunities for dependency failures; cascading failure
is something to test, not something established by the architecture alone.
Redis uses an `emptyDir` volume upstream, so this is not a persistent-storage or
database high-availability study.

## Evidence required before accepting the candidate

1. All eleven intended application Pods become ready without repeated crashes,
   image pull failures, OOM kills, or scheduling failures left unresolved.
2. A user can browse a product, add it to the cart, and complete a mock checkout.
3. Resource snapshots cover the node and Windows host before and after deployment,
   with sample times and the traffic state recorded.
4. The laptop remains usable and there is room to investigate a small additional
   monitoring setup. This lesson alone does not establish that headroom.
5. Cleanup and the recipe for returning to this profile are documented.

If the candidate does not fit comfortably, record the limiting component and
the observed failure before changing the profile or considering another workload.
Further load, failure injection, and before/after resilience comparisons belong
to subsequent pilot steps. The upstream demo does not define our experiment's
SLOs, traffic profile, recovery criterion, or statistical methodology for us.

## Pilot update

The initial deployment, manual shopping journey, resource samples,
and cleanup have now been completed. The user reported normal responsiveness.
Online Boutique is retained for the next bounded experiment; feasibility of the
combined traffic, monitoring, and chaos stack is still open. See the
[observations and limitations](observations.md).

## Sources

- [Online Boutique architecture](https://github.com/GoogleCloudPlatform/microservices-demo/tree/5b608cb1dfe317d05e4f1bb8c99b7618452fde87)
- [Release v0.10.7](https://github.com/GoogleCloudPlatform/microservices-demo/releases/tag/v0.10.7)
- [Local development guide](https://github.com/GoogleCloudPlatform/microservices-demo/blob/5b608cb1dfe317d05e4f1bb8c99b7618452fde87/docs/development-guide.md)
- [Original Sock Shop repository](https://github.com/microservices-demo/microservices-demo)
