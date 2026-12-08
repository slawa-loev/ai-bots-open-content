---
summary: "Two ways to make large users cover the cost they cause: arXiv's bulk data in a bucket where the requester pays, and OpenAlex's API billed by use."
control: host
effort: change-config
step: used-by-hosts
effect: untested
acts_on: []
openness: {availability: adds, service: shifts}
outcomes: []
side_effects: medium
---
# Requester pays and metered access

Family: [Give-back schemes](README.md) · Last checked: 2026-10-22
Also in: [Bulk downloads](../../technical/bulk-downloads/README.md) (the free snapshots and S3 channels)

## What it is
Two ways to make large users cover the cost they cause.

- **arXiv, requester pays.** The bulk data sits in an S3 bucket where the requester pays[^arxiv-s3] Amazon for the transfer, which opens downloads to anyone "with predictable cost". Tools built on the full text must link back to arXiv for downloads.
- **OpenAlex, metered API.** The hosted API needs a key and has had usage-based billing since early 2026[^casrai-openalex]. Per its pricing page[^openalex-pricing] (updated 11 Aug 2026), every account gets a free budget of USD 1 a day, pay-as-you-go comes in USD 1 steps, and annual plans run from USD 5,000 (Member, USD 20 a day) to USD 20,000 and up (Partner). Member+ costs USD 10,000 a year, and a PDF sync add-on is sold. Members get a dashboard and a say. The CC0 snapshot[^openalex-snapshot] on S3 stays free, with no key. Money buys fresher, faster API access.

## Problems it addresses
- [Cost](../../../problems.md#cost).
- [Nothing comes back](../../../problems.md#nothing-comes-back).

## Adoption
| Step | State | Evidence |
|------|-------|----------|
| Specified | Yes: documented by each host | arXiv[^arxiv-s3], OpenAlex[^openalex-snapshot] |
| Built | Yes | Same |
| Used by hosts | Yes, by choice. arXiv and OpenAlex | Same |
| Followed by bots | Not found. Neither page mentions AI companies or says who pays | Same |

## Effect

**Untested.** We found no written source on whether it reduces cost.

Acts on: no group by behaviour. Both charge whoever takes the bulk data or uses the keyed API, and the page does not say which kind of bot that is.

Openness: adds availability and shifts service. The arXiv bucket makes the bulk data available in a second place. Whoever takes the bulk data or uses the keyed API pays, so the cost of the server's answers moves to the user. Rights stay as they are.

## Incentives
- **Hosts:** the cost moves to those who cause it, and open data stays free.
- **Bot operators:** fresher or faster access for money, or free data for those who wait.

## Limits and side effects
Metering the convenient API while keeping the open dump free is the pattern in both cases.

## Related
- [Wikimedia Enterprise](wikimedia-enterprise.md), [SCOSS and pooled funds](scoss-funds.md), [hosting a mirror](in-kind-mirrors.md).

## Further reading

[^arxiv-s3]: [bulk_data_s3 (arXiv info)](https://info.arxiv.org/help/bulk_data_s3.html). Primary. Checked 2026-10-22.
[^casrai-openalex]: [OpenAlex API Key Now Required: Usage-Based Pricing (CASRAI)](https://casrai.org/news/openalex-api-keys-mandatory-usage-based-pricing-2026). Secondary. Checked 2026-10-02, not rechecked.
[^openalex-pricing]: [OpenAlex pricing](https://help.openalex.org/hc/en-us/articles/24397762024087-Pricing). Primary. Checked 2026-10-22.
[^openalex-snapshot]: [Snapshot (OpenAlex help)](https://help.openalex.org/access/snapshot/). Primary. Checked 2026-10-02, not rechecked.
