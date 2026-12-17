"""Local deployment rehearsal using the synthetic appointments. See README.md."""
from __future__ import annotations

import argparse
from contextlib import closing, contextmanager
from dataclasses import dataclass
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
import sqlite3
import sys
import tempfile

HERE = Path(__file__).resolve().parent
DATA = HERE
RACE = HERE
MODES = ("global", "bridge", "scoped")


def read_json(path):
    return json.loads(path.read_text())


def fixture(folder):
    """Rebuild the recorded winning program in the original offline sandbox."""
    sys.path.insert(0, str(RACE))
    import cases
    import play

    play.verify("A")
    play.compile_lane(folder, "A")
    base, _ = cases.layered()
    payload = cases.wire(base)
    digest = read_json(RACE / "order.json")[0]
    assert sha256(payload).hexdigest() == digest["input"]
    raw, _ = play.call(folder, "solve", payload)
    assert sha256(raw.encode()).hexdigest() == digest["output"]
    assert cases.decision(base, raw)
    slots = dict(enumerate(map(int, raw.split())))
    moved = [i for i, s in slots.items() if i != s]
    assert len(slots) == 100_000 and len(moved) == 2_000
    repairs = read_json(DATA / "ties.json")
    assert len(repairs) == 21
    allowed = set(base[2])
    for row in repairs:
        changes = row["changes"]
        assert changes[0][0] == row["refused_by"]
        assert len({i for i, _, _ in changes}) == len(changes)
        assert sorted(o for _, o, _ in changes) == sorted(n for _, _, n in changes)
        assert all(slots[i] == o != n and (i, n) in allowed for i, o, n in changes)
        assert sum((i != n) - (i != o) for i, o, n in changes) == 0
    return slots, moved, repairs


@dataclass(frozen=True)
class View:
    schedule: int
    person: int
    slot: int
    revision: int
    confirmed: int


def view(db, who):
    row = db.execute(
        "SELECT h.revision, o.person, o.slot, o.revision, o.confirmed "
        "FROM head h CROSS JOIN offer o WHERE o.person=?", (who,)
    ).fetchone()
    return View(*row)


@contextmanager
def database(path, slots):
    with closing(sqlite3.connect(path, isolation_level=None)) as db:
        db.executescript("""
            PRAGMA journal_mode = WAL;
            CREATE TABLE head(revision INTEGER NOT NULL);
            INSERT INTO head VALUES(0);
            CREATE TABLE offer(
                person INTEGER PRIMARY KEY,
                slot INTEGER UNIQUE NOT NULL,
                revision INTEGER NOT NULL DEFAULT 0,
                confirmed INTEGER NOT NULL DEFAULT 0 CHECK(confirmed IN (0,1))
            );
            CREATE INDEX touched ON offer(person) WHERE revision<>0;
            CREATE TABLE seats(remaining INTEGER NOT NULL CHECK(remaining >= 0));
            INSERT INTO seats VALUES (1);
            BEGIN;
        """)
        db.executemany("INSERT INTO offer(person,slot) VALUES(?,?)", slots.items())
        db.execute("COMMIT")
        with closing(sqlite3.connect(path, isolation_level=None)) as other:
            yield db, other


class Stale(Exception):
    pass


class Injected(Exception):
    pass


def write(db, mode, seen, replacement=None, *, reserve=False, fail_at=None):
    """One commit. Caller holds the original proposal, not a refreshed token."""
    assert mode in MODES and seen
    assert len({s.person for s in seen}) == len(seen)
    assert all(s.schedule == seen[0].schedule and not s.confirmed for s in seen)
    db.execute("BEGIN IMMEDIATE")
    try:
        if mode == "global":
            # This writer relies entirely on a version that covers all changes.
            if db.execute("UPDATE head SET revision=revision+1 WHERE revision=?",
                          (seen[0].schedule,)).rowcount != 1:
                raise Stale
        elif mode == "bridge":
            # Old writers must still see *our* changes, including on rollback.
            db.execute("UPDATE head SET revision=revision+1")

        if reserve:
            if db.execute("UPDATE seats SET remaining=remaining-1 WHERE remaining>0").rowcount != 1:
                raise Stale
        guard = "" if mode == "global" else " AND slot=? AND revision=? AND confirmed=0"

        def params(s):
            return (s.person,) if mode == "global" else (s.person, s.slot, s.revision)

        if replacement is None:
            assert len(seen) == 1
            stmt = "UPDATE offer SET confirmed=1, revision=revision+1 WHERE person=?"
            if db.execute(stmt + guard, params(seen[0])).rowcount != 1:
                raise Stale
        else:
            # All slots are occupied. Remove the closed cycle, then put it
            # back in the new order. UNIQUE(slot) still holds at every insert.
            assert set(replacement) == {s.person for s in seen}
            assert sorted(replacement.values()) == sorted(s.slot for s in seen)
            rows = []
            for s in seen:
                cur = db.execute("DELETE FROM offer WHERE person=?" + guard +
                                 " RETURNING revision", params(s)).fetchone()
                if cur is None:
                    raise Stale
                rows.append((s.person, replacement[s.person], cur[0] + 1))
            for index, values in enumerate(rows, 1):
                db.execute("INSERT INTO offer(person,slot,revision) VALUES(?,?,?)", values)
                if index == fail_at:
                    raise Injected
        db.execute("COMMIT")
        return True
    except Stale:
        db.execute("ROLLBACK")
        return False
    except BaseException:
        db.execute("ROLLBACK")
        raise


def burst(db, slots, moved, mode, batch, retry):
    """All clients in a wave see the same schedule before any submits."""
    assert len(moved) % batch == 0
    db.executescript("""
        BEGIN;
        UPDATE head SET revision=0;
        UPDATE offer SET confirmed=0, revision=0 WHERE confirmed=1;
        COMMIT;
    """)
    stale = retries = 0
    for pos in range(0, len(moved), batch):
        snapshots = [view(db, p) for p in moved[pos:pos+batch]]
        assert len({s.schedule for s in snapshots}) == 1
        for s in snapshots:
            if not write(db, mode, [s]):
                stale += 1
                if retry:
                    now = view(db, s.person)
                    assert now.slot == s.slot and now.revision == s.revision
                    assert write(db, mode, [now])
                    retries += 1
    confirmed = dict(db.execute("SELECT person,slot FROM offer WHERE confirmed=1"))
    assert all(slots[p] == t for p, t in confirmed.items())
    assert len(confirmed) == len(moved) - stale + retries
    return dict(batch=batch, mode=mode, retry=retry, first_ok=len(moved)-stale,
                first_stale=stale, submissions=len(moved)+retries, final=len(confirmed))


def reset(db, slots):
    # Restore the previous history's writes, even when the next history
    # touches different people. Never clear a subset of a slot permutation.
    ids = [r[0] for r in db.execute("SELECT person FROM offer WHERE revision<>0")]
    db.execute("BEGIN")
    db.execute("UPDATE head SET revision=0")
    db.execute("UPDATE seats SET remaining=1")
    db.executemany("DELETE FROM offer WHERE person=?", [(p,) for p in ids])
    db.executemany("INSERT INTO offer(person,slot) VALUES(?,?)", [(p, slots[p]) for p in ids])
    db.execute("COMMIT")


def snapshot(db, ids):
    return tuple(view(db, p) for p in ids)


def race(connections, slots, ids, target, person, confirmer, publisher, order):
    a, p = connections
    reset(a, slots)
    acceptance = view(a, person)
    edits = snapshot(p, target)
    actions = dict(confirm=lambda: write(a, confirmer, [acceptance]),
                   publish=lambda: write(p, publisher, edits, target))
    ok = {}
    for action in order:
        before = snapshot(a, ids)
        ok[action] = actions[action]()
        if not ok[action]:
            assert before == snapshot(p, ids)
    assert ok[order[0]]
    state = snapshot(a, ids)
    assert len({s.slot for s in state}) == len(ids)
    assert all(s.slot == (target.get(s.person, slots[s.person]) if ok['publish']
                          else slots[s.person]) for s in state)
    # Independent oracle: compare the *receipt* for the displayed slot to the
    # final assignment. An optimistic UI message alone is never a receipt.
    final = view(a, person)
    lost = ok["confirm"] and (not final.confirmed or final.slot != acceptance.slot)
    if person not in target:
        assert not lost
    else:
        assert lost == (ok["confirm"] and ok["publish"])
    return ok, lost, acceptance.slot, final.slot


def sweep(connections, slots, moved, repairs, modes):
    counts = {}
    witness = None
    for confirmer, publisher in product(modes, repeat=2):
        tally = dict(overlap=0, lost=0, disjoint=0, unnecessary_rejections=0)
        for item in repairs:
            target = {i: new for i, _, new in item["changes"]}
            outsider = next(p for p in moved if p not in target)
            ids = [*target, outsider]
            for person in ids:
                if person == item["refused_by"]:
                    continue
                for order in [("confirm", "publish"), ("publish", "confirm")]:
                    ok, lost, old, new = race(connections, slots, ids, target, person,
                                              confirmer, publisher, order)
                    if person in target:
                        tally["overlap"] += 1
                        tally["lost"] += int(lost)
                    else:
                        tally["disjoint"] += 1
                        tally["unnecessary_rejections"] += int(not all(ok.values()))
                    if lost and witness is None:
                        witness = dict(confirmer=confirmer, publisher=publisher,
                                       order=order, person=person, accepted=old, final=new)
        counts[confirmer + "/" + publisher] = tally
    return dict(results=counts, witness=witness)


def extra_checks(connections, slots, moved, repairs):
    a, p = connections
    target = {i: n for i, _, n in repairs[0]["changes"]}
    who = repairs[0]["changes"][1][0]
    assert len(target) == 5
    for mode in MODES:
        for cut in range(1, len(target)+1):
            reset(a, slots)
            before = snapshot(a, target)
            try:
                write(p, mode, before, target, fail_at=cut)
            except Injected:
                pass
            else:
                raise AssertionError("injection skipped")
            assert snapshot(a, target) == before
            assert write(p, mode, before, target)

    # Global client holds an old page while the new-only release writes.
    # After draining new-only writers, a single bump invalidates that page.
    rollback = {}
    for invalidate in (False, True):
        reset(a, slots)
        prior = view(a, who)
        assert write(p, "scoped", snapshot(p, target), target)
        if invalidate:
            p.execute("UPDATE head SET revision=revision+1")
        accepted = write(a, "global", [prior])
        final = view(a, who)
        rollback["bump" if invalidate else "direct"] = dict(
            stale_accepted=accepted, displayed=prior.slot, actual=final.slot)
        assert accepted != invalidate and final.slot != prior.slot

    # Negative control: two distinct appointments also need the last seat
    # in the same shuttle. The reads of capacity happen before either write.
    controls = {}
    for reserve in (False, True):
        reset(a, slots)
        first, second = view(a, moved[0]), view(p, moved[1])
        for db in (a, p):
            assert db.execute("SELECT remaining FROM seats").fetchone()[0] == 1
        answers = [write(db, "scoped", [s], reserve=reserve)
                   for db, s in [(a, first), (p, second)]]
        controls["atomic" if reserve else "read_only"] = sum(answers)
        assert answers == [True, not reserve]
    return dict(injection_checks=len(target)*len(MODES), rollback=rollback, shuttle=controls)


def main():
    if not __debug__:
        sys.exit("Enable assertions.")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--gate", choices=MODES, nargs=2, help="Check both versions and their overlap")
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as path:
        folder = Path(path)
        slots, moved, repairs = fixture(folder)
        with database(folder / "race.sqlite", slots) as connections:
            matrix = sweep(connections, slots, moved, repairs, sorted(set(args.gate or MODES)))
            if args.gate:
                for pair, row in matrix["results"].items():
                    print(pair, row)
                if matrix["witness"]:
                    print("Confirmation contradicted:", matrix["witness"])
                    return 1
                return 0
            extra = extra_checks(connections, slots, moved, repairs)
        with database(folder / "load.sqlite", slots) as (db, _):
            load = [burst(db, slots, moved, m, n, retry)
                    for m, n, retry in product(MODES, (1, 10, 100, 2000), (False, True))]
    result = dict(people=len(slots), invited=len(moved), load=load, matrix=matrix, **extra)
    encoded = json.dumps(result, indent=2) + "\n"
    recorded = HERE / "results.json"
    if recorded.exists():
        assert encoded == recorded.read_text(), "Different results. Inspect before changing the evidence."
        print("Reproduced offer load, mixed writers, rollback and shared-capacity control.")
    else:
        print(encoded, end="")
    return 0


if __name__ == "__main__":
    sys.exit(main())
