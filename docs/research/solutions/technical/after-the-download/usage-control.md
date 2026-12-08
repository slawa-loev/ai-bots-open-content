---
summary: "Mechanisms that try to enforce rules on data while it is in use on someone else's machines."
control: needs-bots
effort: run-service
step: used-by-hosts
effect: untested
acts_on: [polite]
openness: {rights: restricts}
outcomes: []
side_effects: medium
---
# Usage control

Family: [After the download](README.md) · Last checked: 2026-10-22
Also in: [Compute to data](compute-to-data.md) (the stronger option, where the data holder runs the environment)

## What it is
Usage control tries to enforce rules while data is in use on someone else's machines. It covers a set of ideas and products: usage-control models, dataspace connectors with policy enforcement points, digital rights management (DRM) with sticky policies, and confidential computing. All of them depend on a trusted component where the data is used. They work with a cooperating consumer. They do not stop an unwilling one.

- **UCON.** The usage control model of Park & Sandhu (2004)[^ucon-abc] models obligations and re-checks during use. It needs a reference monitor wherever the data is used. A survey[^ucon-survey] covers specification, enforcement and robustness.
- **IDS and Eclipse Dataspace connectors.** The International Data Spaces (IDS) add policy enforcement points[^idsa-usage-control] and a clearing house[^idsa-clearing-house] for logs. They enforce only among cooperating, instrumented connectors. Reviews say there is still no agreed set of enforceable policy patterns in EDC (arXiv:2309.11289[^edc-patterns]; a survey of connector implementations[^connector-survey] is also available).
- **DRM and sticky policies.** These fail for training by design. Training must read the plain content and keep what it learns in the weights. There is no "render but don't keep" step. This is a judgement, not a measurement.
- **Confidential computing.** Intel TDX, AMD SEV-SNP, and NVIDIA Hopper and Blackwell GPU "CC mode" with remote attestation (empirical comparison of SEV-SNP and TDX[^sev-snp]; Intel Trust Authority GPU attestation[^intel-attestation]; NVIDIA[^nvidia-cc]). Before releasing data, the provider can check that it goes into a measured environment running agreed code. It does not prove what that code does with the data. The trained model still leaves through the intended exit. It only works with partners who agree to run the stack.

## Problems it addresses
- [Getting rules followed](../../../problems.md#getting-rules-followed): enforcement after release, among cooperating parties.

## Adoption
| Step | State | Evidence |
|------|-------|----------|
| Specified | Yes. UCON model; IDS usage control and clearing house specifications; attestation in TDX, SEV-SNP and GPU CC mode. | Links above |
| Built | Yes. Dataspace connectors, GPU attestation tooling (for example go-nvtrust[^go-nvtrust]). | Connector survey[^connector-survey] |
| Used by hosts | Yes. Among dataspace partners. Use by repositories of open content, or against AI crawlers: Not found (searched 2026-10-22). A 2026 paper says current usage policies mostly work at connector level and proposes, as research, an LLM front end for policy enforcement. | DAVE, arXiv:2602.17413[^dave] (from search results, not opened) |
| Followed by bots | Not applicable. These are enforced by the stack, and only where the consumer runs it. | |

## Effect

**Untested.** We found no written source showing that it gets rules followed, and it does not apply to an unwilling trainer. Review finds no agreed enforceable policy patterns in EDC.[^edc-patterns]

Acts on: polite bots. The stack enforces the rules, and only where the consumer runs it, so it applies to cooperating parties that agree to run it.

Openness: restricts rights. The stack enforces usage rules where the consumer runs it, so the rules limit what the consumer may do with the data. The server still answers as before.

## Incentives
- **Hosts:** a way to release restricted data to a partner and still check what environment it goes into. Cost and uptake: Not found.
- **Bot operators:** they must agree to run the specified stack. Why they would for open content: Not found.

## Limits and side effects
- A training cluster the host does not control has no reference monitor.
- Attestation proves the environment, not the behaviour of the code in it.
- In-use control is a cooperation tool, not a defence against an unwilling trainer.

## Related
- [Compute to data](compute-to-data.md): the data holder runs the environment.
- [Access records](access-records.md): the IDS clearing house is one form of such a log.
- ODRL and dataspace policy languages: [usage signals](../usage-signals/).

## Further reading
- [NVIDIA, "Blackwell Single GPU Attestation Example"](https://docs.nvidia.com/attestation/quick-start-guide/latest/attestation-examples/blackwell_single_gpu.html)
- [Eclipse Dataspace Components on AWS (AWS blog)](https://aws.amazon.com/blogs/architecture/eclipse-dataspace-components-on-aws-data-sharing-fundamentals/)

[^ucon-abc]: [Park & Sandhu, "The UCON_ABC Usage Control Model", ACM TISSEC 2004](https://www.semanticscholar.org/paper/The-UCON-ABC-Usage-Control-Model-JAEHONG-Park-Mason/2303b36c876e9c250422ece1395047af9c7a927d). Study. Checked 2026-10-02, not rechecked.
[^ucon-survey]: ["Usage Control Specification, Enforcement, and Robustness: A Survey", arXiv:2203.04800](https://arxiv.org/pdf/2203.04800). Study. Checked 2026-10-02, not rechecked.
[^idsa-usage-control]: [IDSA, "Usage Control in the International Data Spaces 3.0"](https://internationaldataspaces.org/wp-content/uploads/dlm_uploads/IDSA-Position-Paper-Usage-Control-in-the-IDS-V3..pdf). Primary. Checked 2026-10-02, not rechecked.
[^idsa-clearing-house]: [IDSA, "IDS Clearing House" white paper](https://internationaldataspaces.org/wp-content/uploads/dlm_uploads/IDSA-White-Paper-Specification-IDS-Clearing-House-.pdf). Primary. Checked 2026-10-02, not rechecked.
[^edc-patterns]: ["Policy Patterns for Usage Control in Data Spaces", arXiv:2309.11289](https://arxiv.org/pdf/2309.11289). Study. Checked 2026-10-02, not rechecked.
[^connector-survey]: ["A Survey of Dataspace Connector Implementations", arXiv:2309.11282](https://arxiv.org/pdf/2309.11282). Study. Checked 2026-10-02, not rechecked.
[^sev-snp]: ["Confidential VMs Explained: An Empirical Analysis of AMD SEV-SNP and Intel TDX", ACM SIGMETRICS 2025](https://syssec.dpss.inesc-id.pt/papers/misono_sigmetrics25-abstract.pdf). Study. Checked 2026-10-02, not rechecked.
[^intel-attestation]: [Intel Trust Authority, "GPU Remote Attestation"](https://docs.trustauthority.intel.com/main/articles/articles/ita/concept-gpu-attestation.html). Primary. Checked 2026-10-02, not rechecked.
[^nvidia-cc]: [NVIDIA, "Secure AI Solutions" (confidential computing)](https://www.nvidia.com/en-sg/data-center/solutions/confidential-computing/). Primary. Checked 2026-10-02, not rechecked.
[^go-nvtrust]: [go-nvtrust announcement (NVIDIA Developer Forums)](https://forums.developer.nvidia.com/t/open-sourcing-go-nvtrust-a-go-library-for-nvidia-gpu-and-nvswitch-confidential-computing-attestation/347785). Secondary. Checked 2026-10-02, not rechecked.
[^dave]: [DAVE: A Policy-Enforcing LLM Spokesperson for Secure Multi-Document Data Sharing (arXiv:2602.17413, 19 February 2026)](https://arxiv.org/abs/2602.17413). Study. Checked 2026-12-02.
