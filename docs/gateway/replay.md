# Replay of the gateway viewer

[Open the replay](replay/viewer.html)

The gateway viewer shows two bots fetching the same collection from a repository. One checks in at the DAB gateway and gets a token. The other behaves as AI crawlers do today. The viewer shows where each request goes, what comes back and what the provider is told.

Here the viewer runs without the stack. Its answers come from a recording of the PoC stack with demo keys. The recording covers every edge rule (allow, throttle, block), two collections, both user agents of the other bot, and runs with and without give-back. The collection `open-data` is mirrored by the bulk channel and `green-oa` is not. The bots fetch 8 files at most. Long text bodies are cut in the recording. Scenarios S1, S2, S3 and S6 and failure demo F2 from [10 · PoC path](10-poc-path.md) are in it.

Things to try:

- Allow, `open-data`: the checked-in bot gets its files from the SURF bulk copy with its token. The other bot asks the repository and is sent to the bulk copy (S1, S6).
- Throttle, `green-oa`: the other bot is told to slow down after a few requests (S3).
- Block, `green-oa`: the other bot is refused at the folder page, and the refusal points to the DAB directory (S3). With the browser user agent, the same bot gets through, and only the rate limit per address slows it down (F2).
- Give-back on `open-data`: the checked-in bot also commits to give something back (S2). `green-oa` has no give-back offers, so there the bot stops with that error.
- The Provider tab: the statement and the ledger as they stood at that point in the recording.

`just replay-record` makes a new recording (about 5 minutes, with `just up` and `just viewer` running). The live viewer is `just viewer`, at http://localhost:8095.
