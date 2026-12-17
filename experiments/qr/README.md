# Same QR squares, three Rust programs

On December 12, 2026, three fresh sessions received [one porting brief](PROMPT.txt). The three answers and [session metadata](collection.json) are preserved. The last finished after 334 seconds, excluding setup and grading. [Project Nayuki](https://www.nayuki.io/page/qr-code-generator-library) already ships Rust code. Prior exposure is possible.

The replay downloads pinned Python and OurAirports inputs and checks both SHA-256 hashes. Run on Linux with Bash, bubblewrap, user namespaces, curl, uv, GCC and a Rust toolchain. The run uses a disposable directory with isolated compilation and grading. Allow several GB of scratch space. It prints the directory for inspection.

```sh
bash experiments/qr/replay.sh
```

Each airport identifier and name is encoded at four minimum correction settings. The [score](score.json) compares all 300,649,884 modules per port for 346,068 labels, plus a separate 484-case edge suite. ZXing reads each label in the common stream once. The equivalent streams are identified by their hashes.

[Timing](times.json) is a different measurement. Four runs per command on 1,024 labels, including startup and I/O. On Linux with an i9-14900K the median Python time was 3.330141 seconds and the slowest Rust median was 0.099745 seconds. Expect different times on another machine. The comparison concerns these programs and this workload.
