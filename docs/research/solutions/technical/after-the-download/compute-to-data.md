---
summary: "A way to run a user's code where the data is, so that only checked results leave."
control: host
effort: run-service
step: used-by-hosts
effect: untested
acts_on: []
openness: {availability: restricts}
outcomes: []
side_effects: high
---
# Compute to data

Family: [After the download](README.md) · Last checked: 2026-10-22
Also in: [Training detection](training-detection.md) (finding what leaked into a model), [Usage control](usage-control.md) (control where the data is used)

## What it is
Instead of sending data to the user, the user's code runs where the data is, and only checked results leave. The usual form is a trusted research environment (TRE). If training happens inside a TRE that the data holder controls, the data never leaves. That moves "no AI training outside the TRE" from a promise to a check. It also creates new problems: a trained model can memorise and leak its training data.

Examples:

- **SURF SANE** is SURF's trusted research environment for sensitive data[^sane]. It "utilises ISO 27001-certified SURF services" and has had penetration testing. It has a "Blind" mode (a script or Docker container runs on the data; the researcher never sees the data) and a "Tinker" mode (a virtual desktop from which data cannot be transferred out). The SANE page does not mention GPUs, AI or model training, and gives no number of users or projects. Whether anyone trains models in SANE is unverified.
- **OpenSAFELY** runs analyst code on NHS data without exposing records, and applies the Five Safes[^opensafely].
- **The Five Safes** (Desai, Ritchie & Welpton, 2016[^five-safes]): safe people, projects, settings, data and outputs. "Safe outputs" is a check on everything that leaves.
- **SACRO-ML** checks trained ML models before export (arXiv:2212.01233[^tre-model-release]). A companion toolkit[^sacro-toolkit] does semi-automated checking of research outputs.
- **Ocean Protocol** offers compute-to-data in a crypto setting, where algorithms run next to data and the data owner is paid. According to a search summary of an Ocean blog post[^ocean-nodes] (not opened: the server refused), its Ocean Nodes bundle compute-to-data and plan to offer CPU and GPU resources. Earlier notes said it has had GPU nodes since 2026 and left the ASI Alliance in October 2025; neither claim could be confirmed and both are dropped.
- **Federated learning** (Flower, PySyft, NVIDIA FLARE, all open source) trains across several sites so raw data stays put.

## Problems it addresses
- [Getting rules followed](../../../problems.md#getting-rules-followed): rules that bind inside the TRE are checked, not promised.
- [Personal data](../../../problems.md#personal-data): sensitive data can be analysed without release.

## Adoption
| Step | State | Evidence |
|------|-------|----------|
| Specified | Yes for the Five Safes; SACRO-ML is a research package. | Five Safes[^five-safes]; SACRO-ML[^tre-model-release] |
| Built | Yes. SANE, OpenSAFELY, Ocean, Flower, PySyft and NVIDIA FLARE exist. SANE is closed; OpenSAFELY is mostly open. | SANE[^sane] (checked 2026-10-22); OpenSAFELY[^opensafely] |
| Used by hosts | Yes. For sensitive data (health, statistics). Use for AI training: Not found. | |
| Followed by bots | Not applicable. Access is by construction, not by bots following a rule. | |

## Effect

**Untested.** No source shows that it keeps AI training within the rules. The SACRO-ML paper names open problems for trained models: models can reproduce training text verbatim, and exporting a model is a leak path.[^tre-model-release]

Acts on: no group by behaviour. Whoever wants the data analyses it inside the environment the host runs, and outputs are checked before release.

Openness: restricts availability. The data stays inside the environment the repository runs and only checked outputs are released, so it cannot be had as a download. Rights and service stay as they are.

## Incentives
- **Hosts:** compute-to-data suits restricted language resources and sensitive data, such as personal data or under-licensed corpora. It is overkill for CC BY publications, where training is lawful anyway and the problem is load, not rights.
- **Bot operators:** they must give up control of their own infrastructure and accept output checks. Why they would: Not found.

## Limits and side effects
- **Memorisation.** Models can reproduce training text verbatim (Carlini et al., USENIX Security 2021[^carlini-extraction]). Output checks built for statistical tables do not scale to checking an LLM for memorised text.
- **The weights are the exit.** Exporting a model is the point of training, so it is also the leak path. Research on this (for example DLBOX, NDSS 2025[^dlbox]) is early.
- **Federated learning does not mean data never leaves in the strong sense.** Gradients can leak inputs in some settings (SoK on gradient leakage, USENIX Security 2025[^sok-gradient-leakage]). How much depends on the model and setup (arXiv:2508.19819[^gradient-inversion]).
- Insider risk inside a TRE is mitigated by Five Safes controls and in-TRE audit, not removed.

## Related
- [Usage control](usage-control.md): enforcement on the consumer's own machines, where compute-to-data is not used.
- [Training detection](training-detection.md): what remains when data has left.
- [Access records](access-records.md): logs of what was run.

## Further reading
- [SURF SANE (healthdata.nl)](https://www.healthdata.nl/en/services/surf-sane)
- [Access to sensitive data in a secure virtual research environment (KB Lab)](https://lab.kb.nl/news/access-sensitive-data-secure-virtual-research-environment)
- [The 'Five Safes' Framework and applying it to OpenSAFELY (Bennett Institute)](https://www.bennett.ox.ac.uk/blog/2023/03/the-five-safes-framework-and-applying-it-to-opensafely/)
- [v2 Ocean Compute-to-Data Release (Ocean Protocol blog)](https://blog.oceanprotocol.com/v2-ocean-compute-to-data-release-b856131f1ad8)
- ["SoK: Gradient Leakage in Federated Learning", arXiv:2404.05403](https://arxiv.org/html/2404.05403v1)

[^sane]: [SANE: trusted research environment for analysing sensitive data (SURF)](https://www.surf.nl/en/services/compute/sane). Primary. Checked 2026-10-22.
[^opensafely]: [Safe data access: The Five Safes (OpenSAFELY docs)](https://docs.opensafely.org/five-safes/). Primary. Checked 2026-10-02, not rechecked.
[^five-safes]: [Desai, Ritchie & Welpton, "Five Safes: designing data access for research", 2016](https://www.researchgate.net/publication/292975549_Five_Safes_designing_data_access_for_research). Study. Checked 2026-10-02, not rechecked.
[^tre-model-release]: ["Safe machine learning model release from Trusted Research Environments: The SACRO-ML package", arXiv:2212.01233](https://arxiv.org/pdf/2212.01233). Study. Checked 2026-10-02, not rechecked.
[^sacro-toolkit]: ["A multi-language toolkit for the semi-automated checking of research outputs", arXiv:2212.02935](https://arxiv.org/pdf/2212.02935). Study. Checked 2026-10-02, not rechecked.
[^ocean-nodes]: [Introducing Ocean Nodes (Ocean Protocol blog)](https://blog.oceanprotocol.com/introducing-ocean-nodes-decentralized-practical-solution-for-building-powerful-ai-c72fc6747165). Primary. Checked 2026-12-02, page not reachable.
[^carlini-extraction]: [Carlini et al., "Extracting Training Data from Large Language Models", USENIX Security 2021](https://arxiv.org/pdf/2012.07805). Study. Checked 2026-10-02, not rechecked.
[^dlbox]: [DLBOX, NDSS 2025](https://www.ndss-symposium.org/wp-content/uploads/2025-3001-paper.pdf). Study. Checked 2026-10-02, not rechecked.
[^sok-gradient-leakage]: ["SoK: On Gradient Leakage in Federated Learning", USENIX Security 2025](https://www.usenix.org/system/files/usenixsecurity25-du.pdf). Study. Checked 2026-10-02, not rechecked.
[^gradient-inversion]: ["Practical Feasibility of Gradient Inversion Attacks in Federated Learning", arXiv:2508.19819](https://arxiv.org/pdf/2508.19819). Study. Checked 2026-10-02, not rechecked.
