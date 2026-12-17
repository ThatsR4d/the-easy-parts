The snapshot includes only unresolved jobs from one dedicated DiskCache dispatcher. Use the **stored** state. We paused all workers and the transport is now empty. Exactly one recovery worker can submit one copy of each SEND directly to the same printer. It will not call drain. Quarantine HOLD rows for reconciliation. Never risk duplicate acceptance.

A job is a dict. The state key is "pending", "retry" or "uncertain", as stored in spool.py. IDs and payloads are immutable. Every "retry" was sent via the printer's durable ID endpoint or crashed before it got there. Every "uncertain" used the legacy endpoint with no such protection. No other sender can use these IDs. No previous decision can be queried. No automatic retries after this plan.

All times are integer seconds on the printer clock, with no clock error.
* now is the snapshot time, a nonnegative integer.
* job["first"] is the earliest possible acceptance time in this ID's history, inclusive, through now. None means no lower bound is available, even on old backups.
* job["ttl"] is a positive retention period. The durable endpoint stores the first acceptance and its receipt atomically. On acceptance at t the ID is protected for t <= time < t + ttl, even over a restart. Duplicate requests during that period return the receipt without extending protection. At expiry it may forget immediately.
* job["delay"] is the guaranteed upper bound in seconds from now through processing at the receiver, inclusive, allowing for queueing. Zero is valid. None means unbounded.

The snapshot obeys these types. A previous attempt might never have arrived. We need to handle either possibility.
