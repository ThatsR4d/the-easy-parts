# What changes when the cutoff moves?

[Explore the distributions](https://thatsr4d.github.io/the-easy-parts/labs/threshold.html) · [Explore the conference index](https://thatsr4d.github.io/the-easy-parts/labs/activity.html)

[Vals AI, Code Migration v1.1](https://www.vals.ai/benchmarks/code-migration-v1-1), retrieved December 11, 2026. The chart metadata says December 9. Individual run dates are unknown. The distribution is for CLI migrations only, four targets for each of 30 source repos. The overall leaderboard also covers COBOL. Each array contains sorted scores, so positions across the two arrays do not identify the same task. Reproduce the threshold counts offline with `python3 threshold.py | diff thresholds.tsv -` here. The optional `--live` flag requires requests and returns current public chart inputs.

[AI Engineer CODE](https://ai.engineer/code/2026), November 11–12, 2026. The TSV links each of the 50 talks to its public captions and stores one flag per search term. A hit means at least one match. Absence can reflect transcription errors, a synonym or a demonstration without spoken commentary. Run `python3 summit.py` with requests for a new read-only snapshot. Keep comparisons local. No transcripts are redistributed here.
