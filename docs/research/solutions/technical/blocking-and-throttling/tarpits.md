---
summary: "A tarpit serves suspected scrapers an endless maze of generated pages in place of the content."
control: host
effort: run-service
step: used-by-hosts
effect: untested
acts_on: [naive]
openness: {service: restricts}
outcomes: []
side_effects: medium
---
# Tarpits

Family: [Blocking and throttling](README.md) · Last checked: 2026-10-22

## What it is

A tarpit serves a scraper an endless maze of generated pages, so it wastes time and may collect junk. Nepenthes and Iocaine are two free tools. Cloudflare's AI Labyrinth[^cf-labyrinth] (19 March 2025) does the same inside its network: when it flags a crawler as unwanted, it serves hidden links to AI-generated decoy pages instead of blocking. It is opt-in with one dashboard toggle and available on all plans including Free. The hits also help fingerprint bad bots. A site owner points suspected scrapers at the maze, usually after spotting them by behaviour or because they ignore robots.txt.

## Problems it addresses

- [Load](../../../problems.md#load) (indirectly: the scraper's time goes to the maze instead of real pages)

## Adoption

| Step | State | Evidence |
|------|-------|----------|
| Specified | No | |
| Built | Yes: Nepenthes, Iocaine. Free. | Kowatek[^kowatek] |
| Used by hosts | Yes, by choice, by individual site owners; AI Labyrinth is opt-in for Cloudflare customers. Use at research repositories: Not found. | Kowatek, Cloudflare |
| Followed by bots | Not applicable | |

## Effect

**Untested.** The claim that it wastes scraper time and may poison data comes from tool descriptions. Cloudflare's launch post reports no measured results.[^kowatek]

Acts on: naive bots. A site owner points scrapers at the maze after spotting them by behaviour or because they ignore robots.txt.

Openness: restricts service. Scrapers spotted by their behaviour are sent into a maze instead of getting the content. Rights and availability stay as they are.

## Incentives

- **Hosts:** free, and it hits back at scrapers that ignore robots.txt. Open repositories have less reason to feed bots junk.
- **Bot operators:** the maze costs them time and may pollute training data. They have a reason to detect and avoid it.

## Limits and side effects

- **Collateral damage:** can trap Google Scholar or OpenAIRE harvesters (unverified: no source found).
- Risky for open repositories. Where used at all, it should sit behind bot scoring and apply narrowly.

## Related

- [Proof-of-work challenges](proof-of-work-challenges.md)
- [CDN bot management](cdn-bot-management.md): the scoring a tarpit would sit behind

## Further reading

None yet.

[^cf-labyrinth]: [Introducing AI Labyrinth (Cloudflare, 19 March 2025)](https://blog.cloudflare.com/ai-labyrinth/). Primary. Checked 2026-10-22.
[^kowatek]: [AI haters build tarpits to trap and trick AI scrapers (Kowatek)](https://blog.kowatek.com/2025/01/28/ai-haters-build-tarpits-to-trap-and-trick-ai-scrapers-that-ignore-robots-txt/). Secondary. Checked 2026-10-02, not rechecked.
