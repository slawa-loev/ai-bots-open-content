# Licence information

Category: [Technical](../README.md) · Last checked: 2026-10-22

## What this family does

Licence information says under which terms a work or dataset is shared, in the metadata of the record, in a header on the landing page, or in a licence text. It is written for people, registries and tools that look up a record. Most of it does not say anything about AI. Signals that a host aims at crawlers are in [usage signals](../usage-signals/README.md).

## Solutions

| Solution | Problems | Highest step reached | Where it is used |
|----------|----------|----------------------|------------------|
| [Licence fields](licence-fields.md) (DataCite, Crossref, schema.org, DCAT-AP, Dataverse) | [Setting the rules](../../../problems.md#setting-the-rules), [no clean route](../../../problems.md#no-clean-route) | Used by hosts | Scholarly infrastructure[^datacite-rights][^crossref-license] |
| [FAIR Signposting](signposting.md) | [Setting the rules](../../../problems.md#setting-the-rules) | Used by hosts, by platform | Zenodo, Dataverse, Dryad, figshare, DSpace 7 and others (adopters page);[^signposting-adopters] Fairdata Etsin since June 2026[^etsin] |
| [Croissant and RAI](croissant.md) | [Setting the rules](../../../problems.md#setting-the-rules) | Used by hosts, by platform default and conference rule | Hugging Face (generated for every Hub dataset),[^hf-croissant] NeurIPS 2026 datasets track[^neurips] |
| [Language resource licences](language-resource-licences.md) | [Setting the rules](../../../problems.md#setting-the-rules), [no clean route](../../../problems.md#no-clean-route) | Used by hosts | CLARIN,[^kielipankki] ELRA,[^elra-wizard] DALICC[^dalicc] |
| [AI-specific licences](ai-specific-licences.md) | [Setting the rules](../../../problems.md#setting-the-rules) | Specified and built | Hugging Face (OpenRAIL tag)[^hf-openrail] |

## Side note: ODRL, DPV and the Data Spaces profile

ODRL is a policy language, not a solution a host adopts on its own. It sits behind [TDMRep](../usage-signals/tdmrep.md)'s `tdm-policy` and behind DCAT's `odrl:hasPolicy`,[^dcat-odrl] and dataspaces use it.[^edc-patterns]

- **State.** ODRL 2.2 is a W3C Recommendation (2018), kept by the ODRL Community Group.[^odrl-repo] The main current work is ODRL Formal Semantics (draft dated 10 March 2026), which defines how an evaluator decides which rules apply.[^odrl-list][^odrl-semantics] Open-source evaluators exist, such as SolidLab's ODRL-Evaluator (EYE reasoner).[^odrl-evaluator] A usage-control paper is reported to call the Eclipse Dataspace Components connector the most mature instantiation of the IDSA architecture (seen only in a search summary).[^edc-patterns] Whether it runs ODRL policies in production is unverified.
- **Profiles that matter for AI.** The ODRL Data Spaces profile defines a `Train` action, `http://www.w3.org/ns/odrl/2/acceptTrain`.[^odrl-dataspaces] The W3C DPV and ODRL guide offers purposes such as `dpv:AcademicResearch`, `dpv:NonCommercialResearch` and `dpv:CommercialPurpose`.[^dpv-odrl] AIUP is an AI Act use-policy profile from a workshop paper: a research proposal, not adopted.[^aiup]
- **Where it fails.** ODRL enforces nothing: it needs an evaluator and a gate. There is no standard way to compare a provider's offer with a requester's request. Writing ODRL by hand is hard for curators. These are judgements, not measurements. No AI crawler reads it ([RSL against ODRL](../usage-signals/rsl-terms.md#rsl-against-odrl)) (source not found).

```json
{"@context": "http://www.w3.org/ns/odrl.jsonld",
 "@type": "Set",
 "uid": "https://example.org/policy/no-ai-training",
 "prohibition": [{"target": "https://example.org/dataset/123",
                  "action": "http://www.w3.org/ns/odrl/2/acceptTrain"}]}
```

## Analysis

### What is the effect?

For people, the fields give a human or a registry an answer. For AI use, there is no evidence of an effect. GLAM-E Lab (June 2025) found no sign that bots behave differently for openly licensed collections.[^glame] The Data Provenance Initiative audited more than 1,800 text datasets and reports licence omission of 70%+ and error rates of 50%+ on popular hosting sites.[^dpi]

### Who uses it?

Registries, repositories and conferences, by norm or rule. Whether bots read it: no source says so (source not found).

### Incentives

For hosts, licence fields are part of ordinary metadata. Crossref's TDM click-through shows the limit of better technology without demand: only 2 publishers kept using it and fewer than 300 tokens were issued.[^crossref-tdm]

### What is missing

- Licence codes do not say what AI use is allowed, so a tool must map a code to a policy.
- Some sites link their own code lists, not SPDX.[^etsin]
- Language resources lag publishing: concepts such as ACA (research only) fit ODRL, but the tooling and practice are not there. This is a judgement, not a measurement.
- No rule for which source wins when several exist (source not found).

## For the gateway

The gateway reads licence information as input: first FAIR Signposting headers, then a full ODRL policy (TDMRep `tdm-policy` or DCAT `odrl:hasPolicy`), then a licence code from DataCite, Crossref or Dataverse, and last the coarse AI signals. A licence code gives a default marked "derived from licence", and the provider confirms it. Each item names its own licence in a `Link rel="license"` header, and the bulk channel takes only items whose licence allows copying ([doc 09](../../../../gateway/09-target-architecture.md), [doc 12](../../../../gateway/12-content-scope-and-channel-network.md)). The gateway also emits terms as ODRL and Croissant RAI exports.

## Further reading

- [ODRL Community Group, W3C](https://www.w3.org/community/odrl/).
- [Policy Evaluation and Enforcement on the Web with ODRL, tutorial](https://potr-knows.github.io/odrl-tutorial/).
- [What Does ODRL Mean? arXiv:2606.24344](https://arxiv.org/html/2606.24344v1). Study.
- [Axis-Aligned Semantics for ODRL, arXiv:2602.19878](https://arxiv.org/pdf/2602.19878). Study.

[^datacite-rights]: [DataCite Metadata Schema 4.6: Rights](https://datacite-metadata-schema.readthedocs.io/en/4.6/properties/rights/). Primary. Checked 2026-10-02.
[^crossref-license]: [Crossref: License information](https://www.crossref.org/documentation/schema-library/markup-guide-metadata-segments/license-information/). Primary. Checked 2026-10-02.
[^signposting-adopters]: [Signposting adopters](https://signposting.org/adopters/). Primary. Checked 2026-10-22.
[^etsin]: [Etsin now supports Signposting, Fairdata.fi](https://www.fairdata.fi/en/etsin-now-supports-signposting/). Primary. Checked 2026-10-22.
[^hf-croissant]: [Hugging Face, Get Croissant metadata](https://huggingface.co/docs/dataset-viewer/croissant). Primary. Checked 2026-10-22.
[^neurips]: [NeurIPS 2026 Evaluations and Datasets Hosting Guidelines](https://neurips.cc/Conferences/2026/EvaluationsDatasetsHosting). Primary. Checked 2026-10-22.
[^kielipankki]: [CLARIN License Categories, Kielipankki](https://www.kielipankki.fi/support/clarin-lc/). Primary. Checked 2026-10-22.
[^elra-wizard]: [The ELRA License Wizard, ACL Anthology L16-1718](https://aclanthology.org/L16-1718/). Study. Checked 2026-10-02.
[^dalicc]: [DALICC: A Framework for Publishing and Consuming Data Assets Legally](https://ceur-ws.org/Vol-2198/paper_114.pdf). Study. Checked 2026-10-02.
[^hf-openrail]: [Datasets with openrail license, Hugging Face](https://huggingface.co/datasets?license=license:openrail). Observation. Checked 2026-10-02.
[^dcat-odrl]: [w3c/dx-dcat issue #155, How to use ODRL in DCAT?](https://github.com/w3c/dx-dcat/issues/155). Secondary. Checked 2026-10-02.
[^edc-patterns]: [A Survey of Dataspace Connector Implementations / Policy Patterns for Usage Control in Data Spaces, arXiv:2309.11289](https://arxiv.org/pdf/2309.11289). Study. Search summary only; not opened.
[^odrl-repo]: [W3C ODRL Community Group repository](https://github.com/w3c/odrl). Primary. Checked 2026-10-02.
[^odrl-list]: [Next Semantics of ODRL Meetings, public-odrl, June 2026](https://lists.w3.org/Archives/Public/public-odrl/2026Jun/0003.html). Primary. Checked 2026-10-02.
[^odrl-semantics]: [Evaluation and Comparison Semantics for ODRL, arXiv:2509.05139](https://arxiv.org/pdf/2509.05139). Study. Checked 2026-10-02.
[^odrl-evaluator]: [SolidLabResearch/ODRL-Evaluator](https://github.com/SolidLabResearch/ODRL-Evaluator). Primary (code). Checked 2026-10-02.
[^odrl-dataspaces]: [ODRL Profile: Data Spaces](https://w3c.github.io/odrl/profile-dataspaces/). Primary. Checked 2026-10-02.
[^dpv-odrl]: [Guide for using DPV with ODRL](https://w3c.github.io/dpv/guides/dpv-odrl). Primary. Checked 2026-10-02.
[^aiup]: [AIUP: an ODRL Profile for AI Use Policies, CEUR-WS](https://ceur-ws.org/Vol-3759/paper17.pdf). Study. Checked 2026-10-02.
[^glame]: [GLAM-E Lab, June 2025](https://www.glamelab.org/files/Are_AI_Bots_Knocking_Cultural_Heritage_Offline.pdf). Study. Checked 2026-10-02.
[^dpi]: [The Data Provenance Initiative, arXiv:2310.16787](https://arxiv.org/abs/2310.16787). Study. Checked 2026-10-22 (abstract).
[^crossref-tdm]: [Crossref, Evolving our support for text-and-data mining](https://www.crossref.org/blog/evolving-our-support-for-text-and-data-mining/). Primary. Checked 2026-10-22.
