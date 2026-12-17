"""Offline decisions for the paused, single-worker snapshot in RUNBOOK.md."""


def decide(job, now):
    """Return SEND for one safe submission, or HOLD for reconciliation."""
    state = job["state"]  # spool.status() hides the distinction between pending and retry.
    if state == "pending":
        return "SEND"
    if state != "retry":
        return "HOLD"

    first = job["first"]
    delay = job["delay"]
    if first is None or delay is None:
        return "HOLD"

    # Processing can occur at the delay bound. Protection ends at expiry.
    return "SEND" if now + delay < first + job["ttl"] else "HOLD"
