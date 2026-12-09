---
summary: "A set of protocols and open-source connectors with which two parties agree terms and then transfer data under a signed agreement that the provider checks."
control: needs-bots
effort: run-service
step: used-by-hosts
effect: untested
acts_on: [polite]
openness: {rights: restricts, service: restricts}
outcomes: []
side_effects: medium
---
# Dataspace connectors (Dataspace Protocol and EDC)

Family: [Access passes](README.md) · Last checked: 2026-10-22
Also in: none yet

## What it is

A way for two machines to agree terms and then move data. The **Dataspace Protocol (DSP)** 2025-1 (v1.0.0) is final at Eclipse and is a Draft International Standard at ISO as ISO/IEC DIS 26450[^iso-26450]. The DIS ballot ran from 4 Feb to 30 Apr 2026 (ISO page via search result; the outcome was not shown, and the ISO page itself answered HTTP 403 on 2026-10-22). Whether it moved to a final draft is unverified. It defines three steps:

1. **Catalogue.** The provider publishes offers wrapped in ODRL policies (DCAT).
2. **Contract negotiation.** A message state machine (offer, counter-offer, accept) produces a signed ODRL Agreement bound to both parties.
3. **Transfer.** A separate exchange sets up push or pull and refers to the agreement ID, so the provider can check it.

Identity is a separate component (Identity Hub, verifiable credentials). The open-source connector is the Eclipse Dataspace Components (EDC)[^eclipse-edc], Apache-2.0. See IDSA on the protocol[^idsa-dsp], the Eclipse newsroom[^eclipse-dsp] and the AWS architecture blog[^aws-edc].

### Datenraum Kultur

The closest running example of a sector broker over many small holders:

- German, government-funded, coordinated by Fraunhofer FIT with acatech.
- Built on EDC with extensions from sovity (`drkultur-edc`[^drkultur-edc]).
- Two roles: a **base connector** per provider, and a **broker** that offers one combined catalogue across all registered connectors.
- Terms in DCAT, ODRL and SKOS. See the Fraunhofer paper[^datenraum-publica] and Fraunhofer FIT page[^datenraum].

### Other European initiatives

These bundle several solutions and are described in more depth under [landscape](../../../landscape/). In short:

| Initiative | State in the survey (Oct 2026) |
|------------|--------------------------------|
| European Language Data Space[^lds] | Beta live since February 2025. The final version was due January 2026. Whether it shipped is unverified. Has published General Terms and Conditions. See the beta page[^lds]. |
| Cultural Heritage Data Space[^eu-heritage-dataspace] | Strategy 2025–2030. A Commission tender of about €30M (2026–2030). |
| EOSC Federation[^eosc] | Moving to production by end of 2026. A second wave of 14 candidate nodes. Nodes in Finland (LUMI) and France are building AI-training access. See EUDAT[^eosc-node]. |
| ALT-EDIC[^alt-edic] | EU consortium since February 2024 for language technology and LLM data. |
| Gaia-X, IDSA, Simpl, FIWARE, DSSC | Overlapping, in early consolidation (a judgement from the October 2026 survey). Simpl-Open is a EUR 41 million, three-year Commission contract awarded in Dec 2023 (Commission[^simpl-contract]). The end date "December 2026" is unverified. |

## Problems it addresses

- [Getting rules followed](../../../problems.md#getting-rules-followed): a signed agreement per transfer, checked by the provider.
- [Setting the rules](../../../problems.md#setting-the-rules): terms travel as ODRL policies.

It is built for business-to-business sharing, not for bots.

## Adoption

| Step | State | Evidence |
|------|-------|----------|
| Specified | Yes | DSP 2025-1 final at Eclipse (IDSA[^idsa-dsp]). ISO/IEC DIS 26450: enquiry ballot closed 30 Apr 2026, outcome not found (ISO[^iso-26450]). |
| Built | Yes | EDC[^eclipse-edc], Apache-2.0. Datenraum Kultur's `drkultur-edc`[^drkultur-edc]. |
| Used by hosts | Yes, by choice. In sector programmes, not in individual repositories | Datenraum Kultur. The statement that AI Factories and EOSC nodes are starting to use dataspaces to deliver training data is unverified; the EUDAT item in References mentions AI-training access at EOSC nodes. By sector programme choice, not vendor default. |
| Followed by bots | Not found. It is not built for AI crawlers, and no bot operator that runs a connector was found. | |

## Effect

**Untested.** Searched 2026-10-22.

Acts on: polite bots, if their operators choose to follow it. Two parties agree terms and the provider checks a signed agreement at transfer. Only a bot operator that runs a connector takes part, because the protocol is built for business-to-business sharing. It does not stop or change any other visitor to a repository.

Openness: restricts rights and service. Rights: the two parties agree terms for the data. Service: the provider checks a signed agreement before it transfers the data. Availability stays as it is.

## Incentives

- **Hosts:** a standard way to offer data to partners inside a programme.
- **Bot operators:** none stated. A crawler operator would need a connector and an identity wallet. Whether any AI developer has asked for this: not found.

## Limits and side effects

- **Heavy.** EDC is a multi-component Java stack for business-to-business sharing. Thousands of small, mostly open repositories are unlikely to run it. This is a judgement, not a sourced finding.
- **Matching is unsolved everywhere.** DSP gives no standard way to match a provider's ODRL policy against a consumer's request. Real deployments write their own matching code. See [use-condition-matching.md](use-condition-matching.md).
- **Enforcement stops at the connector.** Usage-control and clearing-house tools enforce only among cooperating, instrumented connectors. See [after the download](../after-the-download/README.md).
- **Too many federations.** EOSC, LDS, ALT-EDIC, Gaia-X, IDSA, Simpl, DSSC and CLARIN all move at once.
- **Standards that raise the bar.** Identity and dataspace standards can shut out small repositories, independent researchers and small AI developers who cannot afford compliance.

## Related

- OLP is the lighter way to turn terms into a token: [rsl-licence-server.md](rsl-licence-server.md).
- The request-and-review flows dataspaces replace with machine negotiation: [gated-requests.md](gated-requests.md).
- The EU Data Governance Act route for brokers: [context](../../../context/).

## Further reading

- [Explore the data space, dataspace-culturalheritage.eu](https://www.dataspace-culturalheritage.eu/en/data-space).
- [Alliance for Language Technologies EDIC, ILSP](https://www.ilsp.gr/en/projects/altedic4eu-en/).
- [The new European language data space, datos.gob.es](https://datos.gob.es/en/blog/new-european-language-data-space-now-available-its-operational-beta-version).
- [First 14 EOSC nodes launch, completeaitraining.com](https://completeaitraining.com/news/first-14-eosc-nodes-launch-opening-a-unified-cross-border/).
- [Data spaces and self-sovereign identity: Ecosystem landscape, PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC13224136/).
- [ODRL Profile: Data Spaces, W3C](https://w3c.github.io/odrl/profile-dataspaces/).

[^iso-26450]: [ISO/IEC DIS 26450, Eclipse Dataspace Protocol (DSP)](https://www.iso.org/standard/93502.html). Primary. Checked 2026-10-22 (search result only; page blocked automated access).
[^eclipse-edc]: [eclipse-edc GitHub organization](https://github.com/eclipse-edc). Primary. Checked 2026-10-02, not rechecked.
[^idsa-dsp]: [The Dataspace Protocol: Ready, tested, and almost official, IDSA](https://internationaldataspaces.org/the-dataspace-protocol-ready-tested-and-almost-official/). Primary. Checked 2026-10-02, not rechecked.
[^eclipse-dsp]: [The Eclipse Dataspace Protocol Is Pioneering Interoperability, Eclipse newsroom](https://newsroom.eclipse.org/eclipse-newsletter/2024/june/eclipse-dataspace-protocol-pioneering-interoperability-and). Primary. Checked 2026-10-02, not rechecked.
[^aws-edc]: [Eclipse Dataspace Components on AWS, AWS blog](https://aws.amazon.com/blogs/architecture/eclipse-dataspace-components-on-aws-data-sharing-fundamentals/). Secondary. Checked 2026-10-02, not rechecked.
[^drkultur-edc]: [drkultur-edc, GitHub](https://github.com/Fraunhofer-FIT-DSAI/drkultur-edc). Primary. Checked 2026-10-02, not rechecked.
[^datenraum-publica]: [The Culture Dataspace (Datenraum Kultur), Fraunhofer publica](https://publica.fraunhofer.de/bitstreams/ab79c3db-395f-4aff-ae60-3a2568574030/download). Primary. Checked 2026-10-02, not rechecked.
[^datenraum]: [Datenraum Kultur, Fraunhofer FIT](https://www.fit.fraunhofer.de/en/business-areas/human-centered-engineering-and-design/HCED_Research/datenraum-kultur.html). Primary. Checked 2026-10-02, not rechecked.
[^lds]: [European Language Data Space, About](https://language-data-space.ec.europa.eu/about_en) and [LDS Beta](https://language-data-space.ec.europa.eu/about/lds-beta_en). Primary. Checked 2026-10-02, not rechecked.
[^eu-heritage-dataspace]: [Common European data space for cultural heritage, Strategy 2025-2030](https://digital-strategy.ec.europa.eu/en/library/common-european-data-space-cultural-heritage-strategy-2025-2030). Primary. Checked 2026-10-02, not rechecked.
[^eosc]: [EOSC Federation, EOSC Association](https://eosc.eu/building-the-eosc-federation). Primary. Checked 2026-10-02, not rechecked.
[^eosc-node]: [The Tech Sovereignty Package and the 2026 EOSC EU Node Re-procurement, EUDAT](https://eudat.eu/news/the-tech-sovereignty-package-and-the-2026-eosc-eu-node-re-procurement). Primary. Checked 2026-10-02, not rechecked.
[^alt-edic]: [Alliance for Language Technologies, ALT-EDIC](https://www.alt-edic.eu/). Primary. Checked 2026-10-02, not rechecked.
[^simpl-contract]: [Commission awards EUR 41 million contract for Simpl](https://digital-strategy.ec.europa.eu/fr/news/commission-awards-eu41-million-contract-develop-infrastructure-common-european-data-spaces). Primary. Seen in search results 2026-10-22, not opened.
