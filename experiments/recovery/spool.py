"""Durable badge jobs. Use a dedicated, trusted directory per printer.

Keep the directory (including completed jobs) for the lifetime of the IDs.
Set dedup=True only if the printer atomically deduplicates even concurrent
requests and retains receipts across restarts.
"""

import json
import sys

from diskcache import Cache


def _open(path):
    # Keep even large records inside the SQLite commit, with no file spill.
    return Cache(
        path,
        eviction_policy="none",
        sqlite_synchronous=2,  # FULL
        disk_min_file_size=sys.maxsize,
    )


def _check_id(job_id):
    if type(job_id) not in (str, int):
        raise TypeError("job_id must be a string or integer")


def enqueue(path, job_id, payload):
    """Register an immutable JSON payload. Identical repeats are no-ops."""
    _check_id(job_id)
    body = json.dumps(payload, sort_keys=True, allow_nan=False, separators=(",", ":"))
    with _open(path) as jobs, jobs.transact():
        record = jobs.get(job_id)
        if record is None:
            jobs[job_id] = ("pending", body, None)
        elif record[1] != body:
            raise ValueError("job_id already registered with a different payload")


def status(path, job_id):
    """Return pending, uncertain or done. Unknown IDs raise KeyError.

    An uncertain job can still be in flight. Let active workers finish
    before reconciling the printer output by hand.
    """
    _check_id(job_id)
    with _open(path) as jobs:
        state, _, _ = jobs[job_id]
        return "pending" if state == "retry" else state


def drain(path, send, *, dedup):
    """Make one pass over queued jobs, raising the first send error afterwards.

    A legacy attempt is uncertain from before the call until receipt commit.
    Never retry it, even if a later caller changes dedup. A deduplicated
    attempt stays pending and can be replayed only in deduplicating mode.
    """
    if type(dedup) is not bool:
        raise TypeError("dedup must be a boolean")

    error = None
    with _open(path) as jobs:
        for job_id in jobs:
            with jobs.transact():
                state, body, _ = jobs[job_id]
                if state == "pending":
                    jobs[job_id] = ("retry" if dedup else "uncertain", body, None)
                elif state != "retry" or not dedup:
                    continue

            # No database lock across I/O. A crash or error leaves the
            # committed state intact, without needing a timeout or cleanup.
            try:
                receipt = send(job_id, json.loads(body))
                if not isinstance(receipt, str):
                    raise TypeError("send must return a receipt string")
            except Exception as exc:
                if error is None:
                    error = exc
                continue

            with jobs.transact():
                if jobs[job_id][0] != "done":
                    jobs[job_id] = ("done", body, receipt)
    if error is not None:
        raise error
