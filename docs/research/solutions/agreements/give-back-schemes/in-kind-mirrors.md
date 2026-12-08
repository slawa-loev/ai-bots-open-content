---
summary: A user gives back bandwidth and hosting by running a mirror of the data, as volunteers do for the Wikimedia dumps.
control: needs-bots
effort: sign-contract
step: used-by-hosts
effect: untested
acts_on: [polite]
openness: {availability: adds}
outcomes: []
side_effects: low
---
# Hosting a mirror as give-back

Family: [Give-back schemes](README.md) · Last checked: 2026-10-22
Also in: [Bulk downloads](../../technical/bulk-downloads/README.md) (mirrors as a channel)

## What it is
A user gives back bandwidth and hosting in kind, by running a mirror of the data. The example in the sources is the list of Wikimedia dump mirrors[^wmf-dumps] (the old dumps.wikimedia.org address now redirects there). Mirrors are run by volunteers on independent servers, "similar to the GNU/Linux .iso mirror sites": Your.org, C3SL (Brazil), Umeå University, Scatter, Clarkson University, PDApps and one unnamed hoster. They need about 9 to 35 TB. The Internet Archive copy "seem[s] to be unmaintained".

## Problems it addresses
- [Cost](../../../problems.md#cost): the mirror carries load the host would carry.
- [Nothing comes back](../../../problems.md#nothing-comes-back).

## Adoption
| Step | State | Evidence |
|------|-------|----------|
| Specified | Informal: a list of mirrors | Wikimedia mirrors page[^wmf-dumps] |
| Built | Yes | Same |
| Used by hosts | Yes, by choice. Wikimedia. Others: Not found | Same |
| Followed by bots | Not found. No AI company is listed as a mirror operator | Same |

## Effect

**Untested.** Not found: some mirrors are stale (Clarkson: "may have stale data as of 2026-03-13", per the mirrors page[^wmf-dumps]).

Acts on: polite bots, if their operators choose to follow it. Here that means running a mirror. A mirror is a second copy of the data on independent servers, and the page does not report that it changes what any group of visitors does.

Openness: adds availability. A mirror makes the data available in a second place, on independent servers.

## Incentives
- **Hosts:** less download load on their own servers, and a copy that survives them.
- **Bot operators:** not addressed. The page asks for volunteers with resources, not for a payment in kind from AI users.

## Limits and side effects
The mirror must follow the host's rules on takedown and licence. 

## Related
- [Wikimedia Enterprise](wikimedia-enterprise.md).
- [Requester pays and metered access](requester-pays-and-metered-api.md).

[^wmf-dumps]: [Wikimedia dump mirrors](https://meta.wikimedia.org/wiki/Mirroring_Wikimedia_project_XML_dumps) (the old dumps.wikimedia.org address now redirects there). Mirrors are run by volunteers on independent servers, "similar to the GNU/Linux .iso mirror sites": Your.org, C3SL (Brazil), Umeå University, Scatter, Clarkson University, PDApps and one unnamed hoster. They need about 9 to 35 TB. The Internet Archive copy "seem[s] to be unmaintained". Primary. Checked 2026-10-22.
