# 11 · Open questions, risks and decisions

Date updated: 2026-12-01
Stack layers: all
Answers: collects open items from the [research folder](../research/README.md)

## Short version

- **The scope is the service bots get, and access is outside it.**
  - DAB governs the service bots get in front of freely available academic output ([09](09-target-architecture.md)). It does not decide whether bots may read.
  - Bots check in with keys. There is no institutional login, no provider review and no TRE.
  - A bot is checked in (it has a valid token) or not. Give-back is recorded in the ledger and in statements. It earns nothing technical.
  - The bulk channel is staged: one operator such as SURF first, an open mirror network only later if wanted.
  - Origins may block bots without a token, as long as registration is free.
  - Mirrorable items are redirected to the channel copy, and the channel serves single files without a token.
- **Seventeen decisions are live.** The [direction tracker](direction.md) explains why 26 became 17. Nine more are on hold (see the end of the decision tables).
- **Six decisions belong to the working group** and none to DAB (W1–W4, W6, W7):
  - the suggested edge rule for unknown bots
  - Art. 3 requesters and give-back
  - what counts as an opt-out
  - funding and governance for the bulk operator's role
  - the sector stance
  - the takedown line in the terms
- **Seven product decisions belong to the gateway team (G1–G7).** They are about key sources, tokens, terms format, the ledger, the bulk channel spec, settlement of give-back and key proof per request.
- **Four legal questions are live (L1–L4).** The biggest: may an operator such as SURF host free-to-read items (green open access, Taverne copies) on a repository's behalf, or only openly licensed items as an independent mirror? L4 asks for the legal basis of the takedown line.
- **Claims still to verify are listed in [research/claims.md](../research/claims.md)** (U1–U62, with a status per claim). None of the main recommendations depends on one of them alone.
- **The most useful next step is a traffic-split measurement at one real repository.**

## Decisions for the working group

| # | Decision | Options | Suggested default | Why it matters | Detail |
|---|----------|---------|-------------------|----------------|--------|
| W1 | Which edge rule should the sector suggest for unknown bots (no valid token)? Each origin still chooses its own. | (a) Allow; (b) throttle, with `Link` headers to DAB; (c) block declared bots, with `Link` headers to DAB | (b) as the default; (c) allowed where load is high | (c) is fair only while checking in is free and immediate (P1); (a) gives bots no reason to check in. With the redirect, mirrorable traffic goes to the channel under any rule. | [09](09-target-architecture.md) P1 |
| W2 | Do Art. 3 research organisations have to give back? | (a) No, they check in like everyone, voluntary contribution welcome; (b) yes, like everyone; (c) provider decides | (a) | Art. 7 makes contract terms against Art. 3 unenforceable; give-back may only buy service | [EU copyright and TDM](../research/context/eu-copyright-tdm.md) |
| W3 | What counts as a valid opt-out until the Commission list exists? | (a) Only machine-readable declarations (robots.txt, aipref, TDMRep, RSL, ODRL); (b) also licence prose and terms of use | (a), with prose shown as information | Case law points to machine-readable declarations; prose cannot be evaluated | [usage signals](../research/solutions/technical/usage-signals/README.md), [EU copyright and TDM](../research/context/eu-copyright-tdm.md), [case law](../research/context/case-law.md) |
| W4 | How is the operator's role funded and governed? A national operator such as SURF could run the gateway and the first bulk channel. | (a) the operator's budget; (b) give-back into a fund held by the operator; (c) fund held by a community body (SCOSS, COAR); plus requester-pays for the largest snapshots | (b) for a pilot, with public statements per provider | Decides who pays for bandwidth and storage, and whether the sector trusts the fund | [09](09-target-architecture.md), [12](12-content-scope-and-channel-network.md) |
| W6 | Does the sector take a position on LIBER/ICOLC vs. STM? | (a) Side with LIBER/ICOLC; (b) stay neutral and apply what the law makes binding | (b) for the gateway as software | Defaults in the terms registry encode a stance if nobody decides | [library positions](../research/solutions/rules-and-norms/sector-positions/library-positions.md), [publisher positions](../research/solutions/rules-and-norms/sector-positions/publisher-positions.md) |
| W7 | How does the terms file word takedowns? One line. | (a) One line: a checked-in bot removes an item from its copies, and leaves it out of future training and retrieval, once the takedown feed lists it; the working group words it and sets the period; (b) no line, the feed only | (a) | The feed already tells bots what was withdrawn. The line makes the expectation public. There is no gating and no confirmation. | [09](09-target-architecture.md#flow-7-terms-change-or-takedown) |

### On hold

These decisions are not live. Each existed in the earlier design and has no work attached now.

| # | What it was | Why it is on hold |
|---|-------------|-------------------|
| W5 | When, if ever, the bulk channel opens to other operators (stages 3 and 4) | Channel stages 3 and 4 are on hold. One operator runs the one channel. Revisit when a repository asks. |
| W8 | When a checked-in bot counts as established (after N days without revocation) | There are no levels any more, so the N-days clock falls away. |
| W9 | A suggested default exemption list for search engine crawlers | There are no rate classes to exempt from. Each repository sets its own rules, and the redirect touches only declared AI bots without a token. |
| W10 | Whether a verified organisation earns anything without give-back | There are no levels and no Partner level. Give-back earns nothing technical. |
| W11 | Which level gets the change feed | There are no levels. Any checked-in bot whose token covers the collection gets the change feed. |
| G8 | Collections as classes of terms, each item joining by its own licence | Per-item collections are on hold (P9). The report mentions per-item `Link rel="license"`. |
| G9 | Rate classes (Unknown, Known new, Established, Partner) | There are no rate classes. Rates live in the nginx edge config. |
| G10 | The channel stores records (metadata, abstract) for every item | Item records and landing pages are on hold (P10, P11) until the traffic-split measurement. |
| L5 | May the channel copy metadata and abstracts of every item? | It only matters if G10 comes back. |

Access for an agent (a user-driven agent acting for a person) is out of scope. The report gives it one paragraph.

**Settled on 2026-10-02:**

- **Scope.** All academic output: publications, datasets, and university and public library collections. The mirrorability limits in [12](12-content-scope-and-channel-network.md) apply.
- **Exclusive access is dropped.** The benefit is service.
- **Channels.** Bulk downloads and tokens at the origin edge are both used.
- **Give-back** is open and configurable per provider and collection. It is recorded, and it earns nothing technical.
- **One operator first.** A national operator such as SURF would run the first, central bulk channel for clearly open content. The protocol stays open; repository-run channels and an open mirror network are later, optional stages.
- **Blocking is allowed.** Origins may block bots without a token, because checking in is free, self-service and immediate (P1 in [09](09-target-architecture.md)). The suggested default (W1) is still open.

The direction since then is in the [direction tracker](direction.md), with reasons, commits and the ideas that were dropped.

## Decisions for the gateway team

| # | Decision | Suggested direction |
|---|----------|---------------------|
| G1 | Key source for bots | Accept a JWKS URL; prove the domain by fetching the key from it. The key a bot checks in with is the key its DPoP proofs use. A Web Bot Auth key directory is a possible second source, recommended in the report and not built. |
| G2 | Token format and binding | JWT shaped like an OLP License Token; one network-wide audience, so one token works at every edge and channel; a `collections` claim that lists `provider/collection` entries, so a token opens only its own provider's collections; lifetime in hours (4 by default); DPoP binding (`cnf.jkt`) on top of OLP's HTTP Basic client authentication. Needs an ADR. The first PoC used 5 minutes and an audience per provider. |
| G3 | Bot-facing terms format | RSL as the published format; ODRL only for import/export; aipref line in robots.txt |
| G4 | Ledger design | Central and append-only, with a hash chain and signed checkpoints from the pilot on |
| G5 | Bulk channel spec | Signed manifest (BagIt + signature), usage receipts, takedown feed, revocation list, a stable URL per item and file for the redirect, `rel="canonical"` back to the origin, 410 after a takedown. Written as an open spec for SURF first; signed receipts and a conformance test only when other operators join. |
| G6 | Settlement of give-back | Record only in the gateway; settle outside it (invoice, fund). Share out by checked receipts. |
| G7 | Key proof on each request | DPoP (RFC 9449) binds tokens to the bot's key at the edge and the channel. Web Bot Auth (RFC 9421 signatures) is a recommended way to sign crawl-time requests, so a crawler fleet could keep one key instead of one token per site ([15](15-bot-groups-and-crawl-scale.md)). It is not built. If it is added: require `@authority`, `@method` and `@path`, a short expiry, no nonce cache; test `pyauth/http-message-signatures`; write an ADR first. See [Web Bot Auth](../research/solutions/technical/bot-verification/web-bot-auth.md). |

G8–G10 are on hold (see above).

## Legal questions

| # | Question | Why it matters | Ask |
|---|----------|----------------|-----|
| L1 | May SURF host free-to-read items without a reuse licence (green open access, Taverne copies under Auteurswet Art. 25fa) on a repository's behalf, under a hosting agreement? | Decides whether stage 3b can take these items into the bulk channel, or whether they stay at the origin | SURF legal; a copyright lawyer; UKB |
| L2 | Does an independent SURF mirror of CC BY items meet the attribution duty if the snapshot carries the metadata and licence? | Decides the packaging of snapshots | SURF legal |
| L3 | Is blocking declared bots without a token compatible with funder open access and FAIR policies, given that registration is free? | Decides whether W1 option (c) is safe for publicly funded repositories | NWO / funders; the authors of a sector note |
| L4 | What is the legal basis for the takedown line on items that were validly CC BY when the bot copied them? | The licence cannot be withdrawn for copies already made; the line may only be a condition of the service. Decides how W7 is worded and what revoking a bot that ignores it means. | SURF legal; a copyright lawyer |

L5 (metadata and abstracts) is on hold. See also the legal questions in [open legal questions](../research/context/open-legal-questions.md).

## Risk register

| # | Risk | Likelihood | Impact | Mitigation | Where |
|---|------|-----------|--------|------------|-------|
| R1 | Blocking turns into a toll: registration gets slow, conditional or paid | Medium | High | P1: checking in is free, self-service, immediate; W1 default (b); measure time to first token | [09](09-target-architecture.md) |
| R2 | "The gateway enforces no training" appears in a policy text | High | High | Gated/declared labels in every presentation | [after the download](../research/solutions/technical/after-the-download/README.md) |
| R3 | Bots do not check in | Medium | High | Redirect mirrorable traffic to the channel anyway; make cooperating cheap (one token, hours of validity, a generous rate at the edge); `Link` headers in every 429/403; origins may block declared bots | [09](09-target-architecture.md) |
| R4 | Repositories do not add the robots.txt line or edge rule | Medium | High | One-line robots.txt change first; edge kit small; start with one repository | [10](10-poc-path.md) |
| R5 | SURF's bulk channel carries what it may not | Low | High | Mirrorable flag with default "no"; only flagged items at stage 2; L1 answered before hosting on behalf | [12](12-content-scope-and-channel-network.md) |
| R6 | Usage reports are wrong or dishonest | Low at stage 2 (one operator); Medium at stage 4 | Medium | Stage 2: DAB checks SURF's reports against tokens. Stage 4: signed receipts, cross-checks, removal from the directory. | [12](12-content-scope-and-channel-network.md) |
| R7 | Takedowns are not applied to every copy in time | Low at stage 2 (one copy); Medium at stage 4 | High | Takedown feed from origin to SURF with an agreed delay; stage 4 adds a maximum lag in the charter. Copies held by bots: see R18 | [12](12-content-scope-and-channel-network.md) |
| R8 | Give-back seen as a toll on open content | Medium | High | Checking in stays free; give-back is recorded and earns nothing technical; W2 default | [09](09-target-architecture.md) |
| R9 | Licence-derived terms read as consent | Medium | High | "Derived" label, provider confirmation, "unknown" when unclear | [licence information](../research/solutions/technical/licence-information/README.md) |
| R10 | Standards move (RSL, aipref, Web Bot Auth, CC Signals, Commission list) | High | Medium | Pluggable readers and writers; final RFCs for the core | [usage signals](../research/solutions/technical/usage-signals/README.md) |
| R11 | Logs create GDPR and retention duties | Medium | Medium | Log operators and do not log people; legal review | [personal data](../research/context/personal-data.md) |
| R12 | Bad actors ignore all of it | High | Medium | Expected. The goal is to make good behaviour cheap and bad behaviour easier to spot. | [blocking and throttling](../research/solutions/technical/blocking-and-throttling/README.md) |
| R15 | SURF becomes a single point of failure, cost and control | Medium | Medium | Directory falls back to the origin; give-back and requester-pays cover costs; open spec so stage 3 and 4 need no redesign | [09](09-target-architecture.md) |
| R16 | Blocking affects only honest bots; disguised bots keep the load up | High | Medium | Expected; origins keep their usual defences; measure the share of load from declared bots before and after | [09](09-target-architecture.md), [blocking and throttling](../research/solutions/technical/blocking-and-throttling/README.md) |
| R17 | Throwaway identities: a revoked bot checks in again under a new domain | High | Medium | Expected. Revoking costs the bot little, so it should not be relied on alone; the edge limits per address and, as advice, per network ([edge/README.md](https://github.com/slawa-loev/ai-bots-open-content/blob/main/edge/README.md)); the redirect and the channel carry the volume | [09](09-target-architecture.md), [bot verification](../research/solutions/technical/bot-verification/README.md) |
| R18 | The takedown line is only a promise: bots keep copies or train on them | High | Medium | Say so: the line is declared and is not gated; the takedown feed and 410 on the channel do what can be done; L4 | [09](09-target-architecture.md), [after the download](../research/solutions/technical/after-the-download/README.md) |
| R19 | The redirect hurts search ranking or citations of the repository | Low | Medium | Redirect only declared AI bots without a token; browsers and bots with a token are not redirected; `rel="canonical"` from the channel back to the origin | [09](09-target-architecture.md#how-a-bot-meets-dab-robotstxt-and-the-edge) |

Likelihood and impact are the authors' judgements; none has been measured. R13 and R14 were dropped; the other numbers are unchanged.

## Assumptions

- DAB's MVP scope does not change because of this project. The gateway is a sibling service.
- The scope settled on 2026-10-02 stays. It covers open academic output and bots without institutional login. There is no review or TRE and no exclusivity. Give-back is configurable. A national operator such as SURF would run the first bulk channel, with an open protocol. Blocking is allowed as long as registration is free.
- Nothing in this review is legal advice.

## Suggested next steps

1. **A traffic-split measurement at one real repository:** which bots cause the load, and how much the redirect and per-network limits can take off. Check the open claims in [research/claims.md](../research/claims.md) and ask L1–L4 on the way.

## Sources

The items above come from the other docs. Their source sections and the References sections in the [research folder](../research/README.md) list the sources.
