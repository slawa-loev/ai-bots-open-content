---
summary: A clause in a licence or service contract that bars the other party from using the content to train AI.
control: needs-bots
effort: sign-contract
step: used-by-hosts
effect: untested
acts_on: [polite]
openness: {rights: restricts}
outcomes: [selective-supply]
side_effects: low
---
# "No AI training" contract clauses

Family: [Licensing deals](README.md) · Last checked: 2026-10-22

## What it is
A clause in a licence or service contract that bars the other party from using the content to train AI. Common Paper, for example, publishes a standard "prohibit AI training" clause[^commonpaper-ai] for cloud service agreements. Such clauses are now normal in contracts. Libraries answer with their own principles for licences; see the [ICOLC statement as endorsed by LIBER](../../rules-and-norms/sector-positions/library-positions.md).

## Problems it addresses
- [Setting the rules](../../../problems.md#setting-the-rules): the clause states the rule in the contract.
- [No clean route](../../../problems.md#no-clean-route): a contract can also say what is allowed.

## Adoption
| Step | State | Evidence |
|------|-------|----------|
| Specified | Yes, as standard clauses | Common Paper[^commonpaper-ai] |
| Built | Not applicable: it is text | |
| Used by hosts | Yes, by choice. Described as normal in contracts. How many research or open-access hosts use it: Not found. Searched 2026-10-22. Authors Alliance[^authors-alliance] (October 2025) says a site can limit AI training in its terms but calls this "unlikely to be an effective solution". A University of Edinburgh author proposes database rights instead (Kluwer Copyright Blog, September 2025[^kluwer-repositories]). | |
| Followed by bots | Not applicable. Only by contract parties. Whether anyone checks compliance: Not found. Searched 2026-10-22: no detection tool, audit right or breach case in the sources. Jisc's guidance and ICOLC both point out that clauses on user actions can be "fundamentally unenforceable" | LIBER on ICOLC[^liber-icolc] |

## Effect

**Untested.** Searched 2026-10-22: no study of whether the clauses change AI use. Libraries report them spreading (for example Elsevier ScienceDirect Freedom and Springer Compact deals, per a University of Turku page[^utu-ai]).

Acts on: polite bots, if their operators choose to follow it by signing the contract. A clause binds only those who signed the contract, and the text does not say which group of bots that is.

Openness: restricts rights. The clauses in a contract limit what those who signed it may do with the content with AI. The server still answers as before.

## Incentives
- **Hosts:** a legal ground to act on a breach.
- **Bot operators:** a contract binds only those who signed it.

## Limits and side effects
- Under the DSM Directive, contract terms against research TDM (Art. 3) are void. The Art. 4 general exception is not on the list, so a clause binds an Art. 4 user. The law is set out in [EU copyright and TDM](../../../context/eu-copyright-tdm.md).
- Open question (raised for this research, not from a source): whether a contract clause should be mirrored as a machine-readable signal, so that bots see it.
- A broker that applies a clause to some requesters and not others is doing legal classification.

## Related
- [Publisher AI deals](publisher-ai-deals.md): the clauses in those deals are contracts.
- [Library positions](../../rules-and-norms/sector-positions/library-positions.md) and [publisher positions](../../rules-and-norms/sector-positions/publisher-positions.md).

[^commonpaper-ai]: [Prohibit AI training, Common Paper standard clause](https://commonpaper.com/standards/cloud-service-agreement/prohibit-ai-training/). Primary. Checked 2026-10-02, not rechecked.
[^authors-alliance]: [Institutional Repositories and AI Scraping (Authors Alliance, 8 October 2025)](https://www.authorsalliance.org/2025/10/08/institutional-repositories-and-ai-scraping). Secondary. Checked 2026-10-22.
[^kluwer-repositories]: [Protecting university repositories from aggressive web scraping using database rights (Kluwer Copyright Blog, 4 September 2025)](https://legalblogs.wolterskluwer.com/copyright-blog/protecting-university-repositories-from-aggressive-web-scraping-using-database-rights-to-retain-control-over-academic-content/). Secondary. Checked 2026-10-22.
[^liber-icolc]: [LIBER Endorses ICOLC Statement on AI in Licensing (LIBER, 10 Mar 2025)](https://libereurope.eu/article/liber-endorses-icolc-statement-on-ai-in-licensing/). Primary. Checked 2026-10-22.
[^utu-ai]: [Electronic resources and use of artificial intelligence tools (University of Turku, 23 April 2024)](https://www.utu.fi/en/news/news/electronic-resources-and-use-of-artificial-intelligence-tools). Primary. Checked 2026-12-02.
