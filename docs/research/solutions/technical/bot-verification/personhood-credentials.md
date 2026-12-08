---
summary: "A personhood credential proves that a visitor is a person, so that a repository can admit people by credential and set limits per person instead of per IP address."
control: host
effort: run-service
step: specified
effect: untested
acts_on: [naive, disguised, people]
openness: {service: restricts}
outcomes: []
side_effects: high
---
# Personhood credentials

Family: [Bot verification](README.md) · Last checked: 2026-12-07
Also in: none yet

## What it is

A credential that proves "this is a person", the inverse of bot verification. A repository could admit people by credential and let bots in only through a separate lane, such as a token lane or a bulk route. The credential is the strongest step in a ladder of tests that tell people from bots: behaviour, [proof of work](../blocking-and-throttling/proof-of-work-challenges.md), CAPTCHA, a personal credential.

With a credential, a repository can set limits per person instead of per IP address. Limits per IP address are weak, because residential proxies spread one bot over thousands of addresses.

Candidates, as checked on 2026-12-07:

- **SURFconext** covers members of Dutch institutions only.
- **eduID** serves people without an institutional account. University guides from Erasmus, Wageningen and Leiden describe sign-up by email verification, which a bot can also do. We could not read the eduID site itself (it needs JavaScript; tried 2026-12-07), so this is not confirmed.
- **DigiD** may only be connected by an organisation with a public task set by law, and it covers Dutch residents only.[^logius-digid]
- **The Dutch EU digital identity wallet** has no launch date. The law it needs is still being prepared.[^nl-wallet]
- **The EU age-verification app** shows that an anonymous proof is possible: a site learns only that a threshold is met, by a zero-knowledge proof. It proves age, though, not personhood, and offers no other attribute.[^eu-age-verification]
- **Privacy Pass** tokens are unlinkable proofs that a client passed an attester's check. The standard warns that clients can share tokens, and that few attesters means centralisation.[^privacy-pass] Apple's tokens attest a device, not a person.[^cf-privacy-pass]
- **World ID** was found non-compliant with the GDPR by the Bavarian data protection authority, which ordered deletion. World appealed, and we found no outcome.[^world-bavaria]
- **Personhood credentials** as described by Adler et al. are a proposal, not a deployed system.[^adler-phc]

## Problems it addresses

- [Load](../../../problems.md#load): limits per person still work where limits per IP address fail.
- [Knowing who is there](../../../problems.md#knowing-who-is-there): it tells people from bots.

It does not close [gap 3](../../../gap-analysis.md#the-gaps) on its own, because research crawlers are machines. That would need SURF's identity services to register machine clients, which none of their token types does today.[^sram]

## Adoption

| Step | State | Evidence |
|------|-------|----------|
| Specified | Partly | Privacy Pass is a standard, but it attests a check such as a device, not a person.[^privacy-pass] Personhood credentials are a proposal.[^adler-phc] |
| Built | No fitting credential | None of the candidates above is at once held by every person, unavailable to bots, and free of a reading log. |
| Used by hosts | Not found | We found no library, repository or publisher using a personhood credential (searched 2026-12-07). |
| Followed by bots | Not applicable | Bots would use a separate lane. |

## Effect

**Untested.** No use was found, so there is no result to report.

Acts on naive and disguised bots, which cannot get a credential, and on people, who meet a step before they read.

Openness: restricts service. A repository that admits people by credential refuses bots that cannot get one, so its server answers fewer clients. Any further limit comes from the blocking rule that uses the check.

## Incentives

- **Repositories:** limits per person are much stronger than limits per IP address.
- **Bot operators:** a bot lane would be their only way in. We found nothing that would make them take it.

## Limits and side effects

- **No fitting credential exists today.** A strict gate is an option for 2028 at the earliest, if the wallets offer an anonymous "is a person" attribute. Until then the tests that tell people from bots are proof of work and CAPTCHAs.
- **A person's own agent carries the person's session** (see [user-driven agents](user-driven-agents.md)). The workable line is then limits per person, whether the person reads directly or through an agent, rather than people versus machines.
- **Discovery breaks** unless search engines are allow-listed, and that brings back [gatekeeping](../../../problems.md#gatekeeping) by Google.
- **An identifying credential creates reader logs**, a new [data protection](../../../problems.md#personal-data) question.
- **Open access.** The Budapest Open Access Initiative includes machine use and allows no "technical barriers other than those inseparable from gaining access to the internet itself".[^boai] Plan S's strongly recommended criteria for repositories want access barrier-free for the majority of users.[^plan-s-advice] A login for every reader conflicts with both. A login for heavy or bulk use does not, as long as most readers never meet it.

## Related

- Other tests that tell people from bots: [proof-of-work challenges](../blocking-and-throttling/proof-of-work-challenges.md).
- Who answers for a bot: [organisation credentials](organisation-credentials.md).
- Fetches a person starts through an agent: [user-driven agents](user-driven-agents.md).

[^logius-digid]: [Aansluiten op DigiD (Logius)](https://www.logius.nl/diensten/digid/aansluiten-op-digid). Primary. Checked 2026-12-07. First condition: "Publieke taak".
[^nl-wallet]: [ID wallet (NL Digital Government, updated 5 November 2026)](https://www.nldigitalgovernment.nl/overview/identity/id-wallet/). Primary. Checked 2026-12-07.
[^eu-age-verification]: [EU age verification blueprint](https://ageverification.dev/). Primary. Checked 2026-12-07.
[^privacy-pass]: [RFC 9576, The Privacy Pass Architecture](https://www.rfc-editor.org/info/rfc9576/). Primary. Checked 2026-12-07 (sections 5.2 and 7.1).
[^cf-privacy-pass]: [Privacy Pass: upgrading to the latest protocol version (Cloudflare)](https://blog.cloudflare.com/privacy-pass-standard). Primary. Checked 2026-12-07.
[^world-bavaria]: [World does not comply with GDPR, says German regulator (Biometric Update, 19 December 2024)](https://www.biometricupdate.com/202412/world-does-not-comply-with-gdpr-says-german-regulator). Secondary. Checked 2026-12-07. No outcome of the appeal found.
[^adler-phc]: [Personhood credentials (Adler et al., arXiv:2408.07892)](https://arxiv.org/abs/2408.07892). Study. Checked 2026-12-07.
[^sram]: [APIs and tokens, SURF IAM knowledge base](https://servicedesk.surf.nl/wiki/spaces/IAM/pages/74227815/APIs+and+tokens). Primary. Checked 2026-10-22. None of the token types listed registers a machine client.
[^boai]: [Read the Budapest Open Access Initiative](https://www.budapestopenaccessinitiative.org/read/). Primary. Checked 2026-12-07.
[^plan-s-advice]: [Plan S practical advice (cOAlition S)](https://www.coalition-s.org/plan-s-practical-advice/). Primary. Checked 2026-12-07. Row "Open API" under "Strongly recommended additional criteria".
