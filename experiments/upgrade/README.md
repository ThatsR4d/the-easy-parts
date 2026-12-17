# Review a release against its predecessor

[Open the interactive comparison](https://thatsr4d.github.io/the-easy-parts/labs/upgrades.html) for the dated Harbor Terminal-Bench 4.1 source links. [Task counts](counts.csv) include five attempts per entry. The Astra 6.2 and 6.3 columns are paired by task. A higher total can hide losses.

Run `python3 compare.py .` in this directory to inspect two subsets, tasks that previously passed every time and tasks with no previous pass. The reasons in the two CSVs are review prompts. A five-run result is a small sample. Agent configuration and the environment also affect it.

The perfect-selection calculation draws without replacement from five observed outcomes. With k passes, the chance of at least one success among n draws is 1 − C(5−k,n)/C(5,n). The value is an upper bound for a selector working from these samples. It assumes the correct result is recognizable at no cost.
