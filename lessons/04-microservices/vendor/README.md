# Upstream source

The YAML and license in this directory were downloaded unchanged from Google's
Online Boutique repository for the local feasibility exercise on 2026-12-12.

- Project: https://github.com/GoogleCloudPlatform/microservices-demo
- Release: v0.10.7
- Commit: `5b608cb1dfe317d05e4f1bb8c99b7618452fde87`
- Manifest source: https://raw.githubusercontent.com/GoogleCloudPlatform/microservices-demo/5b608cb1dfe317d05e4f1bb8c99b7618452fde87/release/kubernetes-manifests.yaml
- License source: https://raw.githubusercontent.com/GoogleCloudPlatform/microservices-demo/5b608cb1dfe317d05e4f1bb8c99b7618452fde87/LICENSE

SHA-256 of downloaded bytes:

| File | SHA-256 |
| --- | --- |
| `online-boutique-v0.10.7.yaml` | `ae3c20181c051048e6a5cae51fa530681affa4043ba60ae95d4f39e1262f2744` |
| `LICENSE.txt` | `cfc7749b96f63bd31c3c42b5c471bf756814053e847c10f3eb003417bc523d30` |

Local changes are expressed only in the parent `kustomization.yaml`: a dedicated
namespace, zero load-generator replicas, and a ClusterIP frontend-external Service.
Copyright and license notices are preserved in the vendor files.

The manifest is pinned by source commit. Most application images use the release
tag, while Redis uses `redis:alpine`; these tags are not immutable image digests.
Record the resolved image IDs from the actual Pods after deployment. A future
controlled experiment must account for those image versions when reproducing it.
