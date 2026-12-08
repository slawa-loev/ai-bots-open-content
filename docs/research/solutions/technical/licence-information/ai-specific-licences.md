---
summary: "Licences written with model and dataset use in mind, such as OpenRAIL, the Montreal Data License and CDLA-Permissive-2.0."
control: needs-bots
effort: add-header
step: used-by-hosts
effect: untested
acts_on: [polite]
openness: {rights: restricts}
outcomes: []
side_effects: low
---
# AI-specific licences

Family: [Licence information](README.md) · Last checked: 2026-10-22
Also in: [Licensing deals](../../agreements/licensing-deals/contract-clauses.md) ("no AI" contract clauses)

## What it is

Licences written with model and dataset use in mind.

- **OpenRAIL / RAIL:** banned-use clauses for models and datasets (Behavioral Use Licensing, arXiv:2011.03116[^behavioral-use]). Common as a Hugging Face tag (datasets with openrail[^hf-openrail]).
- **Montreal Data License:** separates "use the data" from "use the data with a model" (arXiv:1903.12262[^montreal-licence]). The split matches aipref's `train-ai` against `ai-use`.
- **CDLA-Permissive-2.0:** a simple open data licence that allows training (cdla.dev[^cdla], FAQ[^cdla-faq]).
- **AI2 ImpACT:** licence tiers by risk (licence text on Hugging Face[^ai2-impact]). Exact clause text was not verified.
- **"No AI training" contract clauses** (for example Common Paper's standard clause[^commonpaper-ai]) are now normal in contracts. See [contract clauses](../../agreements/licensing-deals/contract-clauses.md). They raise the question of whether a contract clause should be mirrored as a machine-readable signal.

## Problems it addresses

- [Setting the rules](../../../problems.md#setting-the-rules) and [no clean route](../../../problems.md#no-clean-route).

## Adoption

| Step | State | Evidence |
|------|-------|----------|
| Specified | Yes, each as a licence text. | Links above |
| Built | Yes. Licence texts and a Hugging Face tag. No tooling tracks adherence to behavioural-use clauses. | arXiv:2505.22287[^arxiv-behavioral-tracking] |
| Used by hosts | Yes, by choice. OpenRAIL: has a Hugging Face licence tag, which hosts choose per dataset. The datasets were not counted. The others: not found. | Hugging Face[^hf-openrail] |
| Followed by bots | Not found. | |

## Effect

**Untested.** Nothing in writing shows an effect. The clauses are not tracked: no tool checks whether behavioural-use clauses are followed.[^arxiv-behavioral-tracking]

Acts on: polite bots, if their operators choose to follow the clauses. The clauses are licence text and nothing checks them.

Openness: restricts rights. The licences carry behavioural-use clauses that limit what a user may do with the content. The server still answers as before.

## Incentives

- **Hosts:** a licence can carry behavioural limits that a signal cannot, such as banned uses. The cost is that nobody checks them (arXiv:2505.22287[^arxiv-behavioral-tracking]).
- **Bot operators:** none found. A user bound by a licence is bound whether or not a crawler reads it, which is the only pressure found.

## Limits and side effects

- Adherence is not tracked.
- None of these licences is read by a crawler.
- Models and datasets are different objects; OpenRAIL applies to both.

## Related

- [Licence fields](licence-fields.md), [language resource licences](language-resource-licences.md).
- [aipref](../usage-signals/aipref.md): the same training against use split in a signal.
- [Contract clauses](../../agreements/licensing-deals/contract-clauses.md).

## Further reading

None.

[^behavioral-use]: [Behavioral Use Licensing for Responsible AI, arXiv:2011.03116](https://arxiv.org/pdf/2011.03116). Study. Checked 2026-10-02.
[^hf-openrail]: [Datasets with openrail license, Hugging Face](https://huggingface.co/datasets?license=license:openrail). Observation. Checked 2026-10-02.
[^montreal-licence]: [The Montreal Data License, arXiv:1903.12262](https://arxiv.org/pdf/1903.12262). Study. Checked 2026-10-02.
[^cdla]: [Community Data License Agreement, cdla.dev](https://cdla.dev/). Primary. Checked 2026-10-02.
[^cdla-faq]: [CDLA FAQ](https://cdla.dev/faq-resources/faq/). Primary. Checked 2026-10-02.
[^ai2-impact]: [ai2_impact_lr_license.md, Hugging Face](https://www.huggingface.co/datasets/allenai/RLVR-IFeval/blame/main/ai2_impact_lr_license.md). Primary. Checked 2026-10-02.
[^commonpaper-ai]: [Prohibit AI training, Common Paper](https://commonpaper.com/standards/cloud-service-agreement/prohibit-ai-training/). Primary. Checked 2026-10-02.
[^arxiv-behavioral-tracking]: [New Tools are Needed for Tracking Adherence to AI Model Behavioral Use Clauses, arXiv:2505.22287](https://arxiv.org/html/2505.22287v1). Study. Checked 2026-10-02.
