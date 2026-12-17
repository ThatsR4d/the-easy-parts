# Same objective, different people

[Run the browser experiment](https://thatsr4d.github.io/the-easy-parts/labs/peers.html) · [Inputs, grader outputs and certificates](results.json)

December 14, 2026 in Phoenix. Synthetic appointment assignments. One [advice request](discover.txt) and a separate [implementation request](build.txt) went to each requested model. Both priorities were specified in the implementation brief before the advice arrived. The two waves started two seconds apart. The models were explicitly invited to challenge the policy.

| Requested | Advice | Program and tests |
|---|---|---|
| GPT-6.3 Astra | [A](discover-A.txt) | [A](build-A.txt) |
| Claude Fable 5.2 | [F](discover-F.txt) | [F](build-F.txt) |
| Claude Opus 5.5 | [O](discover-O.txt) | [O](build-O.txt) |

Each program was graded on 73,728 exhaustive small queries, 160 reference comparisons and 24 cross-tests. The programs agreed on the optimal counts in ten large conditions. The saved results include the sums and input and solution digests. The number of different members counts people moved by exactly one of two plans. It does not tell us how a person would value a move. The scenario with 10% previously moved was selected beforehand.

Use `python3 check.py` here to enumerate the twelve proposed examples under both policies and verify the recorded aggregates. The browser enumerates feasible assignments for these small inputs. The large runs are replays. The compact records alone cannot reconstruct the original large assignments. No live reservations or private records were involved.
