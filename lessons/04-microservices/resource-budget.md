# Declared resource budget

Generated from the rendered local overlay for Online Boutique v0.10.7 on 2026-12-12.
This is configuration analysis, not a measured resource-consumption result.

| Deployment | Replicas | CPU request (m) | Memory request (Mi) | CPU limit (m) | Memory limit (Mi) |
| --- | ---: | ---: | ---: | ---: | ---: |
| adservice | 1 | 200 | 180 | 300 | 300 |
| cartservice | 1 | 200 | 64 | 300 | 128 |
| checkoutservice | 1 | 100 | 64 | 200 | 128 |
| currencyservice | 1 | 100 | 64 | 200 | 128 |
| emailservice | 1 | 100 | 64 | 200 | 128 |
| frontend | 1 | 100 | 64 | 200 | 128 |
| loadgenerator | 0 | 300 | 256 | 500 | 512 |
| paymentservice | 1 | 100 | 64 | 200 | 128 |
| productcatalogservice | 1 | 100 | 64 | 200 | 128 |
| recommendationservice | 1 | 100 | 220 | 200 | 450 |
| redis-cart | 1 | 70 | 200 | 125 | 256 |
| shippingservice | 1 | 100 | 64 | 200 | 128 |
| **Active total** | **11** | **1270** | **1112** | **2325** | **2030** |

Totals multiply each regular-container value by its replica count. The disabled
load generator contributes zero; no active workload has init containers in this
overlay. CPU is expressed in millicores (1000m = one CPU), and memory in MiB.

Requests inform scheduling; limits bound individual containers. Neither total
is measured usage, a reservation of the entire laptop, or proof of sufficient
headroom. Control-plane, system Pods, Windows, WSL, Docker Desktop, image cache,
and future monitoring/chaos components must also be considered.

All eleven active containers already define readiness/liveness probes and
resource requests/limits upstream. Future resilience improvements must start
from this real baseline and be justified rather than assuming these are absent.

Validation performed: Kustomize rendering and strict client-side kubectl dry run.
No application resources were created during preparation. Image pulls, admission,
scheduling, HTTP behavior, and runtime measurements remain unverified.
