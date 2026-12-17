# Count the annual problem lists

[Try the browser experiment](https://thatsr4d.github.io/the-easy-parts/labs/math.html)

[Binder’s ranking](https://defensesindepth.bio/quantifying-the-mathocalypse/interactive/) changes every year. Count up to 300 ranked problems in their resolution year. See [the full methodology](https://defensesindepth.bio/quantifying-the-mathocalypse/). Historical accepted counts, machine-checked results and outstanding claims have different meanings.

```sh
python3 math_counts.py
python3 math_counts.py --live
```

The first command checks the included December 2026 table offline. The second fetches the original page to recompute it. If the page or status changes, use `--print-public` to inspect the new values before comparing snapshots.
