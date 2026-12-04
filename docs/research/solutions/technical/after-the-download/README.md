# After the download

Category: [Technical](../README.md) · Last checked: 2026-10-22

## What this family does
A host can enforce the gate: who gets access, how much, for how long. It cannot enforce what happens after the bytes leave infrastructure it controls. This family covers what is left: control while data is used on someone else's machines, keeping the data inside an environment the host runs, detecting training use later, and keeping records that prove what was allowed.

- **Enforceable:** who gets access, how much (rate, volume), for how long, and access only inside a trusted research environment (TRE).
- **Only recorded or attested:** purpose ("non-commercial research"), "no AI training", attribution, deletion after use, no redistribution.
- **Detectable later, weakly:** whether a model was trained on given data.[^duan][^ertan]
- **Not enforceable by technology:** share-alike for derived models, and revocation once a model is trained.[^unlearning]

This split is a judgement made for this research, not a measurement.

## Four moments of enforcement

| Moment | What can stop a violation | Who controls it | Solution file |
|--------|---------------------------|-----------------|---------------|
| 1. Before access | Identity checks, eligibility, review, tokens, payment | Host or broker | [Access passes](../access-passes/), [Blocking and throttling](../blocking-and-throttling/) |
| 2. During use, on the consumer's machines | Usage control (UCON), dataspace connectors, DRM, confidential computing | The consumer, unless they run a stack the host specifies | [Usage control](usage-control.md) |
| 3. Instead of release (compute to data) | TRE perimeter, output checks | The TRE operator | [Compute to data](compute-to-data.md) |
| 4. After the fact | Logs, receipts, detection of training use, legal complaints | Host (logs), rights holder (detection), regulator (complaints) | [Training detection](training-detection.md), [Access records](access-records.md) |

The moments are a judgement made for this research. Moment 1 is solid ground. Tokens, scoped grants and review decide what a requester can get. A licence server that requires a token in the `Authorization` header works the same way. It only works where the host or broker controls the channel, and it says nothing about later use.

## Solutions
| Solution | Problems | Highest step reached | Where it is used |
|----------|----------|----------------------|------------------|
| [Usage control](usage-control.md) | [Getting rules followed](../../../problems.md#getting-rules-followed) | Built | Among cooperating dataspace partners[^connector-survey] |
| [Compute to data](compute-to-data.md) | [Getting rules followed](../../../problems.md#getting-rules-followed), [Personal data](../../../problems.md#personal-data) | Built | Sensitive data (SURF SANE,[^sane] OpenSAFELY[^opensafely]) |
| [Training detection](training-detection.md) | [Getting rules followed](../../../problems.md#getting-rules-followed) | Built (research code) | Research; OLMoTrace for open models[^olmotrace] |
| [Access records](access-records.md) | [Getting rules followed](../../../problems.md#getting-rules-followed), [Losing sight](../../../problems.md#losing-sight) | Built | Certificate Transparency,[^ct] Sigstore Rekor;[^rekor] consent receipt formats[^kantara] |

## Enforceability matrix

The matrix is a judgement made for this research, not a measurement.

Modes: **Gated** = the host or broker can stop it. **Detectable** = may be found later, with uncertain reliability. **Declared** = recorded or attested only; relies on good faith plus law and contract. **None** = no credible mechanism.

| Policy term | Outside a TRE | Inside a host-controlled TRE | Notes |
|-------------|---------------|------------------------------|-------|
| No AI training | Declared, and weakly detectable | Gated for input; model export still leaks risk | Strongest case for compute to data |
| Training allowed, non-commercial only | Declared | Gated if only approved projects run | Purpose is self-declared |
| Attribution required | Declared (training); gated (retrieval the host serves) | Gated for outputs the host screens | Retrieval and training need different terms |
| Rate limit or crawl budget | Gated at the edge | Gated | Needs an edge check |
| Pay or contribute back | Gated at the gate (HTTP 402 style) | Gated | Payment is enforceable; what happens after payment is not |
| Time-limited access | Gated for new access (token expiry) | Gated (project shutdown) | |
| No redistribution | Detectable at best (find mirrors) | Gated | |
| Delete after use | Declared | Gated | A deletion attestation can be asked for |
| Share-alike for derived models | None (contract only) | Contract only | Like copyleft: enforced in court, not code |
| Access only in a TRE | Not applicable | Gated | The strongest term a host can offer |

## Attribution: RAG and training differ
- **RAG and retrieval agents:** attribution is a lookup. The system fetched a document and can cite it. A host can require citation and check it inside pipelines it hosts.
- **Training:** attribution is a research problem. Influence methods like TRAK need white-box access and give statistical estimates, not legal proof.[^trak] See [training detection](training-detection.md).

So "attribution required" is enforceable for retrieval inside the host's infrastructure, and only a promise for training elsewhere. User-driven retrieval agents and training crawlers need different terms.

## Revocation and unlearning
Once a model has been trained, revoking a licence cannot be turned into a checked technical "forget". Recent work calls many "unlearning" methods output suppression, not removal, and says benchmarks are weak at measuring real forgetting.[^unlearning] Revocation is the start of a contract or legal process: stop further access, ask for retraining or withdrawal, escalate. It is not a technical undo.

## Threat model
| Threat | Mitigation | Remaining risk |
|--------|------------|----------------|
| Token sharing or resale | Short-lived, narrow tokens; bind to the client key (DPoP, Web Bot Auth); watch usage patterns | A willing holder can always pass data on |
| Purpose misrepresentation | Provider review; organisation accountability; AI Act training-data summaries as an outside check (source not found) | Cannot be checked at the gate |
| Laundering via republication (Hugging Face, Common Crawl) | Terms that travel with metadata (Croissant RAI, licence in file headers); takedowns | Largely out of reach |
| Sybil registrations | Bind registration to an institution or verified organisation | Tension with openness for small actors |
| Residential proxies | Token-based access instead of IP rules | Arms race at the edge |
| "Lawful but awful": CC BY content trained on legally, with heavy load and nothing given back | Load tools and sanctioned channels, not rights tools | A norms gap, not an enforcement gap |
| Insider in a TRE | Five Safes people and setting controls;[^five-safes] in-TRE audit | Mitigated, not removed |

## Analysis
- **Does the family work?** For the gate and for TRE-only access, yes. For use after release, no technical method found works against an unwilling trainer.[^duan][^ertan][^edc-patterns] After-the-fact detection is a deterrent and a source of evidence, not a control a host can promise.
- **Who uses it?** TREs and dataspaces are used for sensitive data among cooperating partners.[^sane][^connector-survey] Use for open content: Not found.[^no-open-content-use]
- **Do bots honour it?** Not applicable. These measures do not rely on bots honouring a signal.
- **Incentives:** hosts get evidence and, with TREs, control. For bot operators: Not found. The host side is a judgement, not a measurement.
- **What is missing:** a credible way to enforce "no training" outside a TRE, and checks on exported models.

## For the gateway
The bot gateway covers open content only and never sends bots to TREs, so compute to data does not apply. What fits [doc 09](../../../../gateway/09-target-architecture.md) is the gated and declared split (P8) and evidence by default (P9):

- **Gated:** whether a bot is checked in, the terms version it accepted, token scope and expiry, rate at the edge, volume per channel.
- **Declared:** no training, attribution, takedown, deletion, no redistribution. The takedown line is only a promise.
- **Evidence:** the ledger of acceptances, tokens, usage and give-back is hash-chained from the pilot on, so it can be checked. It proves what the gateway allowed, not what a bot did.
- **Do not claim** that "no training" or attribution is enforced after release, or that revocation makes a model forget.

Directions across families are compared in [directions](../../../../report/directions.md).

## Further reading
- ["Learning What to Forget: Improving LLM Unlearning via Learned Token-Level Importance", arXiv:2606.06320](https://arxiv.org/pdf/2606.06320)
- ["Less is More: Geometric Unlearning for LLMs with Minimal Data Disclosure", arXiv:2605.01735](https://arxiv.org/pdf/2605.01735)
- [Croissant-RAI: Standardized Dataset Docs for AI, arXiv:2407.16883](https://www.emergentmind.com/papers/2407.16883)

[^duan]: [Duan et al., "Do Membership Inference Attacks Work on Large Language Models?", COLM 2024](https://arxiv.org/abs/2402.07841). Study. Checked 2026-10-22.
[^ertan]: [Ertan et al., "On the Evidentiary Limits of Membership Inference for Copyright Auditing", arXiv:2601.12937, January 2026](https://arxiv.org/abs/2601.12937). Study, preprint. Checked 2026-10-22.
[^unlearning]: ["Position: The Term 'Machine Unlearning' Is Overused in LLMs", arXiv:2606.27379](https://arxiv.org/pdf/2606.27379). Study. Checked 2026-10-02, not rechecked.
[^connector-survey]: ["A Survey of Dataspace Connector Implementations", arXiv:2309.11282](https://arxiv.org/pdf/2309.11282). Study. Checked 2026-10-02, not rechecked.
[^edc-patterns]: ["Policy Patterns for Usage Control in Data Spaces", arXiv:2309.11289](https://arxiv.org/pdf/2309.11289). Study. Checked 2026-10-02, not rechecked.
[^sane]: [SANE: trusted research environment for analysing sensitive data (SURF)](https://www.surf.nl/en/services/compute/sane). Primary. Checked 2026-10-22.
[^opensafely]: [Safe data access: The Five Safes (OpenSAFELY docs)](https://docs.opensafely.org/five-safes/). Primary. Checked 2026-10-02, not rechecked.
[^five-safes]: [Desai, Ritchie & Welpton, "Five Safes: designing data access for research", 2016](https://www.researchgate.net/publication/292975549_Five_Safes_designing_data_access_for_research). Study. Checked 2026-10-02, not rechecked.
[^olmotrace]: [Ai2, "OLMoTrace", arXiv:2504.07096, 2025](https://arxiv.org/abs/2504.07096). Study. Checked 2026-10-22.
[^ct]: [Certificate Transparency (certificate.transparency.dev)](https://certificate.transparency.dev/). Primary. Checked 2026-10-22.
[^rekor]: [Sigstore docs, logging overview](https://docs.sigstore.dev/logging/overview/). Primary. Checked 2026-10-22.
[^kantara]: [Kantara Initiative, Consent Receipt Specification 1.0](https://kantarainitiative.org/kantara-initiative-releases-first-open-global-consent-receipt-specification/). Primary. Checked 2026-10-02, not rechecked.
[^trak]: [Park et al., "TRAK: Attributing Model Behavior at Scale", ICML 2023](https://arxiv.org/pdf/2303.14186). Study. Checked 2026-10-02, not rechecked.
[^no-open-content-use]: Not found. Searched 2026-10-22. Recorded in [Usage control](usage-control.md).
