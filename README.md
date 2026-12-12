# Local Chaos Engineering Feasibility Study

This repository documents the preparation and feasibility study for a final-year
project on resilience testing of microservices in a local Kubernetes environment.

The immediate goal is to learn the tools, run small reproducible experiments,
and use the evidence to agree on a manageable project scope with the supervisors.
Online Boutique v0.10.7 passed the initial local deployment and manual-shopping
pilot. Feasibility under additional traffic and tooling, and the final experimental
scope, remain open.

## Current stage

Lessons 01 and 02 have been completed, including confirmed shutdown of both
Docker replicas. The user has verified independent instances, shared image
identity, separate published ports, and manual replacement. Observations are
recorded in the study log.

Lesson 03 is complete: the user has created a single-node Kind
cluster, deployed two application Pods behind a ClusterIP Service, observed
automatic replacement after deleting one Pod, and checked HTTP responses before
and after replacement. Scale-down to zero and the absence of matching application
Pods were subsequently confirmed. The cluster is retained. These functional
checks do not establish uninterrupted availability or measure recovery time.

Lesson 04 is complete: Online Boutique ran with eleven ready Pods and a disabled
load generator; the user completed a mock shopping journey and reported normal
laptop responsiveness. The node used about 1.17 GiB in the later samples, while
about 1.43 GiB of host RAM remained available. Scale-down to zero and the absence
of namespace Pods were confirmed. Combined traffic, monitoring, and automated
fault injection remain unverified.

The small application in the first lesson is a learning exercise; the final
resilience study will use an existing microservices application. See the study
log for observations and their limitations.

## Contents

- [Lesson 01: Python application and Docker](lessons/01-containers/README.md)
- [Lesson 02: Two replicas and port publishing](lessons/02-replicas-and-ports/README.md)
- [Lesson 03: Kubernetes basics](lessons/03-kubernetes-basics/README.md)
- [Lesson 03: Observed results](lessons/03-kubernetes-basics/results.md)
- [Lesson 04: Microservices application pilot](lessons/04-microservices/README.md)
- [Application selection](lessons/04-microservices/selection.md)
- [Feasibility study log](docs/study-log.md)

## Working method

1. Explain the concept and the purpose of the experiment.
2. Read the code or configuration before running it.
3. Execute one step at a time and inspect its output.
4. Record what was actually tested, including failures and limitations.
5. Decide the next step using the results.

Documentation is written in English. Expected behavior is kept separate from
observed results. A successful deployment alone is not evidence of resilience.
