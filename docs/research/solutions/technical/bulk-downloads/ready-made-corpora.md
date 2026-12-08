---
summary: "Training corpora built from public domain, openly licensed or vetted text give a bot operator the content without a crawl of the repository."
control: needs-bots
effort: sign-contract
step: built
effect: untested
acts_on: [polite]
openness: {availability: adds}
outcomes: []
side_effects: low
---
# Ready-made corpora

Family: [Bulk downloads](README.md) · Last checked: 2026-10-22

## What it is

Researchers and non-profits have already built training corpora from text that is public domain or openly licensed, or that is vetted before release. A bot operator who takes one of these does not need to crawl a repository. This file covers four corpora and one opt-out tool.

## Problems it addresses

- [No clean route](../../../problems.md#no-clean-route)

## Adoption

| Step | State | Evidence |
|------|-------|----------|
| Specified | No shared standard. Each corpus sets its own sourcing rule. | |
| Built | Yes | Below |
| Used by hosts | Not applicable. Repositories are the source, not the user. Which repositories feed them: not yet researched. | |
| Followed by bots | Not found. No evidence on whether AI developers prefer these corpora to crawling. | |

## Effect

**Untested.** Searched 2026-10-22.

Acts on: polite bots, if their operators choose to use a corpus. A bot operator who takes one of these corpora does not need to crawl a repository, but we found no evidence on whether AI developers prefer them to crawling.

Openness: adds availability. A corpus adds a route to the content and limits nothing.

## Incentives

- **Hosts:** a corpus that carries their content without crawling reduces load. They often have no say in which corpus includes it.
- **Bot operators:** clean licences lower legal risk. Coverage is smaller than a full crawl.

## Corpora

| Corpus | What it is | Governance model |
|--------|------------|------------------|
| Common Pile v0.1[^common-pile] (EleutherAI) | Public-domain and openly licensed text | Clean sourcing: only admit cleanly licensed content |
| Common Corpus[^common-corpus] (Pleias) | About 2.27 trillion tokens as of 2026-10-22, first released March 2024[^openfuture-common-corpus]. Data that is uncopyrighted or freely licensed, in collections for culture, government, code, science and web. OpenScience is largely from OpenAlex. Partners include the AI Alliance and the French Ministry of Culture. | Clean sourcing, with a licence field per document |
| Institutional Books 1.0[^institutional-books] | A 242B token dataset from Harvard Library's collections | Clean sourcing. Compared with Common Pile in Open Future[^openfuture-pathways]: two pathways for an AI commons. |
| BigScience ROOTS[^roots] | 1.6 TB composite multilingual dataset | Gated: the full corpus is available only to members of a Hugging Face organisation you apply to join. Even open-science AI projects vet who gets in. |
| BigCode "Am I in The Stack"[^bigcode-optout] | An opt-out tool for the code dataset: enter a username, see what is included, generate a pre-filled opt-out | A self-service opt-out screen, not a corpus |

## Limits and side effects

- Clean sourcing and gating are two different governance models. Neither lets a host say "not for this use" after the corpus is built.
- Common Crawl's opt-out only reaches future crawls (see [data dumps](data-dumps.md)).

## Related

- [Data dumps](data-dumps.md)
- [Mirror networks](mirror-networks.md)

## Further reading

None yet.

[^common-pile]: [The Common Pile v0.1 (EleutherAI)](https://blog.eleuther.ai/common-pile/). Primary. Checked 2026-10-02, not rechecked.
[^common-corpus]: [Common Corpus (Pleias, Hugging Face)](https://huggingface.co/datasets/PleIAs/common_corpus). Primary. Checked 2026-10-22.
[^institutional-books]: [Institutional Books 1.0 (arXiv)](https://arxiv.org/pdf/2506.08300). Study. Checked 2026-10-02, not rechecked.
[^openfuture-pathways]: [Common Pile and Institutional Books datasets chart two pathways for AI Commons (Open Future)](https://openfuture.eu/blog/common-pile-and-institutional-books-datasets-chart-two-pathways-for-ai-commons/). Secondary. Checked 2026-10-02, not rechecked.
[^roots]: [The BigScience ROOTS Corpus (arXiv)](https://arxiv.org/pdf/2303.03915). Study. Checked 2026-10-02, not rechecked.
[^bigcode-optout]: [opt-out-v2 README (BigCode)](https://github.com/bigcode-project/opt-out-v2/blob/main/README.md). Primary. Checked 2026-10-02, not rechecked.
[^openfuture-common-corpus]: [Common Corpus public domain data set released (Open Future, March 2024)](https://openfuture.eu/note/common-corpus-public-domain-data-set-released/). Secondary. Checked 2026-10-22.
