---
summary: "Organisation credentials, from research federations or verifiable credentials, would let a host tie a bot to the organisation and person that answer for it."
control: needs-bots
effort: run-service
step: built
effect: untested
acts_on: [polite]
openness: {}
outcomes: [sector-front-door]
side_effects: low
---
# Organisation credentials and research federation

Family: [Bot verification](README.md) · Last checked: 2026-10-22
Also in: none yet

## What it is

Ways to say which organisation, and which person, answers for a bot. Two groups exist:

- **Research and education federation.** SRAM[^sram] and eduGAIN give logins and attributes for people at institutions. ORCID identifies the researcher and ROR[^ror-faq] identifies the institution. ORCID has used ROR for affiliations since 2021[^orcid-ror]. eduGAIN linked 82 federations with 6,194 identity providers and 3,852 service providers in October 2025 (GÉANT eduGAIN report, 6 Oct 2025[^edugain]). The live counters on edugain.org showed 84 federations and 6,577 identity providers in a search snippet with no date. The earlier text said about 80 and 4,500+. OpenID Federation 1.0[^openid-federation] offers signed trust chains. A trust anchor could vouch for machine clients the way eduGAIN vouches for identity providers (explainer[^connect2id-federation]).
- **Verifiable credentials.** A claim about an organisation, signed by an issuer, that a machine can check. The standards are W3C VC Data Model 2.0[^vc-data-model] (a Recommendation), OpenID4VCI 1.0 and OpenID4VP 1.0 (both described by the OpenID Foundation as Final specifications, per its [conformance announcement[^openid4vp-tests]) and HAIP 1.0[^openid4vc-haip], which the OpenID Foundation membership approved as a Final Specification after a vote scheduled for 9 to 23 Dec 2025. The earlier text called OpenID4VP a draft; that was out of date. The proposed EU Business Wallet[^business-wallet-proposal] (19 Nov 2025) would give organisations a wallet identity. It is not yet law. See also Biometric Update[^business-wallet-council] and the Yivi blog[^yivi-business-wallet].

Claims that matter legally and would ideally be checked by machine include: "this operator is a research organisation under DSM Art. 2(1)" and "this operator signed the GPAI Code of Practice". The law behind the first is in [context](../../../context/).

## Problems it addresses

- [Knowing who is there](../../../problems.md#knowing-who-is-there): who answers for a bot, not only which key signed.

## Adoption

| Step | State | Evidence |
|------|-------|----------|
| Specified | Yes, for the building blocks | VC 2.0, OpenID4VCI 1.0, OpenID4VP 1.0, HAIP 1.0, OpenID Federation 1.0 (above). OpenID4VP 1.0 is Final too. |
| Built | Yes for people. Not for machines. | SRAM offers an Organisation API (with unit-scoped tokens), user application tokens, SCIM tokens and PAM web-login tokens. These manage collaborations and log in to tools. None lets a researcher register a crawler or pipeline as a machine client under their own name. |
| Used by hosts | Not found for bots. For people, yes, in research and education (eduGAIN figures above). | Searched 2026-10-22. |
| Followed by bots | Not applicable. | Bot operators often have no institutional login. Whether they would want one: not found. |

## Effect

**Untested.** Not found for bots. Searched 2026-10-22.

Acts on: polite bots. A checked organisation lets a host tie a bot to an accountable party, but only a bot that holds a credential can be checked. Nobody issues credentials for a machine client today.

Openness: none. A credential only ties a bot to an accountable party. Any limit comes from the blocking rule that uses the credential.

## Incentives

- **Hosts:** a checked organisation lets a host tie a bot to an accountable party, and apply legal rules that depend on actor type.
- **Bot operators:** research organisations may already hold federated identities. Commercial labs have no SRAM login. What would make either side take part: not found.

## Limits and side effects

Nobody issues credentials for "research organisation" or "GPAI signatory". The practical route for now is institutional attributes from SRAM or eduGAIN plus ROR, with a check by a provider or admin. This is a judgement from the October 2026 survey, not a sourced finding.

The AARC Blueprint Architecture[^aarc-bpa] (2025 version) is the reference for research and education identity systems. The AARC TREE project ended in June 2026[^aarc-tree]. No AARC guideline on non-human identities was found in the guidelines index[^aarc]. This is an unverified absence. AARC and GÉANT contacts could confirm it.

Federated identity says which human and institution are involved. It says nothing about a machine client unless one is registered under them.

For wallet credentials, no issuers for this use were found. The Business Wallet is a proposal.

## Related

- Key-based proof of the operator, with no organisation check: [web-bot-auth.md](web-bot-auth.md).
- A signatory's promise to identify crawlers and respect robots.txt is a commitment, not a credential: [codes of conduct](../../rules-and-norms/codes-of-conduct/README.md).
- Tokens that carry an organisation or person as a claim: [access passes](../access-passes/README.md).
- Matching requester facts such as affiliation against data-use conditions: [use-condition-matching.md](../access-passes/use-condition-matching.md).

## Further reading

- [SURF Research Access Management, SURF IAM knowledge base](https://servicedesk.surf.nl/wiki/spaces/IAM/pages/74226073/SURF+Research+Access+Management) and [surf.nl](https://www.surf.nl/en/services/identity-access-management/surf-research-access-management).
- [AARC TREE project](https://aarc-community.org/aarc-tree-project/).
- [OpenID for Verifiable Credential Issuance (draft 14)](https://openid.net/specs/openid-4-verifiable-credential-issuance-1_0-14.html).
- [Research Organization Registry, Wikipedia](https://en.wikipedia.org/wiki/Research_Organization_Registry).
- GPAI Code of Practice: [code-of-practice.ai](https://code-of-practice.ai/), [introduction at artificialintelligenceact.eu](https://artificialintelligenceact.eu/introduction-to-code-of-practice/), [Stibbe](https://www.stibbe.com/publications-and-insights/eus-gpai-code-of-practice-the-worlds-first-guidance-for-general-purpose), [fourth signatory taskforce meeting](https://digital-strategy.ec.europa.eu/en/news/fourth-gpai-signatory-taskforce-meeting).

[^sram]: [APIs and tokens, SURF IAM knowledge base](https://servicedesk.surf.nl/wiki/spaces/IAM/pages/74227815/APIs+and+tokens). Primary. Checked 2026-10-02, not rechecked.
[^ror-faq]: [ROR FAQs](https://ror.org/about/faqs/). Primary. Checked 2026-10-02, not rechecked.
[^orcid-ror]: [Add ROR IDs to ORCID records](https://ror.readme.io/docs/orcid). Primary. Checked 2026-10-02, not rechecked.
[^edugain]: [eduGAIN report, 6 Oct 2025, GÉANT mailing list](https://lists.geant.org/sympa/arc/edugain-discuss/2025-10/msg00000/eduGAIN-report-20251006.pdf). Primary. Seen in search results 2026-10-22, not opened.
[^openid-federation]: [OpenID Federation 1.0, OpenID Foundation](https://openid.net/specs/openid-federation-1_0.html). Primary. Checked 2026-10-02, not rechecked.
[^connect2id-federation]: [OpenID Federation 1.0 and the trust chain explained, Connect2id](https://connect2id.com/learn/openid-federation). Secondary. Checked 2026-10-02, not rechecked.
[^vc-data-model]: [Verifiable Credentials Data Model v2.0, W3C](https://www.w3.org/TR/vc-data-model-2.0/). Primary. Checked 2026-10-02, not rechecked.
[^openid4vp-tests]: [OpenID4VP and OpenID4VCI conformance tests complete, OpenID Foundation](https://openid.net/openid4vp-and-openid4vci-conformance-tests-are-complete-and-open-for-self-certification/). Primary. Checked 2026-10-22 (via the HAIP page text).
[^openid4vc-haip]: [OpenID4VC HAIP 1.0 Final Specification approved, OpenID Foundation](https://openid.net/tag/haip/). Primary. Checked 2026-10-22.
[^business-wallet-proposal]: [EU Commission publishes proposal for Business Wallet, Identity Week](https://identityweek.net/eu-commission-publishes-proposal-for-business-wallet/). Secondary. Checked 2026-10-02, not rechecked.
[^business-wallet-council]: [EU Council advances business wallet framework, Biometric Update](https://www.biometricupdate.com/202606/eu-council-advances-business-wallet-framework-for-corporate-digital-identity). Secondary. Checked 2026-10-02, not rechecked.
[^yivi-business-wallet]: [The European Business Wallet, Yivi blog](https://yivi.app/en/blog/european-business-wallet/). Secondary. Checked 2026-10-02, not rechecked.
[^aarc-bpa]: [AARC Blueprint Architecture](https://aarc-project.eu/architecture/). Primary. Checked 2026-10-02, not rechecked.
[^aarc-tree]: [AARC TREE project concludes, GÉANT connect, 9 Jun 2026](https://connect.geant.org/2026/06/09/aarc-tree-project-concludes-ushering-new-chapter-for-aai-interoperability-in-research-and-education). Primary. Checked 2026-10-02, not rechecked.
[^aarc]: [AARC Guidelines index](https://aarc-community.org/guidelines/). Primary. Checked 2026-10-02, not rechecked.
