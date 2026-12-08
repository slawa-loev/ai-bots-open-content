---
summary: "With Web Bot Auth a bot signs each HTTP request with a key whose public half the operator publishes, so that a site can check which operator sent the request."
control: needs-bots
effort: run-service
step: followed-by-bots
effect: untested
acts_on: [polite, disguised]
openness: {}
outcomes: []
side_effects: low
---
# Web Bot Auth (signed requests)

Family: [Bot verification](README.md) · Last checked: 2026-12-01
Also in: none yet

## What it is

A bot signs each HTTP request with a key. The site, or its CDN, fetches the matching public key and checks the signature. Then it can allow, limit or block. No prior agreement between site and operator is needed.

How it works:

1. The operator creates an Ed25519 key pair.
2. It publishes the public key as a JWKS at `https://operator.example/.well-known/http-message-signatures-directory`.
3. It signs each request with HTTP Message Signatures (RFC 9421)[^rfc9421] and adds three headers:

```http
Signature-Agent: "https://operator.example"
Signature-Input: sig1=("@method" "@authority" "@path");created=1759400000;expires=1759400300;keyid="poc-key-1"
Signature: sig1=:<base64 Ed25519 signature>:
```

4. The site checks the signature against the published key.

The IETF draft[^ietf-httpsig] says a signature must cover `@authority` (or `@target-uri`), `created` and `expires`. It recommends an expiry of at most 24 hours. Agents that want a narrower signature "SHOULD also cover" `@method` and `@path`. `Signature-Agent` can point to a key directory, a `jwks_uri` or a client ID metadata document.

## Problems it addresses

- [Knowing who is there](../../../problems.md#knowing-who-is-there): says which operator sent a request, so a spoofed user agent fails.

It does not address the other parts of that problem. See Limits.

## Adoption

| Step | State | Evidence |
|------|-------|----------|
| Specified | Yes, as an IETF draft on top of a final RFC | The IETF `webbotauth` working group charter was approved on 23 Oct 2025[^webbotauth-wg]. Its use cases name AI training crawlers and AI agents acting for users. The milestones for Apr and Aug 2026 were missed. The protocol was adopted as draft-ietf-webbotauth-httpsig-protocol-00[^ietf-httpsig] on 1 Sep 2026. Related drafts cover a key registry, use cases, an anonymous variant and hosted key directories. RFC 9421 itself is final. |
| Built | Yes | cloudflare/web-bot-auth[^cf-wba-repo] (TypeScript and Rust, Apache-2.0, not audited), Go libraries (WebDecoy/web-bot-auth[^webdecoy]) and pyauth/http-message-signatures[^pyauth-httpsig] (PyPI 2.0.1), as of 2026-10-03. |
| Used by hosts | Yes, by vendor default. By vendor feature, at three big edge vendors. No count of hosts that switched it on was found. It is a vendor default feature, not a host choice, as far as the vendors say. | Cloudflare (blog of 28 Aug 2025), AWS WAF (Nov 2025) and Akamai (blog of 10 Nov 2025) check signatures (see below). Fastly: not found. Vercel, Zuplo and EdgeOne also appear in search results, not opened. As of 2026-10-22. |
| Followed by bots | Yes, they say so, for a few operators and some of their traffic. The big training crawlers do not sign, as far as was found. | See "Who signs" below. No independent measurement of how much signed traffic exists was found. |

## Effect

**Untested.** No measurement of false accepts or rejects, or of spoofing against it, was found. Searched 2026-10-22.

Acts on: polite bots and bots that disguise themselves. A signing crawler proves it is the real one, so a host can tell it from an imitator. A key and a domain cost nothing, so a signature alone earns no trust, and it says who a bot is, not whether it behaves.

Openness: none. A signature only shows who a bot is. Any limit comes from the blocking rule that uses the identity.

### Who signs

- **Cloudflare** announced Web Bot Auth "in May" (the year is not stated; the 28 Aug 2025 blog implies 2025). The same blog separates **verified bots** (one operator, such as a search crawler) from **signed agents** (a platform many users act through). Its first signed agents were ChatGPT agent, Goose, Browserbase and Anchor Browser, plus Cloudflare's own Browser Rendering. Cloudflare's docs say that since 1 Jul 2026 signed agents are verified bots, marked "Intermediary" instead of "Direct" (see [cloudflare-verified-bots.md](cloudflare-verified-bots.md)). See the Cloudflare blog on signed agents[^cf-signed-agents] and the verified bots documentation[^cf-verified].
- **AWS WAF** added it on 21 Nov 2025[^aws-waf], in Bot Control rule group version 4.0 for CloudFront. Version 6.0 extends it to other resource types. A later AWS Security blog[^aws-waf-blog] (14 Jul 2026) explains it and says "since November 2025", so there is no date conflict. The Bot Control rule group[^aws-bot-control] labels traffic `awswaf:managed:aws:bot-control:bot:web_bot_auth:verified`, and likewise `invalid`, `expired` or `unknown_bot` ("Key ID not found in the key directory").
- **Akamai** says Web Bot Auth is "already supported by Akamai's bot & abuse solutions"[^akamai] (blog, 10 Nov 2025). It names no signers and says it is partnering with OpenAI and Amazon AgentCore. **Fastly:** no statement found.
- **Google:** "a subset of requests made by the Google-Agent are signed with Web Bot Auth"[^google-wba], as `https://agent.bot.goog` (page last updated 4 May 2026). Googlebot is not signed. Google says to verify it by reverse DNS and IP ranges (see [ip-ranges-and-reverse-dns.md](ip-ranges-and-reverse-dns.md)).
- **OpenAI:** the ChatGPT agent's cloud browser signs with `Signature-Agent: "https://chatgpt.com"`, with keys at `https://chatgpt.com/.well-known/http-message-signatures-directory`. OpenAI's help page on allowlisting[^openai-agent-allowlist] confirms this (checked 2026-12-01; [U38](../../../claims.md), [U44](../../../claims.md)). Cloudflare's blog also names ChatGPT agent as a signed agent. OpenAI's crawler page[^openai-bots] lists OAI-SearchBot, OAI-AdsBot, GPTBot and ChatGPT-User with IP-range files and says nothing about signing. No training crawler that signs was found.
- **Shopify** does not sign. It verifies signatures and gives signed bots higher rate limits (Shopify changelog, 7 May 2026[^shopify-wba]).

## Incentives

- **Hosts:** a CDN customer gets it as a feature. Counting and limiting per operator, not per address, needs no per-site agreement. Verification is drifting to a few edge vendors, which some find a cost (see Limits).
- **Bot operators:** signing lets a crawler prove it is the real one and get through bot defences that would otherwise block it. Cloudflare's blog presents it as a way for agents to be told apart from scrapers. The operators that sign today are mostly platforms and agents, not mass training crawlers. Why the others do not sign: not found.

## Limits and side effects

- It says **who**, not **whether they behave**. A signed bot can still ignore robots.txt.
- A key and a domain cost nothing, so a signature alone earns no trust.
- With platforms (intermediaries), the signature names the platform, not the end user.
- It carries no purpose. The draft[^ietf-httpsig] "does not authenticate human users" and "does not define authorization or delegation".
- It does not name the legal entity behind the key.
- Centralisation: verification sits mostly with a few edge vendors (see above). Remarks in the working group about this risk and about forced identification of anonymous users are unverified: the minutes were not opened: IETF 124 minutes[^webbotauth-ietf124]. The WG charter lists authenticating end users and bot reputation as out of scope.
- Both sides must implement it. No barrier to entry is documented yet, but the working group itself worries about one.

## Related

- Older checks that need no signing: [ip-ranges-and-reverse-dns.md](ip-ranges-and-reverse-dns.md), [bot-registries.md](bot-registries.md).
- Signing platforms and agents: [user-driven-agents.md](user-driven-agents.md).
- Tokens that say what a client may do, once it is known: [access passes](../access-passes/README.md).
- Using signatures to count and limit per operator: [blocking and throttling](../blocking-and-throttling/README.md).

## Further reading

- [Explaining Web Bot Auth, ppc.land](https://ppc.land/web-bot-auth/). Secondary.
- [webbotauth working group documents list](https://datatracker.ietf.org/wg/webbotauth/documents/).
- [WG Review: Web Bot Auth, IETF announce archive](https://www.mail-archive.com/ietf-announce@ietf.org/msg26040.html).
- [Web Bot Authentication BoF request](https://datatracker.ietf.org/doc/bofreq-nottingham-web-bot-authentication/).
- [Minutes IETF124: webbotauth](https://datatracker.ietf.org/doc/minutes-124-webbotauth-202511041930/).
- [igor-pavlenko/http-message-signatures-rfc9421-go](https://github.com/igor-pavlenko/http-message-signatures-rfc9421-go).

[^rfc9421]: [RFC 9421, HTTP Message Signatures](https://datatracker.ietf.org/doc/html/rfc9421). Primary. Checked 2026-10-02, not rechecked.
[^ietf-httpsig]: [draft-ietf-webbotauth-httpsig-protocol-00](https://datatracker.ietf.org/doc/draft-ietf-webbotauth-httpsig-protocol/00/). Primary. Checked 2026-10-22.
[^webbotauth-wg]: [Web Bot Auth (webbotauth), IETF Datatracker WG page](https://datatracker.ietf.org/wg/webbotauth/about/). Primary. Checked 2026-10-22.
[^cf-wba-repo]: [cloudflare/web-bot-auth](https://github.com/cloudflare/web-bot-auth). Primary. Checked 2026-10-03, not rechecked.
[^webdecoy]: [WebDecoy/web-bot-auth (Go)](https://pkg.go.dev/github.com/WebDecoy/web-bot-auth). Primary. Checked 2026-10-03, not rechecked.
[^pyauth-httpsig]: [pyauth/http-message-signatures](https://github.com/pyauth/http-message-signatures). Primary. Checked 2026-10-03, not rechecked.
[^cf-signed-agents]: [The age of agents: cryptographically recognizing agent traffic, Cloudflare blog](https://blog.cloudflare.com/signed-agents/). Primary. Checked 2026-10-22.
[^cf-verified]: [Verified bots, Cloudflare bot solutions docs](https://developers.cloudflare.com/bots/concepts/bot/verified-bots/). Primary. Checked 2026-10-02, not rechecked.
[^aws-waf]: [AWS WAF announces Web Bot Auth support, 21 Nov 2025](https://aws.amazon.com/about-aws/whats-new/2025/11/aws-waf-web-bot-auth-support). Primary. Checked 2026-10-06, not rechecked.
[^aws-waf-blog]: [Authenticate legitimate AI agent traffic with AWS WAF Bot Control, AWS Security blog, 14 Jul 2026](https://aws.amazon.com/blogs/security/authenticate-legitimate-ai-agent-traffic-with-aws-waf-bot-control/). Primary. Checked 2026-10-22.
[^aws-bot-control]: [AWS WAF Bot Control rule group](https://docs.aws.amazon.com/waf/latest/developerguide/aws-managed-rule-groups-bot.html). Primary. Checked 2026-10-06, not rechecked.
[^akamai]: [Redefine trust: web bot authentication, Akamai blog, 10 Nov 2025](https://www.akamai.com/blog/security/2025/nov/redefine-trust-web-bot-authentication). Primary. Checked 2026-10-22.
[^google-wba]: [Google, Web Bot Auth](https://developers.google.com/crawling/docs/crawlers-fetchers/web-bot-auth). Primary. Checked 2026-10-06, not rechecked.
[^openai-agent-allowlist]: [OpenAI, ChatGPT cloud browser allowlisting](https://help.openai.com/en/articles/11845367-chatgpt-works-cloud-browser-allowlisting). Primary. Checked 2026-12-01.
[^openai-bots]: [OpenAI crawlers](https://developers.openai.com/api/docs/bots). Primary. Checked 2026-10-22.
[^shopify-wba]: [Shopify changelog: bots and agents should identify themselves via Web Bot Auth, 7 May 2026](https://shopify.dev/changelog/posts/bots-and-agents-should-identify-themselves-via-web-bot-auth.md). Primary. Checked 2026-12-01.
[^webbotauth-ietf124]: [Minutes IETF124: webbotauth: Tue 19:30 (IETF Datatracker, 4 November 2025)](https://datatracker.ietf.org/doc/minutes-124-webbotauth-202511041930/). Primary. Checked 2026-12-02.
