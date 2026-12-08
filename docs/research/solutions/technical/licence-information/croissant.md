---
summary: "Croissant is a metadata format for machine-learning datasets that extends schema.org Dataset and adds responsible-AI documentation fields."
control: needs-bots
effort: change-config
step: used-by-hosts
effect: untested
acts_on: [polite]
openness: {}
outcomes: []
side_effects: low
---
# Croissant and responsible-AI metadata

Family: [Licence information](README.md) · Last checked: 2026-10-22
Also in: none

## What it is

Croissant is a metadata format for machine-learning datasets. It extends schema.org Dataset, and ML tools read it directly (Croissant 1.1 spec[^croissant-spec], paper[^croissant-paper]). The Responsible AI (RAI) part adds documentation fields for the dataset.

## Problems it addresses

- [Setting the rules](../../../problems.md#setting-the-rules): terms that reach the training pipeline, not just the web page.

## Adoption

| Step | State | Evidence |
|------|-------|----------|
| Specified | Yes. Version 1.1. | spec[^croissant-spec] |
| Built | Yes. The Croissant repository's integrations list names Kaggle and Hugging Face (both embed Croissant JSON-LD in dataset pages), OpenML (a Croissant button), TFDS, CKAN (from ckanext-dcat 2.3.0), Dataverse (an export addon) and Datasets Search. Hugging Face generates it automatically for every Hub dataset that can be converted to Parquet. | mlcommons/croissant[^croissant-integrations], Hugging Face docs[^hf-croissant] |
| Used by hosts | Yes, by vendor default. Hugging Face generates it for hosts as a default. The NeurIPS 2026 datasets track requires authors to provide a Croissant file with core and minimal Responsible AI fields, and failing to do so may be grounds for rejection. That is a conference rule, not a host choice. | NeurIPS 2026 hosting guidelines[^neurips] |
| Followed by bots | Not found. | |

## Effect

**Untested.** Nothing in writing shows an effect.

Acts on: polite bots, if their operators choose to read the fields. We found no source that says a bot reads these fields.

Openness: none. It describes a dataset in fields, and it sets no terms and no limits.

## Incentives

- **Hosts:** a dataset in Croissant is easier to load for ML users. A conference requirement pushes it.
- **Bot operators:** the fields sit where ML loading tools (such as `mlcroissant`) already read. No source was found saying a training pipeline checks the licence or RAI fields.

## Limits and side effects

- The terms are partly documentation, not conditions a tool checks.
- No legal weight is claimed for it in the sources read.

## Related

- [Licence fields](licence-fields.md), [AI-specific licences](ai-specific-licences.md).
- [After the download](../after-the-download/README.md): terms that travel with metadata.

## Further reading

None.

[^croissant-spec]: [Croissant Format Specification 1.1](https://docs.mlcommons.org/croissant/docs/croissant-spec-1.1.html). Primary. Checked 2026-10-22 (the page names no supporting platforms and does not list RAI terms).
[^croissant-paper]: [Croissant: A Metadata Format for ML-Ready Datasets, arXiv:2403.19546](https://arxiv.org/html/2403.19546v2). Study. Checked 2026-10-02, not rechecked.
[^croissant-integrations]: [mlcommons/croissant, integrations](https://github.com/mlcommons/croissant). Primary. Checked 2026-10-22.
[^hf-croissant]: [Hugging Face, Get Croissant metadata](https://huggingface.co/docs/dataset-viewer/croissant). Primary. Checked 2026-10-22.
[^neurips]: [NeurIPS 2026 Evaluations and Datasets Hosting Guidelines](https://neurips.cc/Conferences/2026/EvaluationsDatasetsHosting). Primary. Checked 2026-10-22.
