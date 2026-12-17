# A check can pass before anyone gets a warning

The policy in this directory is a **fictional exercise**. Ten December 10, 2026 attempts used [BoxyHQ’s SaaS starter kit](https://github.com/boxyhq/saas-starter-kit) at abc9b68. Compare the [four-word request](expire-keys.txt) with the [decision](api-key-expiry.md) and [separate test](api-key-expiry.check.ts).

[Five original sessions](trials.csv) kept existing keys valid indefinitely. Five fresh sessions with a decision and a check passed. That changes two things at once. The third test probes the predicate at 13 and 15 days. It cannot show that a notification was delivered or that a real caller will be refused.

This is an inspection exercise. The TypeScript check needs the fixture and a modified starter kit. The proposed integration checks in the [simulator](https://thatsr4d.github.io/the-easy-parts/labs/keys.html) are separate from the historical trials.
