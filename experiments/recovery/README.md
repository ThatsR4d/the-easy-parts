# The last second

[Try the browser experiment](https://thatsr4d.github.io/the-easy-parts/labs/recovery.html)

Read the [request](request.txt), [runbook](RUNBOOK.md) and [plan](plan.py). The simulated printer retains an ID on a half-open interval. With first possible acceptance at 100, a lifetime of 30 and a clock reading of 125, a maximum delay of four seconds is safe. At five, one of 162 histories can create a duplicate.

Run these commands from this directory with standard Python. Choose a new output path for the CSV.

```sh
python3 -m unittest
python3 audit.py decisions.csv
```

The independent simulation checks 110,880 inputs and 21,097,440 possible histories. It advances the retained IDs over time. The result applies only under the stated assumptions, including a paused dispatcher and a single sender. The historical spool implementation is included for context. The audit sends nothing.
