---
summary: "Methods that try to show after the fact that a model was trained on a given document or collection."
control: host
effort: run-service
step: built
effect: no-effect
acts_on: []
openness: {}
outcomes: []
side_effects: low
---
# Training detection

Family: [After the download](README.md) · Last checked: 2026-10-22
Also in: [Compute to data](compute-to-data.md) (memorisation, the leak this file's methods try to find), [Access records](access-records.md) (logs as evidence next to detection)

## What it is
Methods that try to show, after the fact, that a model was trained on a document or collection, or that spoil training on it. They give a rights holder evidence and act as a deterrent. None is a control that a host can promise. Today's methods are fragile against labs that deduplicate and train for about one epoch.

| Method | What it tries to show | State of evidence | Usefulness as a backstop |
|--------|-----------------------|-------------------|--------------------------|
| Membership inference | "This document was in the training set" | Duan et al., COLM 2024[^duan]: on Pile-trained models from 160M to 12B parameters, attacks "barely outperform random guessing for most settings"; apparent successes came from distribution shift. Ertan et al., January 2026 preprint[^ertan]: attacks lose effectiveness against models fine-tuned on paraphrases, so they are "insufficient, on their own" for copyright auditing | Very weak |
| Dataset inference | "This collection was in the training set" | Maini et al., NeurIPS 2024[^dataset-inference]: first meaningful power, aggregates weak signals; needs a clean comparison set and compute | Moderate, not battle-tested |
| Copyright traps / canaries | Detect inserted fake sequences | Meeus et al., ICML 2024[^copyright-traps]: needs long sequences repeated about 1,000 times; deduplication removes them | Weak against careful labs |
| Data watermarks | Statistical test with a controlled false-positive rate | Wei, Wang & Jia, ACL Findings 2024[^wei-watermarks]: strongest guarantee, but must be inserted before release | Moderate; robustness against filtering open |
| Verbatim tracing | Find exact overlaps between output and corpus | OLMoTrace (Ai2, 2025)[^olmotrace]: open-source, returns matches within seconds; works only when the training corpus is open | Only for open models |
| Image cloaking (Glaze, Nightshade) | Spoil training on images | Nightshade paper, IEEE S&P 2024[^nightshade]; reported as largely defeated by 2025 to 2026 (see poisoning.ai[^glaze-2026]) | Not reliable. Images only. |

For training, attribution is a research problem. Influence methods such as TRAK (Park et al., ICML 2023)[^trak] need white-box access to the model and the data. They give statistical estimates, not legal proof. For retrieval, attribution is a lookup; see the [family README](README.md#attribution-rag-and-training-differ).

## Problems it addresses
- [Getting rules followed](../../../problems.md#getting-rules-followed): evidence after the rules were broken.

## Adoption
| Step | State | Evidence |
|------|-------|----------|
| Specified | Research methods, not standards. | The papers above |
| Built | Yes, as research code and, for OLMoTrace, a live tool: available in the Ai2 Playground[^olmotrace-blog] since 9 April 2025 for OLMo 2 32B, OLMo 2 13B and OLMoE 1B 7B. Glaze and Nightshade are tools for artists. | OLMoTrace[^olmotrace]; Nightshade[^nightshade] |
| Used by hosts | Not found for repositories of open text and data. No court ruling or complaint that relied on membership inference was found (as of 2026-10-22). The Ertan preprint notes that the 2025 *Bartz v. Anthropic* ruling rested on documents and company admissions, not on technical analysis of the model. | Ertan et al.[^ertan] |
| Followed by bots | Not applicable. These methods act on trained models, not on bot behaviour. | |

## Effect

**No effect.** Membership inference is barely better than random on modern LLMs: on Pile-trained models from 160M to 12B parameters, attacks "barely outperform random guessing for most settings" (Duan et al., COLM 2024[^duan]). Dataset inference and data watermarks are stronger but have conditions.

Acts on: no visitor. These methods examine trained models after release, and they say nothing about bot behaviour.

Openness: none. These methods only examine trained models after release and limit nothing.

## Incentives
- **Hosts:** evidence for complaints and legal claims. Data watermarks must be inserted before release, which changes the published data. Cost and take-up by hosts: Not found.
- **Bot operators:** none to honour it. A careful lab that deduplicates removes traps. Whether labs fear detection: Not found.

## Limits and side effects
- All methods are probabilistic. A result is a deterrent and a source of evidence, not proof of what a lab did.
- Several need the rights holder to have prepared before release (watermarks, traps) or to have a clean comparison set (dataset inference).
- Tracing needs an open training corpus. Closed models are out of reach.
- Image cloaking is out of scope for text and data repositories.

## Related
- [Compute to data](compute-to-data.md): keeps the data from leaving, so nothing needs detecting.
- [Access records](access-records.md): logs show what a host allowed, which strengthens a detection claim.
- [Usage control](usage-control.md): in-use control on the consumer's machines.
- [GPAI Code of Practice](../../rules-and-norms/codes-of-conduct/gpai-code-of-practice.md): the complaint route for rights holders.

## Further reading
- [Shilov & Meeus, "The Mosaic Memory of Large Language Models", arXiv:2405.15523](https://arxiv.org/pdf/2405.15523)
- [The Register, "Artists can now poison their images to deter misuse by AI", 2024](https://www.theregister.com/2024/01/20/nightshade_ai_images/)
- [MIT Technology Review, "The AI lab waging a guerrilla war over exploitative AI", 2024](https://www.technologyreview.com/2024/11/13/1106837/ai-data-posioning-nightshade-glaze-art-university-of-chicago-exploitation/)

[^duan]: [Duan et al., "Do Membership Inference Attacks Work on Large Language Models?", COLM 2024](https://arxiv.org/abs/2402.07841). Study. Checked 2026-10-22.
[^ertan]: [Ertan et al., "On the Evidentiary Limits of Membership Inference for Copyright Auditing", arXiv:2601.12937, January 2026](https://arxiv.org/abs/2601.12937). Study, preprint. Checked 2026-10-22.
[^dataset-inference]: [Maini et al., "LLM Dataset Inference: Did you train on my dataset?", NeurIPS 2024](https://www.researchgate.net/publication/381308479_LLM_Dataset_Inference_Did_you_train_on_my_dataset). Study. Checked 2026-10-02, not rechecked.
[^copyright-traps]: [Meeus, Shilov et al., "Copyright Traps for Large Language Models", ICML 2024](https://proceedings.mlr.press/v235/meeus24a.html). Study. Checked 2026-10-02, not rechecked.
[^wei-watermarks]: [Wei, Wang & Jia, "Proving membership in LLM pretraining data via data watermarks", ACL Findings 2024](https://aclanthology.org/2024.findings-acl.788/). Study. Checked 2026-10-02, not rechecked.
[^olmotrace]: [Ai2, "OLMoTrace", arXiv:2504.07096, 2025](https://arxiv.org/abs/2504.07096). Study. Checked 2026-10-22.
[^nightshade]: [Shan et al., "Nightshade", IEEE S&P 2024](https://people.cs.uchicago.edu/~ravenben/publications/pdf/nightshade-oakland24.pdf). Study. Checked 2026-10-02, not rechecked.
[^glaze-2026]: ["Does Glaze actually work in 2026?" (poisoning.ai)](https://poisoning.ai/articles/does-glaze-actually-work/). Secondary. Checked 2026-10-02, not rechecked.
[^trak]: [Park et al., "TRAK: Attributing Model Behavior at Scale", ICML 2023](https://arxiv.org/pdf/2303.14186). Study. Checked 2026-10-02, not rechecked.
[^olmotrace-blog]: [Ai2 blog, "OLMoTrace", 9 April 2025](https://allenai.org/blog/olmotrace). Primary. Checked 2026-10-22.
