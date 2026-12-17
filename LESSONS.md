# Lessons from working with agents

Nick Brueggeman · December 2026 · [Search the lessons](https://thatsr4d.github.io/the-easy-parts/#playbook) · [One-page PDF](https://thatsr4d.github.io/the-easy-parts/the-easy-parts.pdf)

These are working judgments. The examples illustrate where I’d apply them and where I’d want more evidence. The transcript links lead to related passages in the talk.

## Traits I value in engineers

I particularly like working with people who are a little iconoclastic and autodidactic. The combination matters. It’s one thing to question an assumption. It’s another to teach yourself enough about the problem to find out whether you’re right.

Good taste and judgment depend on understanding the customer. I put a lot of value on the ability to follow that understanding across disciplines, all the way into production.

* **Agile**. Get a useful experiment in front of the person who can tell you where it’s wrong. Change course while the cost is still small.
* **Flexible**. Be willing to remove a tool you spent months building when a new model makes it redundant. Prove it on the cases the tool was built to handle.
* **Curious**. When a colleague’s prototype does something peculiar, ask them to show you the situation that made it necessary.
* **Iconoclastic**. Question an assumption even when it’s widely accepted. Understand what the old constraint protected before recommending its removal.
* **Autodidactic**. Teach yourself the missing piece. Predict what will happen, change one variable and run the experiment. Explain what surprised you.

## 1. Reassess what’s possible every time the models change

Don’t let the constraints of the past blind you to what’s possible now or what could be possible in the future. Pick a project you dismissed and identify the specific limitation that made you pass on it.

Rerun the failing examples and a set that used to pass. Change the model first. Then try removing one workaround at a time. That’s how I’d decide which skills, memories and global or project instructions in AGENTS.md or CLAUDE.md still earn their keep.

[Compare upgrades](https://thatsr4d.github.io/the-easy-parts/labs/upgrades.html) · [Related passage](https://thatsr4d.github.io/the-easy-parts/recording/#p201)

## 2. Human comprehension and decision-making can be the bottleneck

I can get several implementations of an algorithm back before I’ve finished reading the paper that describes it. That’s a problem even if I’m the only person working on the project.

Tell the agents which decision you’re trying to make. Run the alternatives on the same inputs. Ask for the smallest example where the choice makes a difference to someone using the system.

[Compare competing solutions](https://thatsr4d.github.io/the-easy-parts/labs/peers.html) · [Related passage](https://thatsr4d.github.io/the-easy-parts/recording/#p219)

## 3. Test as close to the end user’s environment as you can

A label can look right in a browser preview and come out wrong on paper. Test the actual path to the person who has to use it.

I printed to PDF in Chrome, rasterized the pages, decoded the codes and checked the text at each position. Before committing to a physical run, I’d put a sheet through the printer with the actual stock.

[Inspect the printed pairs](https://thatsr4d.github.io/the-easy-parts/labs/labels.html) · [Related passage](https://thatsr4d.github.io/the-easy-parts/recording/#p043)

## 4. Keep the documentation concise, current and canonical

Record the decision in the repo, including what you ruled out and why. Otherwise every fresh session gets to have the same excellent idea.

Give a different model a clean worktree. Can it find the current rule, explain the rejected alternative and reproduce the check? That’s a useful test of whether your handoff will survive context compaction.

[Watch a handoff fail](https://thatsr4d.github.io/the-easy-parts/labs/rollout.html) · [Related passage](https://thatsr4d.github.io/the-easy-parts/recording/#p079)

## 5. Fight sycophancy, including your own

The more certain I am about a diagnosis, the easier it is to write a persuasive prompt that sends a model looking for evidence I’m right.

Give a fresh reviewer the failure and the relevant code before you share your theory. Ask what else could produce the symptom and what observation would distinguish the explanations. More than one cause can be real.

[The Eon investigation](https://thatsr4d.github.io/the-easy-parts/archive/index.html#p137) · [Related passage](https://thatsr4d.github.io/the-easy-parts/recording/#p081)

## 6. KISS applies to the implementation and the tooling

Keep it simple, stupid. The constraints and technical details of the implementation will require plenty of complexity. Cheap code generation makes it very easy to add more than the problem warrants.

Try one agent with a decent handoff before building an orchestration service. A detailed brief can be exactly what it takes to get a simple implementation.

[Compare swarms and handoffs](https://thatsr4d.github.io/the-easy-parts/research/index.html#agents) · [Related passage](https://thatsr4d.github.io/the-easy-parts/recording/#p121)

## 7. YAGNI applies even when the model will build it for free

You aren’t gonna need it. I’d want a concrete workload before introducing a distributed task queue, even if generating the first version took a few minutes.

Ask which current requirement each abstraction satisfies. Remove the speculative parts and rerun the checks. Account for the new ways a deployment can fail and who will have to debug it.

[Model an upgrade boundary](https://thatsr4d.github.io/the-easy-parts/labs/rollout.html) · [Related passage](https://thatsr4d.github.io/the-easy-parts/recording/#p123)

## 8. Choose deliberately which context agents share

Fork a session if the next task depends on the decisions already made. Start fresh if the point is an independent opinion. Those are different jobs.

For best-of-N work, use separate worktrees, a common contract and the same test inputs. If several agents need to edit one tightly coupled interface, settle the interface first or give the change to one owner.

[Try three implementations](https://thatsr4d.github.io/the-easy-parts/labs/ports.html) · [Related passage](https://thatsr4d.github.io/the-easy-parts/recording/#p127)

## 9. Agile, flexible, curious, iconoclastic and autodidactic

I particularly value the last two. Someone has to question the assumptions the rest of us have stopped noticing. I also want to be able to teach myself enough to check whether my objection holds up.

Try to explain the best argument for the existing design. Make a prediction, then build an experiment that could prove you wrong. Intellectual flexibility matters most when it’s your own design on the line.

[How I recognize these traits](https://thatsr4d.github.io/the-easy-parts/#traits) · [Related passage](https://thatsr4d.github.io/the-easy-parts/recording/#p165)

## 10. Go back to first principles before speeding up a process

Why does this process exist? Is it still necessary? Can I eliminate it or fold it into something another department already does?

Look at the last time the step changed a decision. A ticket might have been the only way colleagues knew somebody else had claimed a bug. Preserve that signal if you retire the ticket.

[What happened at Shopify](https://thatsr4d.github.io/the-easy-parts/archive/index.html#p181) · [Related passage](https://thatsr4d.github.io/the-easy-parts/recording/#p175)

## 11. Earn the right to delegate at a higher level

As trust builds, I can move from reviewing each edit to specifying the outcome I want. How far I’ll go depends on the class of change and what happens if it’s wrong.

For a reversible change with a reliable independent check, try a limited rollout. Keep authority to change the check, spend money or make a commitment separate from permission to experiment.

[Roblox’s merge policy](https://thatsr4d.github.io/the-easy-parts/archive/index.html#p149) · [Related passage](https://thatsr4d.github.io/the-easy-parts/recording/#p147)

## 12. Get a second opinion that can disagree with the first

I like a mixture of models from different families for adversarial review. Let one implement the change. Give another a clean worktree and ask for a failing test.

Both models can share the same blind spot. Self-review can help too. Keep both revisions and run the original and follow-up suites on each, so you can see what the revision broke.

[Read the self-review results](https://thatsr4d.github.io/the-easy-parts/research/index.html#review) · [Related passage](https://thatsr4d.github.io/the-easy-parts/recording/#p129)

## 13. Don’t trust, verify. Then test the verifier.

Trusting your tests rests on a rather generous assumption, which is that you thought of everything. If I’ve misunderstood a requirement, I can make the same mistake in the prompt and the test.

Deliberately put the wrong ID next to a valid QR code. A scanner will happily decode it. A useful acceptance test has to fail on that sheet.

[Swap two IDs](https://thatsr4d.github.io/the-easy-parts/labs/labels.html) · [Related passage](https://thatsr4d.github.io/the-easy-parts/recording/#p069)

## 14. Communicate the intent behind the request

Your ability to conceive, define and express an idea has consequences all the way through the implementation. I usually skip the persona and explain who needs the result and what they’ll do with it.

Four catalog entries can represent three different titles. A teacher and a catalog auditor need different counts. Define what must hold, which tradeoffs are acceptable and when to ask. Take as much space as the problem requires.

[Compare the 18 answers](https://thatsr4d.github.io/the-easy-parts/labs/intent.html) · [Related passage](https://thatsr4d.github.io/the-easy-parts/recording/#p075)

## 15. Leave room for imagination and a little delusion

Try the version you would have dismissed as unrealistic a few months ago. If the attempt is cheap and reversible, I’m comfortable with long odds.

Decide in advance what would earn another day of work. An ambitious experiment might end with a small change to an existing product, or a good reason to stop.

[Reprice a shelved project](https://thatsr4d.github.io/the-easy-parts/#brief) · [Related passage](https://thatsr4d.github.io/the-easy-parts/recording/#p213)

## 16. Hold apparently contradictory ideas in your head

I’m increasingly optimistic about what I could build and increasingly skeptical about how much of it is worth the time. Both affect what I do.

Write down the condition that would change your mind. Cheap experiments can justify several independent implementations. Expensive verification can make another attempt a poor investment.

[Put a price on another run](https://thatsr4d.github.io/the-easy-parts/labs/selection.html) · [Related passage](https://thatsr4d.github.io/the-easy-parts/recording/#p213)

## 17. Assume other departments can build software too

By the time somebody involves engineering they may already have a working prototype. If a feature looks strange, find out what they know about the customer or the business that you don’t.

Have them walk you through the last exception they handled. Then work out which assumptions stop being true when another team, customer or tenant uses the same tool.

[An example from Photoroom](https://thatsr4d.github.io/the-easy-parts/archive/index.html#p193) · [Related passage](https://thatsr4d.github.io/the-easy-parts/recording/#p187)

## 18. Test the model’s product judgment

Models can already contribute to architecture, product design and commercial reasoning. Give them the actual constraints and see which alternatives they come up with.

Ask what a customer would reasonably infer from a button that says “Book.” Is the system promising a reservation or accepting a request? Test that promise under competing requests.

[Try the offer experiment](https://thatsr4d.github.io/the-easy-parts/labs/options.html) · [Related passage](https://thatsr4d.github.io/the-easy-parts/recording/#p049)

## 19. Spend some of the time you save on breadth

Product taste, judgment and a real understanding of the customer mean more when you can execute across domains. The scope of what one engineer can reasonably take responsibility for expands.

Follow the change from the frontend and backend through CI/CD, cloud infrastructure, access control, compliance and operations. Model the cost at the customer’s volume. Know when to bring in somebody with deeper expertise.

[Follow the engineering map](https://thatsr4d.github.io/the-easy-parts/#map) · [Related passage](https://thatsr4d.github.io/the-easy-parts/recording/#p023)

## 20. Help other people ship the next change themselves

If a team needs engineering for every variation of the same request, look at what you can teach them and which parts of production you can make safe to use directly.

Give them a supported operation with a preview, a permission check, versioned dependencies and a way back. Then watch someone use it without your help. Mitchell Hashimoto calls this distinction outcomes versus outcome machines.

[Hear the original discussion](https://thatsr4d.github.io/the-easy-parts/archive/index.html#p197) · [Related passage](https://thatsr4d.github.io/the-easy-parts/recording/#p195)

## 21. Measure the coordination tax between people and teams

How long did anybody actually work on the last change you shipped? How much time did it spend waiting for another person or department? How much of the original idea survived the handoffs?

Separate waiting time from work time on the critical path. Give one person the context and authority to carry a reversible change across a boundary. Keep independent review where it changes a consequential decision.

[Sketch a critical path](https://thatsr4d.github.io/the-easy-parts/labs/flow.html) · [Related passage](https://thatsr4d.github.io/the-easy-parts/recording/#p171)

## 22. Understand where deterministic and probabilistic work belong

A model can help interpret an ambiguous contract amendment. Once the rate and effective date are settled, a versioned table and a short Python function can apply the rule to every row without repeated inference.

Repeatability, correctness and cost are separate questions. Replay the boundary dates. Route ambiguous records for review. Compare total cost per accepted outcome, including exceptions and repair.

[Test a one-second boundary](https://thatsr4d.github.io/the-easy-parts/labs/recovery.html) · [Related passage](https://thatsr4d.github.io/the-easy-parts/recording/#p091)

## 23. Just because you can build it doesn’t mean you should

If a competitor can reproduce a visible feature quickly, what’s left of your advantage? What would actually persuade somebody to switch? What else could you do with the same time?

Test demand before committing to support. Translation can be inexpensive while maintaining a product in every language you offer is a long-term obligation. Some of the most valuable decisions eliminate work.

[The cost of ten languages](https://thatsr4d.github.io/the-easy-parts/archive/index.html#p209) · [Related passage](https://thatsr4d.github.io/the-easy-parts/recording/#p211)

## 24. Everyone is a manager now

Even with no direct reports, you’re making delegation decisions all day. If every agent waits for my opinion on every implementation detail, I’ve found a very expensive way to work on one thing at a time.

Set a goal, a budget, a check and a stopping condition. Ask what the agent could learn halfway through that you’d want to hear about immediately. Give it discretion everywhere else within its permissions.

[Inspect what stops a loop](https://thatsr4d.github.io/the-easy-parts/archive/index.html#p109) · [Related passage](https://thatsr4d.github.io/the-easy-parts/recording/#p097)
