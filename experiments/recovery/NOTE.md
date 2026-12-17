# One-pass printer recovery

**Do not drain the backlog.** The printer remembers durable IDs across
restarts only until their receipts expire. `spool.drain(dedup=True)` replays
every stored `retry` without checking expiry. `spool.status()` also hides
those rows by reporting them as `pending`.

Keep normal workers paused and start with an empty transport. Use each
row's **stored** state and call `decide(job, now)` once per row with the
same printer-clock snapshot time. Include all waiting and queueing through
printer processing in `delay`. Use `None` if there is no guaranteed bound.

| Stored state | Decision |
| --- | --- |
| `pending` | SEND even with unknown timing. The dispatcher commits a state change before calling the printer, so this ID has never been sent. |
| `uncertain` | HOLD. A legacy acceptance could have succeeded before the dispatcher saved the receipt. The durable endpoint cannot deduplicate that acceptance. |
| `retry` | SEND only if both `first` and `delay` are known and `now + delay < first + ttl`. Otherwise HOLD. |

For a durable retry, a crash before delivery and a crash after acceptance
but before saving the receipt can leave the same row. In the first case
one submission is safe. In the second, the earliest possible expiry is
`first + ttl`. Duplicates do not extend it. If even the latest processing
time precedes expiry, the printer must return the existing receipt.

For example, an ID accepted at second 100 with a TTL of 30 can be forgotten
at 130. At 125, a delay bound of 4 is safe. A bound of 5 allows processing
at 130 and a second acceptance. With no lower bound on acceptance or no
upper bound on processing, expiry is also possible. Every HOLD therefore
has a possible history in which replay duplicates a badge.

Have one recovery worker submit each SEND once, directly to the same
printer's durable endpoint with the original ID and payload. Quarantine
HOLD rows and any ambiguous submission results for manual reconciliation.
Do not retry automatically or rerun the snapshot after an interruption.

Run `python3 -m unittest -v` to check the policy offline.
