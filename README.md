# AI didn't kill engineering. It killed the easy parts.

**[Open the field guide](https://thatsr4d.github.io/the-easy-parts/)** · [Experiments](https://thatsr4d.github.io/the-easy-parts/labs/) · [Transcript](https://thatsr4d.github.io/the-easy-parts/recording/) · [Source notes](https://thatsr4d.github.io/the-easy-parts/archive/)

Nick Brueggeman · December 2026

As implementation gets cheaper, the scope of what one engineer can reasonably take responsibility for expands. The hard part is deciding which opportunities deserve that responsibility and how to tell whether the work actually helped.

Pick a real project you shelved. [Follow the decision map](https://thatsr4d.github.io/the-easy-parts/#map), fill out the one-page brief and change the assumption that made the project too expensive. The [full diagram](docs/engineering-map.svg) is available separately.

## Three places to start

* [Exchange two printed IDs](https://thatsr4d.github.io/the-easy-parts/labs/labels.html). The scanner still reads every QR code. Which acceptance test would stop the shipment?
* [Mix two releases](https://thatsr4d.github.io/the-easy-parts/labs/rollout.html). Both pass on their own. Trace the stale write that costs someone a reservation.
* [Change the passing threshold](https://thatsr4d.github.io/the-easy-parts/labs/upgrades.html). Look for previously reliable tasks that deserve a fresh check even when the headline score improves.

## Inspect the evidence

| Directory | What you can reproduce |
| --- | --- |
| [QR encoder](experiments/qr/) | Compare three Rust ports to the Python reference. Reconstruct the public inputs and time a separate sample. |
| [Offline label apps](experiments/labels/) | Inspect the brief, original answers, PDF verifier, deliberate swap and held-out batch. |
| [Key expiry](experiments/keys/) | Read the policy and find what the passing check omits. |
| [Upgrade review](experiments/upgrade/) | Recompute the review queue from observed counts, including additional cases beyond the talk. |
| [Printer recovery](experiments/recovery/) | Simulate the last second before a receipt expires. |
| [Deployment rehearsal](experiments/rollout/) | Rebuild a solver and replay interleavings in temporary SQLite databases. |
| [Prompt intent](experiments/intent/) | Compare two ways to count the same four books. |
| [Mathematics](experiments/math/) | Recount the annual rankings from the public data or verify the December snapshot. |

The original measurements are dated observations. A replay grades the saved solutions. Generating new solutions would be a different experiment. The browser labs mix simulations, recorded comparisons and live local calculations. Inputs are synthetic or public. The astronomical exercise uses simulated exposures.

## Use locally

Open [docs/index.html](docs/index.html) in a browser from a local checkout, or run the following at the repo root and visit [localhost](http://127.0.0.1:8000/).

```sh
python3 -m http.server 8000 --bind 127.0.0.1 --directory docs
```

The site has no build step, sign-in, analytics or model API. The [teleprompter](docs/tools/prompter.html) and [video comparison tool](docs/tools/compare.html) run locally. Save a review as JSON before switching browsers. Browser playback synchronization is approximate. Local speech tracking depends on browser support.

Run `python3 tests/check.py` for the offline integrity checks. Individual replays have additional prerequisites. The GitHub Pages source is `main` at `/docs`.
