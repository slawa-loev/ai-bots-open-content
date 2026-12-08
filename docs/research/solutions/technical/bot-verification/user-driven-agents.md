---
summary: "Some operators run separate user agents for fetches that a person asked for, so that a host can tell these fetches from mass crawls."
control: needs-bots
effort: add-header
step: followed-by-bots
effect: untested
acts_on: [polite]
openness: {}
outcomes: []
side_effects: low
---
# Telling user-driven agents from crawlers

Family: [Bot verification](README.md) · Last checked: 2026-10-22
Also in: none yet

## What it is

Some fetches happen because a person just asked: an assistant opens one page for one question. Others are mass crawls for training or indexing. The big operators now run separate user agents for the two, so a host can treat them differently. This file covers how far that split, and the signals around it, tell a host who is behind a request.

| Operator | Mass crawl | Fetch because a user asked | Robots.txt for the user fetch |
|----------|------------|----------------------------|-------------------------------|
| Anthropic | `ClaudeBot` | `Claude-User` | Its page says all its bots honour robots.txt, and does not single out `Claude-User` |
| OpenAI | `GPTBot` | `ChatGPT-User` | "Because these actions are initiated by a user, robots.txt rules may not apply", per OpenAI's bots page[^openai-bots] |
| Perplexity | `PerplexityBot` | `Perplexity-User` | "Generally ignores robots.txt rules" because a user requested the fetch, per its bots page[^perplexity-bots]. Also argues it is "an agent, not a bot"[^perplexity-reply] |
| Meta | `Meta-ExternalAgent` | `Meta-ExternalFetcher` | "May bypass robots.txt" for user-requested fetches, per Meta's crawler page[^meta-crawlers] |

The operator pages are Anthropic[^anthropic-bots], OpenAI[^openai-bots] and Perplexity[^perplexity-bots]. The robots.txt quotes for Anthropic, OpenAI and Perplexity were read on those pages on 2026-10-22. Neither OpenAI's nor Perplexity's bots page mentions Web Bot Auth signing.

**Agentic browsers** (ChatGPT Atlas, Perplexity Comet, Claude in Chrome, Gemini Agent Mode, Opera Neon and others) drive real browser sessions. They look like a person's browser. A claim that Cloudflare has a "Verified AI Agent" category covering 19 agents and 84% of such traffic is unverified. Cloudflare's signed agents blog[^cf-signed-agents] describes signed agents as a classification but gives no such count.

## Problems it addresses

- [Knowing who is there](../../../problems.md#knowing-who-is-there): separating a person's assistant from a training crawler.
- [Setting the rules](../../../problems.md#setting-the-rules): a host may want different rules for the two.

## Adoption

| Step | State | Evidence |
|------|-------|----------|
| Specified | No. Only operator documentation. Signed agents use [Web Bot Auth](web-bot-auth.md). | Operator pages above. |
| Built | Yes. Separate user agents exist at four operators. | Table above. |
| Used by hosts | Not found. No count of hosts that treat these agents differently from crawlers. | Searched 2026-10-22. Cloudflare lists intermediary agents as verified bots, see [cloudflare-verified-bots.md](cloudflare-verified-bots.md). |
| Followed by bots | Yes, they say so. Disputed: OpenAI, Perplexity and Meta say user-driven fetches may ignore robots.txt. Anthropic says its bots follow it. | Table above. Not measured independently. |

## Effect

**Untested.** No proof exists.

Acts on: polite bots. Four operators publish separate user agents for fetches made for a user, so a host can tell these agents from crawlers. No protocol proves that a human asked for a given fetch.

Openness: none. Separate user agents only let a repository tell these fetches from crawlers. Any limit comes from the blocking rule that uses the agent name.

## Incentives

- **Hosts:** one page per question is little load, but it adds up and lands on dynamic pages such as search (see [doc 15](../../../../gateway/15-bot-groups-and-crawl-scale.md), group D). A host may want to let these agents in and still stop the crawlers.
- **Bot operators:** an assistant that waits for a person wants speed, and treating the fetch as the user's own is convenient. That is why some operators say robots.txt does not apply. Their reasons beyond what they state: not found.

## Limits and side effects

No protocol proves that a human asked for this fetch, just now. Privacy Pass[^privacy-pass] (RFC 9576–9578, June 2024) can prove, without linking requests, that an issuer vouched for something. Nobody has built a "this user, this session, this fetch" proof on top of it.

The Cloudflare and Perplexity case (Aug 2025):

- Cloudflare said[^cf-perplexity] Perplexity used a disguised browser user agent after being blocked.
- Perplexity answered[^perplexity-reply] that most of that traffic came from Browserbase, a hosted browser service used by many customers.
- The press covered the dispute: The Register[^register-perplexity], TechCrunch[^techcrunch-perplexity].
- So even the parties did not agree who was behind the requests. This is the intermediary problem: a platform's signature names the platform, not the user behind it.

## Related

- Signing platforms and agents: [web-bot-auth.md](web-bot-auth.md) and [cloudflare-verified-bots.md](cloudflare-verified-bots.md) (Google-Agent, ChatGPT agent).
- OAuth and MCP as the route for agents that act for users: [access passes](../access-passes/README.md#side-notes-on-building-blocks).
- What operators say they honour: [usage signals](../usage-signals/README.md).

## Further reading

- [RFC 9577, Privacy Pass HTTP Authentication Scheme](https://www.rfc-editor.org/rfc/rfc9577.html) and [RFC 9578, Privacy Pass Issuance Protocols](https://www.rfc-editor.org/rfc/rfc9578.html).
- [Privacy Pass IETF working group](https://datatracker.ietf.org/wg/privacypass/).

[^openai-bots]: [OpenAI crawlers](https://developers.openai.com/api/docs/bots). Primary. Checked 2026-10-22.
[^perplexity-bots]: [Perplexity bots](https://docs.perplexity.ai/guides/bots). Primary. Checked 2026-10-22.
[^perplexity-reply]: [Agents or bots? Making sense of AI on the open web, Perplexity](https://hub-prod.perplexity.ai/hub/blog/agents-or-bots-making-sense-of-ai-on-the-open-web). Primary. Checked 2026-10-02, not rechecked.
[^meta-crawlers]: [Meta web crawlers](https://developers.facebook.com/docs/sharing/webmasters/web-crawlers). Primary. Checked 2026-10-06, not rechecked.
[^anthropic-bots]: [Anthropic, does Anthropic crawl data from the web](https://support.claude.com/en/articles/8896518-does-anthropic-crawl-data-from-the-web-and-how-can-site-owners-block-the-crawler). Primary. Checked 2026-10-22.
[^cf-signed-agents]: [The age of agents: cryptographically recognizing agent traffic, Cloudflare blog](https://blog.cloudflare.com/signed-agents/). Primary. Checked 2026-10-22.
[^privacy-pass]: [RFC 9576, The Privacy Pass Architecture](https://www.rfc-editor.org/info/rfc9576/). Primary. Checked 2026-10-02, not rechecked.
[^cf-perplexity]: [Perplexity is using stealth, undeclared crawlers to evade website no-crawl directives, Cloudflare blog, 4 Aug 2025](https://blog.cloudflare.com/perplexity-is-using-stealth-undeclared-crawlers-to-evade-website-no-crawl-directives/). Primary. Checked 2026-10-02, not rechecked.
[^register-perplexity]: [Perplexity vexed by Cloudflare's claims its bots are bad, The Register](https://www.theregister.com/2025/08/05/perplexity_vexed_by_cloudflares_claims/). Secondary. Checked 2026-10-02, not rechecked.
[^techcrunch-perplexity]: [Some people are defending Perplexity after Cloudflare named and shamed it, TechCrunch](https://techcrunch.com/2025/08/05/some-people-are-defending-perplexity-after-cloudflare-named-and-shamed-it). Secondary. Checked 2026-10-02, not rechecked.
