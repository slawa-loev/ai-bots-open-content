# Access passes

Category: [Technical](../README.md) · Last checked: 2026-10-06

## What this family does

It turns "here are the terms" into "here is your access": a pass that a client holds and a host can check. The pass can be a token a program presents, a signed agreement, or a download link after a person has asked. This family covers the pass. Who the holder is belongs to [bot verification](../bot-verification/README.md). The terms themselves belong to [usage signals](../usage-signals/README.md).

## Solutions

| Solution | Problems | Highest step reached | Where it is used |
|----------|----------|----------------------|------------------|
| [RSL licence server (OLP)](rsl-licence-server.md) | [Getting rules followed](../../../problems.md#getting-rules-followed), [knowing who is there](../../../problems.md#knowing-who-is-there) | Built (one alpha plugin)[^rsl-wp] | No host or bot use found[^olp-use] |
| [Dataspace connectors](dataspace-connectors.md) | Getting rules followed, [setting the rules](../../../problems.md#setting-the-rules) | Built | Sector programmes (Datenraum Kultur)[^datenraum] |
| [Gated requests](gated-requests.md) | Getting rules followed, knowing who is there | Used by hosts | Hugging Face,[^hf-gated] Zenodo,[^zenodo-access] Dataverse,[^dataverse-guides] CLARIN,[^clarin] ELRA,[^elra] LDC[^ldc] |
| [Use-condition matching](use-condition-matching.md) | Getting rules followed, setting the rules | Used by hosts | Genomics (GA4GH)[^duo] |

## Analysis

**What is the effect?** For people, yes: gated requests are everywhere,[^hf-gated][^zenodo-access][^dataverse-guides][^clarin] and genomics matches conditions by code.[^duo] For machines, almost nothing exists. None of the gated-request systems hands out machine tokens (a judgement from the survey, not a sourced finding). The one protocol built for crawlers, OLP, has one alpha server[^rsl-wp] and no known use by hosts or bots.[^olp-use] The dataspace protocols are built for business-to-business sharing, not crawlers (source not found).

**Choice or default.** Gated requests are chosen by each host. OLP at CDNs is a named partnership[^rsl-home] without documented enforcement.[^olp-use]

**Do bots follow it?** No AI crawler that calls an OLP `/token` endpoint was found. No AI company is named as reading RSL.[^olp-use]

**Incentives.** Hosts gain a gate they can check themselves. Bot operators have no stated reason yet to fetch a pass: no crawler page names one.[^operator-docs] Pay-first framing in RSL fits commercial media more than open content. This is a judgement, not a measurement.

**What is missing.**

1. A pass that carries identity as well as permission. The OLP token says what a holder may do, not who they are.[^rsl]
2. A machine route into the human request-and-review systems.
3. Matching of terms against requester facts for AI uses. DSP has no standard matcher (source not found), and DUO's codes come from genomics.[^duo]
4. Real use anywhere: no crawler is shown to use OLP,[^olp-use] and Dutch library repositories checked publish no `License:` line.[^nl-landscape]

**Gatekeeper risk.** Every collective or broker model can turn from an optional fast lane into a required gate. A licence server run by a collecting-society-like body is the clearest case. This is a judgement, not a sourced finding. The same risk applies to directions B and D in [directions](../../../../report/directions.md).

## Side notes on building blocks

These are standards that nobody adopts on their own. They are parts of the passes above.

| Standard | What it adds |
|----------|--------------|
| OAuth 2.0 `client_credentials` grant | A client gets a token without a browser.[^rfc6749] |
| RFC 9068, JWT access tokens | Tokens with readable, signed claims. A repository edge can check them without calling the issuer.[^rfc9068] |
| RFC 9396, Rich Authorization Requests | Structured `authorization_details` instead of flat scopes.[^rfc9396] |
| RFC 9449, DPoP | The token is bound to the client's key. A leaked token is useless elsewhere.[^rfc9449] |
| RFC 8707, Resource indicators | The token is valid for one named service.[^rfc8707] |
| RFC 8693, Token exchange | Swap a token for a narrower one. Fits a pipeline that spawns workers. Needs a call per hop.[^rfc8693] |
| RFC 7662, Token introspection | Ask the issuer whether a token is still valid. How a repository checks revocation.[^rfc7662] RSL's OLP uses the same idea.[^rsl] |

All are final RFCs. Their text is in the RFC Editor index; see RFC 6749 for `client_credentials`,[^rfc6749] RFC 7523 for `private_key_jwt`[^rfc7523] and RFC 7517 for JWKS.[^rfc7517]

**Newer agent work.**

- **MCP authorization** (spec 2026-07-28). Uses OAuth 2.1 with PKCE and requires issuer checks (RFC 9207). It deprecates Dynamic Client Registration in favour of **Client ID Metadata Documents (CIMD)**: the client ID is a URL where the client publishes its own metadata and keys.[^mcp-blog][^mcp-auth] The Web Bot Auth draft also lets `Signature-Agent` point to a client ID metadata document ([web-bot-auth.md](../bot-verification/web-bot-auth.md)).[^ietf-httpsig]
- **Attenuating agent tokens** (draft-niyikiza-oauth-attenuating-agent-tokens-00, Mar 2026). Each delegation hop can only narrow rights, and this can be checked offline. An early individual draft.[^niyikiza]
- **OpenID Foundation AIIMCG whitepaper** (Oct 2025). Guidance: use OAuth and MCP now, and treat agents as managed identities. **OIDC-A** is a community proposal, not an OpenID Foundation standard.[^oidf-whitepaper][^arxiv-aiimcg][^oidc-a]
- **GNAP** (RFC 9635, source not found) and **SPIFFE** are for workload identity and delegation.[^spire][^bex]
- **Agent payment protocols** (Google AP2, Mastercard Agent Pay, Visa TAP, OpenAI and Stripe ACP, ERC-8004). Not reusable as access passes. They show a pattern: prove an accountable agent first, then do the transaction.[^eco-agent-pay][^ap2][^visa-tap] Payment itself is in [paid access](../../agreements/paid-access/README.md).

## For the gateway

The gateway design is in [doc 09](../../../../gateway/09-target-architecture.md).

- **The licence server is the centre.** The gateway runs an OLP-compatible server, as the RSL spec allows for third parties. Client authentication is HTTP Basic with DPoP key binding, and tokens are JWTs with a published JWKS.
- **Tokens the edge can check alone.** The edge checks a token against cached keys, without a call to the gateway. One token has one audience for the whole network and is valid for hours (4 by default). It opens only its own provider's collections. Revocation is by polling a list.
- **A free, self-service lane always exists** (P1). Checking in is free and immediate, so the pass never turns into a paid gate.
- **No dataspace to run.** Dataspace connectors, gated requests and DUO-style matching belong to the restricted-data flow of today's DAB, which is out of scope for the bot gateway. The bot gateway uses a check-in with keys instead.
- **No lane for user-driven agents** (P5). An MCP server or API with OAuth is one paragraph in the report.

Directions across families are compared in [directions](../../../../report/directions.md).

## Further reading

- [Envoy ext_authz and oauth2-proxy discussion](https://github.com/oauth2-proxy/oauth2-proxy/issues/219), [Edge and Gateway AuthZ pattern reference](https://github.com/BrendanJamesLynskey/Edge_and_Gateway_AuthZ) and [Authenticating to backend services in Envoy via jwt-bearer and ExtAuthz](https://medium.com/@jaredhatfield/authenticating-to-backend-services-in-envoyproxy-via-oauth-2-0-jwt-bearer-flow-using-extauthz-20b701008001), on checking tokens at the edge.
- [Dataverse API tokens and authentication](https://guides.dataverse.org/en/latest/api/auth.html) and [external tools](https://guides.dataverse.org/en/latest/api/external-tools.html).
- [Brookings, Same gatekeepers, new tollbooths in the AI content licensing market](https://www.brookings.edu/articles/same-gatekeepers-new-tollbooths-in-the-ai-content-licensing-market/).

[^rfc9068]: [RFC 9068, JWT Profile for OAuth 2.0 Access Tokens](https://datatracker.ietf.org/doc/html/rfc9068). Primary. Checked 2026-10-02, not rechecked.
[^rfc9396]: [RFC 9396, OAuth 2.0 Rich Authorization Requests](https://datatracker.ietf.org/doc/html/rfc9396). Primary. Checked 2026-10-02, not rechecked.
[^rfc9449]: [RFC 9449, OAuth 2.0 Demonstrating Proof of Possession (DPoP)](https://datatracker.ietf.org/doc/html/rfc9449). Primary. Checked 2026-10-02, not rechecked.
[^rfc8707]: [RFC 8707, Resource Indicators for OAuth 2.0](https://www.rfc-editor.org/rfc/rfc8707). Primary. Checked 2026-10-02, not rechecked.
[^rfc8693]: [RFC 8693, OAuth 2.0 Token Exchange](https://datatracker.ietf.org/doc/html/rfc8693). Primary. Checked 2026-10-02, not rechecked.
[^rfc7662]: [RFC 7662, OAuth 2.0 Token Introspection](https://www.rfc-editor.org/rfc/rfc7662). Primary. Checked 2026-10-02, not rechecked.
[^rfc6749]: [RFC 6749, The OAuth 2.0 Authorization Framework](https://www.rfc-editor.org/rfc/rfc6749). Primary. Checked 2026-10-02, not rechecked.
[^rfc7523]: [RFC 7523, JWT Profile for OAuth 2.0 Client Authentication](https://www.rfc-editor.org/rfc/rfc7523). Primary. Checked 2026-10-02, not rechecked.
[^rfc7517]: [RFC 7517, JSON Web Key](https://www.rfc-editor.org/rfc/rfc7517). Primary. Checked 2026-10-02, not rechecked.
[^mcp-blog]: [The 2026-07-28 Specification, Model Context Protocol blog](https://blog.modelcontextprotocol.io/posts/2026-07-28/). Primary. Checked 2026-10-02, not rechecked.
[^mcp-auth]: [Understanding Authorization in MCP](https://modelcontextprotocol.io/docs/2026-07-28/tutorials/security/authorization). Primary. Checked 2026-10-02, not rechecked.
[^niyikiza]: [Attenuating Authorization Tokens for Agentic Delegation Chains](https://datatracker.ietf.org/doc/html/draft-niyikiza-oauth-attenuating-agent-tokens-00). Primary (individual draft). Checked 2026-10-02, not rechecked.
[^oidf-whitepaper]: [New whitepaper tackles AI agent identity challenges, OpenID Foundation](https://openid.net/new-whitepaper-tackles-ai-agent-identity-challenges/). Primary. Checked 2026-10-02, not rechecked.
[^arxiv-aiimcg]: [Identity Management for Agentic AI, arXiv](https://arxiv.org/abs/2510.25819). Study. Checked 2026-10-02, not rechecked.
[^oidc-a]: [OpenID Connect for Agents (OIDC-A) 1.0, community proposal](https://www.researchgate.net/publication/396049358_OpenID_Connect_for_Agents_OIDC-A_10_A_Standard_Extension_for_LLM-Based_Agent_Identity_and_Authorization). Secondary. Checked 2026-10-02, not rechecked.
[^spire]: [SPIRE Concepts, spiffe.io](https://spiffe.io/docs/latest/spire-about/spire-concepts/). Primary. Checked 2026-10-02, not rechecked.
[^bex]: [SPIFFE/SPIRE for AI Agents, bex.co](https://bex.co/blog/2026/07/10/spiffe-spire-ai-agent-workload-identity). Secondary. Checked 2026-10-02, not rechecked.
[^eco-agent-pay]: [Mastercard Agent Pay vs Visa Trusted Agent 2026, eco.com](https://eco.com/support/en/articles/15192003-mastercard-agent-pay-vs-visa-trusted-agent-2026-compared). Secondary. Checked 2026-10-02, not rechecked.
[^ap2]: [Agent Payments Protocol (AP2), paz.ai glossary](https://www.paz.ai/glossary/agent-payments-protocol-ap2). Secondary. Checked 2026-10-02, not rechecked.
[^visa-tap]: [Visa Trusted Agent Protocol (TAP), paz.ai glossary](https://www.paz.ai/glossary/visa-trusted-agent-protocol). Secondary. Checked 2026-10-02, not rechecked.
[^rsl]: [Really Simple Licensing (RSL) 1.0 Specification](https://rslstandard.org/rsl). Primary. Checked 2026-10-02, not rechecked.
[^rsl-home]: [rslstandard.org home page](https://rslstandard.org/). Primary. Checked 2026-10-22.
[^rsl-wp]: [rsl-wp, WordPress plugin with an OLP server](https://github.com/Jameswlepage/rsl-wp). Primary. Checked 2026-10-22.
[^olp-use]: Not found. Searched 2026-10-22. Recorded in [RSL licence server (OLP)](rsl-licence-server.md).
[^operator-docs]: Not found. Searched 2026-10-22. Recorded in [crawler operator policies](../../rules-and-norms/codes-of-conduct/crawler-operator-policies.md).
[^nl-landscape]: [The Netherlands: who hosts what, and which signals they send](../../../landscape/netherlands.md). Observation. Checked 2026-10-03, not rechecked.
[^datenraum]: [Datenraum Kultur (Fraunhofer FIT)](https://www.fit.fraunhofer.de/en/business-areas/human-centered-engineering-and-design/HCED_Research/datenraum-kultur.html). Primary. Checked 2026-10-02, not rechecked.
[^hf-gated]: [Gated datasets (Hugging Face docs)](https://huggingface.co/docs/hub/en/datasets-gated). Primary. Checked 2026-10-22.
[^zenodo-access]: [Access requests (Zenodo help docs)](https://help.zenodo.org/docs/share/access-requests/). Primary. Checked 2026-10-02, not rechecked.
[^dataverse-guides]: [Dataset + File Management (Dataverse.org guides)](https://guides.dataverse.org/en/latest/user/dataset-management.html). Primary. Checked 2026-10-02, not rechecked.
[^clarin]: [CLARIN Licensing Framework](https://www.clarin.eu/content/clarin-licensing-framework). Primary. Checked 2026-10-02, not rechecked.
[^elra]: [ELRA Catalogue search (licence facets)](https://catalog.elda.org/en-us/repository/search/). Primary. Checked 2026-10-02, not rechecked.
[^ldc]: [LDC announcements reposted on LINGUIST List](https://linguistlist.org/issues/37/1082/). Secondary (not LDC's own page).
[^duo]: [The Data Use Ontology to streamline responsible access to human biomedical datasets (PMC)](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC8591903/). Study. Checked 2026-10-02, not rechecked.
[^ietf-httpsig]: [draft-ietf-webbotauth-httpsig-protocol-00](https://datatracker.ietf.org/doc/draft-ietf-webbotauth-httpsig-protocol/00/). Primary. Checked 2026-10-22.
