---
summary: "A request, review and download flow in which a person asks for restricted data and a download opens only after approval."
control: host
effort: change-config
step: used-by-hosts
effect: untested
acts_on: [people]
openness: {service: restricts}
outcomes: []
side_effects: medium
---
# Gated requests (request, review, download)

Family: [Access passes](README.md) · Last checked: 2026-10-22
Also in: none yet

## What it is

The usual way to get restricted or conditional research data today. A person asks, a human or a rule decides, and then a download link or a login opens up. Examples:

| System | How it works |
|--------|--------------|
| **Hugging Face gated datasets** | Auto-approve by default. Owners can switch to manual review, add custom form fields, get daily or real-time notifications, and grant access without a request. Users have asked for an approve and reject API (huggingface_hub issue #1535[^hf-access-api]). Access is granted per user, requests can be handled by API with a token, and authors can block a user at any time. Scripts download with a user token. See the gated datasets docs[^hf-gated] (read 2026-10-22). No count of gated repositories was found. |
| **ODISSEI Portal broker** | A Dataverse-based Dutch portal that forwards access requests for restricted data to the right provider, across many providers. See the ODISSEI Portal paper[^odissei-portal]. Whether it is open source is unverified. |
| **Zenodo access requests** | The owner reviews requests for restricted files. No policy matching. See the Zenodo help[^zenodo-access]. |
| **Dataverse guestbooks** | Let a collection ask downloaders for details, to "track who is using your data and for what purposes" (Dataverse user guide[^dataverse-guides]). Which fields it collects, and whether it blocks the download, is unverified: the page defers to the collection management guide. |
| **CLARIN, ELRA/ELDA, LDC** | Federated login proves affiliation. A licence tier decides what you may download. CLARIN's tiers are PUB, ACA and RES, and RES often needs a signed agreement. See the CLARIN Licensing Framework[^clarin], the CLARIN licence categories[^kielipankki], the CLARIN identity provider[^clarin-idp] and the ELRA catalogue[^elra]. LDC: non-members can generally license data, often for a fee, and a commercial licence needs membership, per LDC announcements reposted on LINGUIST List[^ldc] (secondary; not LDC's own page). |
| **BigScience ROOTS** | The full corpus is open only to members of a Hugging Face organisation you apply to join. See the ROOTS paper[^roots]. |
| **Kaggle competition rules** | Click-through only, the lowest level. Unverified: no Kaggle page was checked. |

CLARIAH-NL, the Dutch part of CLARIN, uses the same SURFconext and SRAM login rails as other Dutch research services (CLARIAH-NL[^clariah-nl]). The page was not rechecked for the SURFconext and SRAM detail, which is unverified.

## Problems it addresses

- [Getting rules followed](../../../problems.md#getting-rules-followed): a person is checked before the data moves.
- [Knowing who is there](../../../problems.md#knowing-who-is-there): affiliation or declared use is recorded.

## Adoption

| Step | State | Evidence |
|------|-------|----------|
| Specified | By platform, not as a shared standard | Each platform's documentation, above. |
| Built | Yes | All of the examples are in running use. |
| Used by hosts | Yes, by choice. Per dataset or collection. | Hugging Face, Zenodo, Dataverse, CLARIN, ELRA, LDC. |
| Followed by bots | Not applicable. These flows assume a human clicks "request". Hugging Face is used for AI data in practice. | |

## Effect

**Untested.** Searched 2026-10-22.

Acts on: people. A person fills in a form and waits for approval before the download opens.

Openness: restricts service. A person fills in a form and waits for approval, so the repository answers only after approval. Rights and availability stay as they are.

None of these hands out machine tokens. They all assume a human fills in a form. Approval opens a download for that person, not a credential a program can present.

## Incentives

- **Hosts:** control over who gets restricted data, with a record of who asked. Gating is normal even in open-science AI projects (BigScience ROOTS).
- **Bot operators:** a request form costs a person's time once per dataset. It does not fit a crawler that fetches from many hosts. Whether AI developers use these flows beyond Hugging Face: not found.

## Limits and side effects

- Human-only: no machine route, so nothing for a crawler.
- Review is slow and manual unless auto-approved. Hugging Face auto-approves by default.
- Guestbooks and click-throughs record a declaration. They do not check it.
- Zenodo has no policy matching: the owner decides case by case.

## Related

- Matching conditions against requester facts automatically: [use-condition-matching.md](use-condition-matching.md).
- A machine-readable token instead of a form: [rsl-licence-server.md](rsl-licence-server.md).
- Machine-to-machine negotiation: [dataspace-connectors.md](dataspace-connectors.md).
- Licence tiers as a label for terms: [licence information](../licence-information/README.md).
- Gating compute instead of files: [after the download](../after-the-download/README.md).

## Further reading

- [The ELRA License Wizard, ACL Anthology L16-1718](https://aclanthology.org/L16-1718/).
- [European Language Grid: An Overview, arXiv](https://arxiv.org/pdf/2003.13551) and [ELRA and LDC partner to implement ISLRN](http://www.elda.org/en/dissemination/press-releases/elra-and-ldc-partner-implement-islrn/).
- [Access to sensitive data in a secure virtual research environment, KB Lab](https://lab.kb.nl/news/access-sensitive-data-secure-virtual-research-environment).
- [Hugging Face Gated Datasets, datalicenses.org](https://datalicenses.org/initiatives/gated-datasets/). Secondary. Checked 2026-10-02, not rechecked.

[^hf-access-api]: [Manage access requests approval/rejection via API, huggingface_hub issue #1535](https://github.com/huggingface/huggingface_hub/issues/1535). Primary. Checked 2026-10-02, not rechecked.
[^hf-gated]: [Gated datasets, Hugging Face docs](https://huggingface.co/docs/hub/en/datasets-gated). Primary. Checked 2026-10-22.
[^odissei-portal]: [The ODISSEI Portal: A Metadata-Only Repository To Enhance Data Reuse, Zenodo](https://zenodo.org/records/15877211). Primary. Checked 2026-10-02, not rechecked.
[^zenodo-access]: [Access requests, Zenodo help docs](https://help.zenodo.org/docs/share/access-requests/). Primary. Checked 2026-10-02, not rechecked.
[^dataverse-guides]: [Dataset + File Management, Dataverse.org guides](https://guides.dataverse.org/en/latest/user/dataset-management.html). Primary. Checked 2026-10-02, not rechecked.
[^clarin]: [CLARIN Licensing Framework](https://www.clarin.eu/content/clarin-licensing-framework). Primary. Checked 2026-10-02, not rechecked.
[^kielipankki]: [CLARIN License Categories, Kielipankki](https://www.kielipankki.fi/support/clarin-lc/). Primary. Checked 2026-10-02, not rechecked.
[^clarin-idp]: [CLARIN Identity Provider](https://www.clarin.eu/content/clarin-identity-provider). Primary. Checked 2026-10-02, not rechecked.
[^elra]: [ELRA Catalogue search (licence facets)](https://catalog.elda.org/en-us/repository/search/). Primary. Checked 2026-10-02, not rechecked.
[^ldc]: [LDC announcements reposted on LINGUIST List](https://linguistlist.org/issues/37/1082/). Secondary (not LDC's own page).
[^roots]: [The BigScience ROOTS Corpus, arXiv](https://arxiv.org/pdf/2303.03915). Study. Checked 2026-10-02, not rechecked.
[^clariah-nl]: [CLARIAH-NL, Onderzoeksfaciliteiten](https://www.onderzoeksfaciliteiten.nl/en/facilities/clariah-nl). Primary. Checked 2026-10-02, not rechecked.
