# Two releases that each pass on their own

Run `python3 replay.py` from this directory with Python 3, SQLite, g++, bubblewrap, prlimit and unprivileged user namespaces on Linux. The runner checks the solver hash, compiles a temporary executable and compares the regenerated results with [the recorded matrix](results.json).

The synthetic fixture contains 100,000 people. The old writer checks a global version. Its replacement checks versions on a narrower set of records. When those writers coexist they can disagree about what has changed. Each direction of the mixed pair loses a commitment in 90 of 180 enumerated overlapping histories. The bridge participates in both protocols. Examine the tradeoff on disjoint updates, then test rollback.

Those histories were constructed to exercise orderings. Their proportions do not estimate production failure rates. The [browser walkthrough](https://thatsr4d.github.io/the-easy-parts/labs/rollout.html) lets you explore the results without a compiler.
