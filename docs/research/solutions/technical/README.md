# Technical solutions

Date updated: 2026-10-22

Things a host can publish, run or require on its own servers. Some work without any help from bots: blocking, throttling, proof-of-work, bulk downloads. Others only work if bots read and act on them: usage signals, licence information, access passes. That split matters more than any feature, see [gap-analysis.md](../../gap-analysis.md).

| Family | What it does | Needs bots to cooperate? |
|--------|--------------|--------------------------|
| [Usage signals](usage-signals/) | Say what bots may do with the content | Yes |
| [Licence information](licence-information/) | Say under which licence each item is | Yes |
| [Bot verification](bot-verification/) | Check that a bot is who it says it is | Partly: the bot must sign or crawl from known addresses |
| [Access passes](access-passes/) | Hand out a token after the bot accepts terms | Yes |
| [Blocking and throttling](blocking-and-throttling/) | Slow down, challenge or refuse bots | No |
| [Bulk downloads](bulk-downloads/) | Offer the whole collection in one go, so bots need not crawl | Yes: bots must choose the dump over crawling |
| [Measuring bot traffic](measuring-bot-traffic/) | Count bots apart from people | No |
| [After the download](after-the-download/) | Check or limit what happens to content once copied | Mostly yes |
