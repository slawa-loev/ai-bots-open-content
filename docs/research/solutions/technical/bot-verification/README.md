# Bot verification

Category: [Technical](../README.md) · Last checked: 2026-10-22

## What this family does

It answers one question for a host: is this request from who it says it is, and who answers for it? Every term, signal and licence a host publishes assumes the reader is who it claims to be. That fails today: a user agent is a string anyone can send. Cloudflare saw Perplexity switch to an undeclared browser user agent and rotate IP addresses outside its published ranges (Cloudflare, 4 August 2025).[^cf-perplexity] Hellman saw bots send "randomly generated user-agent strings".[^hellman] A figure of 308 spoofed `GPTBot` requests out of 547 in earlier notes has no source (source not found; see [ip-ranges-and-reverse-dns.md](ip-ranges-and-reverse-dns.md)).[^gptbot-308]

Identity splits into three questions, plus a fourth that nobody has an answer for:

| Question | Example | Solutions | State |
|----------|---------|-----------|-------|
| Is this request from the operator it claims? | "This really is OpenAI's crawler" | [Web Bot Auth](web-bot-auth.md), [IP ranges and reverse DNS](ip-ranges-and-reverse-dns.md) (weak), [registries](bot-registries.md) | IETF draft, running at two big CDNs (checked by Cloudflare, AWS WAF and Akamai)[^cf-signed-agents][^aws-waf][^akamai] |
| What is this client allowed to do, here, now? | "Train on dataset X for academic research until 31 Dec" | Not in this family: [access passes](../access-passes/README.md) | Final RFCs; RSL v1.0 |
| Who answers for it if it goes wrong? | "Researcher ORCID 0000-…, at university ROR …" | [Organisation credentials](organisation-credentials.md) | People: in production.[^edugain] Machines: missing |
| Did a human ask for this fetch, just now? | An assistant opens one page | [User-driven agents](user-driven-agents.md) | No protocol answers it |

## Solutions

| Solution | Problems | Highest step reached | Where it is used |
|----------|----------|----------------------|------------------|
| [Web Bot Auth](web-bot-auth.md) | [Knowing who is there](../../../problems.md#knowing-who-is-there) | Followed by bots (signed by some operators; not by the big training crawlers as far as was found) | Cloudflare, AWS WAF and Akamai check it.[^cf-signed-agents][^aws-waf][^akamai] Google-Agent signs a subset.[^google-wba] ChatGPT agent is listed by Cloudflare as a signed agent.[^cf-signed-agents] |
| [IP ranges and reverse DNS](ip-ranges-and-reverse-dns.md) | Knowing who is there | Used by hosts | Operators publish ranges. Google still tells hosts to verify Googlebot this way.[^google-wba] |
| [Bot registries](bot-registries.md) | Knowing who is there | Used by hosts | Known Agents,[^known-agents] Cloudflare verified-bots list[^cf-verified] |
| [Cloudflare verified bots](cloudflare-verified-bots.md) | Knowing who is there, [getting rules followed](../../../problems.md#getting-rules-followed) | Followed by bots (they say so; used by hosts as a vendor feature) | Cloudflare customers |
| [User-driven agents](user-driven-agents.md) | Knowing who is there, [setting the rules](../../../problems.md#setting-the-rules) | Followed by bots (they say so, disputed; separate user agents) | Anthropic,[^anthropic-bots] OpenAI,[^openai-bots] Perplexity,[^perplexity-bots] Meta[^meta-crawlers] |
| [Organisation credentials](organisation-credentials.md) | Knowing who is there | Specified (building blocks); built for people only | Research and education federation, for people[^sram][^edugain] |

## Analysis

**What is the effect?** Signing is the only cryptographic check. It is final at the HTTP layer (RFC 9421),[^rfc9421] a draft at the protocol layer,[^ietf-httpsig] and checked at three big edge vendors (Cloudflare, AWS WAF, Akamai).[^cf-signed-agents][^aws-waf][^akamai] IP ranges and registries are what most hosts use today (source not found), and both are weak. The second point is a judgement based on anecdotal evidence, not a measurement.

**By choice or by default.** Signature checking at Cloudflare, AWS and Akamai is a CDN feature. Whether hosts switch it on was not stated.[^cf-signed-agents][^aws-waf][^akamai] Registries are run by companies,[^known-agents][^cf-verified] so "known good" is a vendor's call.

**Do bots take part?** A few operators sign some traffic: Google-Agent (a subset),[^google-wba] the ChatGPT agent, and platforms Cloudflare lists as signed agents.[^cf-signed-agents] Googlebot and GPTBot do not sign, as far as was found.[^google-wba][^openai-bots]

**Incentives.** Hosts want to count and limit per operator. Operators that act for many users have a reason to sign, because Cloudflare presents signing as the way to be told apart from scrapers.[^cf-signed-agents] Mass crawlers have no stated reason yet.

**What is missing.**

1. No standard ties "this signed request" to "this purpose" and "this accountable organisation" in one artefact.
2. No SRAM flow lets a researcher register a crawler or pipeline as a machine client. No AARC guideline on non-human identities was found (an unverified absence).[^aarc]
3. Nobody issues credentials for "research organisation" or "GPAI signatory". This is a judgement from the October 2026 survey, not a sourced finding.
4. No proof that "a human asked".[^privacy-pass] Operators disagree on whether user-driven agents must respect robots.txt.[^anthropic-bots][^openai-bots][^perplexity-bots][^meta-crawlers]
5. Known-bot registries are run by companies.[^known-agents][^cf-verified] There is no neutral community registry (an unverified absence).[^coar-registry]

### What each mechanism proves

| Mechanism | Proves | Does not prove | Centralisation risk |
|-----------|--------|----------------|---------------------|
| Web Bot Auth | Which operator signed this request | Behaviour, purpose, legal accountability | Medium to high (edges) |
| Cloudflare verified bots (signed agents included) | Operator or platform | Which end user, for platforms | High |
| IP ranges and reverse DNS | A loose link to an operator | Anything cryptographic | Low |
| Privacy Pass | An issuer vouched for something, unlinkably | Who the holder is | Low |
| OpenID Federation | A trust chain to a federation | n/a | Low |
| VC 2.0, OpenID4VCI and VP, Business Wallet | Organisation attributes, across borders | n/a (no issuers yet) | Low |
| SRAM, eduGAIN, ORCID, ROR | Human and institution | Anything about machines | Low |

The ratings are a judgement made for this research from the survey of 2026-10-06, not a sourced measure.

## Side notes on building blocks

**HTTP Message Signatures (RFC 9421).** The standard way to sign parts of an HTTP request: a `Signature-Input` header says what is covered, a `Signature` header carries the signature, and the key is found by key ID. [Web Bot Auth](web-bot-auth.md) is a profile of it for bots. Other uses of the same standard are outside this research. See RFC 9421.[^rfc9421]

## For the gateway

The gateway design is in [doc 09](../../../../gateway/09-target-architecture.md).

- **Keys, not logins** (principle P7). A bot proves who it is with a key published on its own domain. No institutional login is required, because bot operators often have none.
- **A signature alone does not make a bot checked in.** A new domain and key cost nothing. Checking in is a separate step.
- **Web Bot Auth is recommended in the report, not built** (P1 in the [direction tracker](../../../../gateway/direction.md)). A valid signature would let the edge count per operator, look the operator up in the directory snapshot, log the key ID and see a revoked key refused at the next poll ([doc 15](../../../../gateway/15-bot-groups-and-crawl-scale.md#what-a-signature-would-tell-the-edge)). Cloudflare, AWS WAF and Akamai check these signatures themselves.[^cf-signed-agents][^aws-waf][^akamai]
- **No organisation check in the PoC.** Registration proves a domain, not a legal entity.
- **User-driven agents have no lane in the PoC** (B11, P5, out of scope). One paragraph in the report.

Directions across families are compared in [directions](../../../../report/directions.md).

## Further reading

- [Know Your Agent (KYA) in 2026, stablecoininsider.org](https://stablecoininsider.org/know-your-agent-kya-in-2026/) and [2026 Know Your Agent, Tiger Research](https://reports.tiger-research.com/p/2026-know-your-agent-eng). Secondary.
- [Agent Trust Negotiation draft](https://datatracker.ietf.org/doc/html/draft-somoza-dmsc-atn-agent-trust-negotiation-00).

[^cf-perplexity]: [Perplexity is using stealth, undeclared crawlers to evade website no-crawl directives (Cloudflare, 4 August 2025)](https://blog.cloudflare.com/perplexity-is-using-stealth-undeclared-crawlers-to-evade-website-no-crawl-directives/). Primary. Checked 2026-10-22.
[^hellman]: [AI bots are destroying Open Access (Go To Hellman, 21 March 2025)](https://go-to-hellman.blogspot.com/2025/03/ai-bots-are-destroying-open-access.html?m=1). Secondary. Checked 2026-10-22.
[^gptbot-308]: Not found. Searched 2026-10-22. Recorded in [Published IP ranges and reverse DNS](ip-ranges-and-reverse-dns.md).
[^rfc9421]: [RFC 9421, HTTP Message Signatures](https://datatracker.ietf.org/doc/html/rfc9421). Primary. Checked 2026-10-02, not rechecked.
[^ietf-httpsig]: [draft-ietf-webbotauth-httpsig-protocol-00](https://datatracker.ietf.org/doc/draft-ietf-webbotauth-httpsig-protocol/00/). Primary. Checked 2026-10-22.
[^cf-signed-agents]: [The age of agents: cryptographically recognizing agent traffic (Cloudflare blog, 28 Aug 2025)](https://blog.cloudflare.com/signed-agents/). Primary. Checked 2026-10-22.
[^cf-verified]: [Verified bots (Cloudflare bot solutions docs)](https://developers.cloudflare.com/bots/concepts/bot/verified-bots/). Primary. Checked 2026-10-22.
[^aws-waf]: [AWS WAF announces Web Bot Auth support (AWS, 21 Nov 2025)](https://aws.amazon.com/about-aws/whats-new/2025/11/aws-waf-web-bot-auth-support). Primary. Checked 2026-10-06, not rechecked.
[^akamai]: [Redefine trust: web bot authentication (Akamai blog, 10 Nov 2025)](https://www.akamai.com/blog/security/2025/nov/redefine-trust-web-bot-authentication). Primary. Checked 2026-10-22.
[^google-wba]: [Web Bot Auth (Google)](https://developers.google.com/crawling/docs/crawlers-fetchers/web-bot-auth). Primary. Checked 2026-10-06, not rechecked.
[^openai-bots]: [OpenAI crawlers](https://developers.openai.com/api/docs/bots). Primary. Checked 2026-10-22.
[^anthropic-bots]: [Does Anthropic crawl data from the web (Anthropic)](https://support.claude.com/en/articles/8896518-does-anthropic-crawl-data-from-the-web-and-how-can-site-owners-block-the-crawler). Primary. Checked 2026-10-22.
[^perplexity-bots]: [Perplexity bots](https://docs.perplexity.ai/guides/bots). Primary. Checked 2026-10-22.
[^meta-crawlers]: [Meta web crawlers](https://developers.facebook.com/docs/sharing/webmasters/web-crawlers). Primary. Checked 2026-10-06, not rechecked.
[^known-agents]: [Known Agents (formerly Dark Visitors)](https://darkvisitors.com/). Primary. Checked 2026-10-02, not rechecked.
[^sram]: [APIs and tokens (SURF IAM knowledge base)](https://servicedesk.surf.nl/wiki/spaces/IAM/pages/74227815/APIs+and+tokens). Primary. Checked 2026-10-02, not rechecked.
[^edugain]: [eduGAIN report, 6 Oct 2025 (GÉANT mailing list)](https://lists.geant.org/sympa/arc/edugain-discuss/2025-10/msg00000/eduGAIN-report-20251006.pdf). Primary. Seen in search results 2026-10-22, not opened.
[^privacy-pass]: [RFC 9576, The Privacy Pass Architecture](https://www.rfc-editor.org/info/rfc9576/). Primary. Checked 2026-10-02, not rechecked.
[^aarc]: Not found. Searched 2026-10-02 in the [AARC guidelines index](https://aarc-community.org/guidelines/). Recorded in [Organisation credentials and research federation](organisation-credentials.md).
[^coar-registry]: Not found. Searched October 2026. Recorded in [Bot registries](bot-registries.md).
