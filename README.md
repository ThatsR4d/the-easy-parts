# AI didn't kill engineering. It killed the easy parts.

**Nick Brueggeman** · 17 December 2026

[Open the field guide](https://thatsr4d.github.io/the-easy-parts/) · [One-page PDF](https://thatsr4d.github.io/the-easy-parts/the-easy-parts.pdf) · [24 experiments](https://thatsr4d.github.io/the-easy-parts/labs/) · [Transcript](https://thatsr4d.github.io/the-easy-parts/recording/)

As implementation gets cheaper, the scope of what one engineer can reasonably take responsibility for expands. That includes understanding why a process exists, deciding whether it still earns its cost and giving someone else the ability to make the next change themselves.

Pick a project you shelved. What made it impractical at the time? [Walk through the decision map](https://thatsr4d.github.io/the-easy-parts/#map), change that assumption and [write a brief](https://thatsr4d.github.io/the-easy-parts/#brief) for the smallest experiment that could change your decision.

## Where to start

| If you’re here to… | Try this |
| --- | --- |
| Prepare for a design review | [Read the one-pager on your phone](https://thatsr4d.github.io/the-easy-parts/guide/) or [save the printable version](docs/the-easy-parts.pdf). |
| Get a feel for how I work | [Read the 24 lessons and the traits I value in engineers](LESSONS.md). Each lesson links to an example and a related passage from the talk. |
| See what a passing test can miss | [Run all three Rust ports](https://thatsr4d.github.io/the-easy-parts/labs/ports.html). Flip a square in one output. Then [swap two IDs](https://thatsr4d.github.io/the-easy-parts/labs/labels.html) without changing either code. Which error would your customer notice? |
| Decide whether to buy another attempt | [Try six selection policies](https://thatsr4d.github.io/the-easy-parts/labs/selection.html) on the same 330 recorded trials. Compare the result with what a perfect judge could have picked. |
| Decide where to spend engineering time | [Change the handoffs](https://thatsr4d.github.io/the-easy-parts/labs/flow.html) on a critical path. Compare the result with speeding up implementation. |
| Check a claim | [Jump to the citations by timestamp](https://thatsr4d.github.io/the-easy-parts/archive/), [read the research notes](https://thatsr4d.github.io/the-easy-parts/research/) or [search the library](https://thatsr4d.github.io/the-easy-parts/sources/). |

The [diagram](docs/engineering-map.svg) opens at full resolution. The [source index](docs/sources/sources.csv) is available as CSV. Entries marked **Cited** link back to the discussion. The rest are further reading, including preprints and earlier versions of tools.

## Reproduce the experiments

The browser experiments include live computation, simulations and replays of saved answers. A replay lets you change how an existing solution is tested. Generating a new answer would be another experiment. The site uses public or synthetic inputs. The telescope exercise uses simulated exposures.

| Source and method | What you can check |
| --- | --- |
| [QR encoder](experiments/qr/) | Compare three Rust ports with Python on 346,068 public inputs. The browser runs the original encoding functions in WebAssembly against a JavaScript reference. |
| [Offline label apps](experiments/labels/) | Inspect the brief, original answers, PDF verifier, deliberate swap and held-out batch. |
| [Key expiry](experiments/keys/) | Compare an implementation check with what the policy promises a user. |
| [Selection economics](experiments/selection/) | Enumerate subsets of trials and price an additional attempt under different assumptions about grading. |
| [Upgrade review](experiments/upgrade/) | Recompute the review queue from observed per-task counts. |
| [Printer recovery](experiments/recovery/) | Simulate a retry at the exact second a receipt expires or audit the full input grid. |
| [Deployment rehearsal](experiments/rollout/) | Rebuild a solver and replay interleavings in temporary SQLite databases. |
| [Intent in prompts](experiments/intent/) | Compare 18 recorded first answers about the same four books. |
| [Competing assignment policies](experiments/peers/) | Enumerate the small cases. Inspect what the aggregate results conceal about whose plans change. |
| [Mathematics](experiments/math/) | Count annual results from 1975 onward and separate reported, machine-checked and accepted results. |
| [Benchmark cutoffs and conference topics](experiments/field/) | Change the passing threshold on migration tasks. Check the coverage and limits of a conference keyword count. |
| [Tool activity](experiments/activity/) | Compare adjacent release and package download windows. Inspect the project selection. |

## Run locally

The static site in [docs](docs/) requires no build, sign-in, analytics service or model API. From the repo root, run the following and visit [localhost](http://127.0.0.1:8000/).

~~~sh
python3 -m http.server 8000 --bind 127.0.0.1 --directory docs
~~~

The [teleprompter](https://thatsr4d.github.io/the-easy-parts/tools/prompter.html) and [video comparison tool](https://thatsr4d.github.io/the-easy-parts/tools/compare.html) work with files you choose in the browser. Export a review as JSON before switching devices. Browser playback synchronization is approximate. Speech tracking depends on browser support.

## Checks and maintenance

Run `python3 tests/check.py` with standard Python 3.11 or newer for offline checks of local links, citation coverage, generated reading copies and saved experiment results. Each experiment folder lists its additional prerequisites.

| Command | Purpose |
| --- | --- |
| `python3 tests/browser.py` | Exercise the site in Chromium, Firefox and WebKit at seven viewport widths. Requires Playwright with its browsers and FFmpeg with libx264. Supply an engine name to run a subset. |
| `python3 tools/fixtures.py` | Regenerate compact browser inputs from the checked-in data. |
| `python3 tools/ports.py` | Compile the verified Rust sources to WebAssembly. See the [QR instructions](experiments/qr/). |
| `python3 tools/lessons.py` | Refresh the Markdown lessons from the interactive edition. |
| `python3 tools/library.py` | Rebuild the searchable library from the CSV. |
| `python3 tools/guide.py` | Print the HTML guide to one searchable page. Requires Playwright Chromium and pdftotext. The published edition uses IBM Plex Sans, Serif and Mono. |

GitHub Pages serves the `docs` directory on `main`.
