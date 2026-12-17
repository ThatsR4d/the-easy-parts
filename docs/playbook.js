// IDs correspond to Nick Brueggeman's 24 lessons. A lesson is advice.
// The second link illustrates a mechanism or a limit of that advice.
(() => {
  const topics = ["All","Judgment","Delegation","Verification","Design","Teams"];
  const lessons = [
    [1, "Revisit the old constraint", "p201",
      "Reprice a project you once rejected. Replay the tasks that failed, including the cases an older model handled well. Try again with one workaround removed.",
      "A higher total can hide regressions. If the model and the harness both changed, the comparison alone can’t explain why.",
      "Compare upgrades", "labs/upgrades.html"],
    [1, "Make disagreement easy to inspect", "p219",
      "Ask for the smallest input on which two implementations disagree. Predict the answer before running either one. This helps even when you’re the only person reviewing the work.",
      "Agreement can hide a choice the specification never made. Two equally good schedules can give a scarce appointment to different people.",
      "Find a tied schedule", "labs/tie.html"],
    [3, "Test where the user sees the result", "p043",
      "For a label printer, render the sheet in the target browser. Scan the printed codes and locate the human-readable text at the same coordinates.",
      "A perfect PDF leaves the physical alignment of the stickers untested. Run one real sheet before committing the batch.",
      "Try the label app", "labs/equipment.html"],
    [4, "Keep one current decision record", "p125",
      "Leave the agreed behavior, the alternatives you ruled out and a command that checks the result together in the repo. Start a fresh session and see what survives context compaction.",
      "A stale instruction can live longer than the workaround it describes. Give the record a clear owner and retire advice that fails on a replay.",
      "Lance Martin on old workarounds", "https://claude.dev/blog/unhobbling-agent-harnesses/"],
    [3, "Test your own theory first", "p081",
      "To counter sycophancy, give a fresh reviewer the failure and the input. Ask what evidence would separate the likely causes. Keep your diagnosis out of the first pass.",
      "The first explanation can be true and incomplete. At Eon, tests shared an account and the product had a race condition.",
      "Moshe Atlow et al., section VII", "https://arxiv.org/html/2612.14604v1#S7"],
    [4, "KISS applies to developer tools", "p121",
      "Keep it simple, stupid. Try one agent with a good handoff before building an orchestration service. Measure elapsed time, cost and the quality of the result separately.",
      "Necessary complexity belongs in the solution. Separate environments may be essential for two attempts to run safely at the same time.",
      "Zanichelli and Leech on agent teams", "https://www.paradigm3.org/research/swarms/"],
    [4, "YAGNI applies to future scale", "p123",
      "You aren’t gonna need it. Before adding a queue for a hundred hypothetical agents, identify the limit you’ve actually hit and the load that would justify the queue.",
      "A temporary bridge can be necessary today if two versions will coexist during rollout. Removing it too soon creates a different problem.",
      "Rehearse the rollout", "labs/rollout.html"],
    [2, "Choose what a fresh session should know", "p127",
      "Share the same contract between the agents building an API and its client. Give independent investigators the same failing example and let each form a theory.",
      "Withholding an agreed requirement just makes people guess. Separate the evidence everyone needs from the explanation you want to challenge.",
      "Inspect the API decision", "labs/keys.html"],
    [1, "Make a prediction and teach yourself", "p225",
      "Nick values agility, flexibility, curiosity and engineers who are iconoclastic and autodidactic. Question an assumption, learn enough to test it, then change one thing and predict what will happen.",
      "A persuasive explanation is easy to repeat. Try predicting a second case without help, and involve a specialist if the consequences exceed your understanding.",
      "Try shift and stack", "#sky"],
    [4, "Find the job behind the process", "p175",
      "Ask what each step protects. Trace an approval back to the last correction the approver made. Could a change upstream make the correction unnecessary?",
      "A perfect approval rate can hide a morning spent fixing requests. Check for quiet repairs before removing the review.",
      "Rethink a registration desk", "labs/keynote.html"],
    [2, "Delegate a class of changes", "p147",
      "Define a narrow kind of change with permitted files, a cost ceiling and independent checks. Track reversals and follow-up work before widening the scope.",
      "An excellent reviewer still needs independently enforced permissions. A change to the rules themselves deserves a fresh decision.",
      "Kushan Mehta et al. at Roblox", "https://arxiv.org/html/2612.17494v1"],
    [3, "Ask for a failing case", "p129",
      "Give another reviewer a clean worktree and ask for an input that breaks the change. Try a different model family. Keep both revisions and test each against the old and new requirements.",
      "Two reviewers can share a blind spot. Shaswat Patel and colleagues also found a case where self-review improved joint success while original-task success fell.",
      "Patel et al., table 3", "https://arxiv.org/html/2611.01181v1"],
    [3, "Test the verifier", "p047",
      "Plant a defect that leaves the obvious check intact. Swap the printed IDs on two labels without changing their QR codes. Does the test reject the sheet?",
      "A detector that catches this particular swap can still miss a page break or a shifted label. Keep examples of distinct failure modes.",
      "Swap two IDs", "labs/labels.html"],
    [4, "Explain the promise behind the prompt", "p075",
      "State who depends on the behavior, what must stay true and where the implementer has discretion. Spend the words the intent needs. Record the choices a competent engineer could reasonably make either way.",
      "A written decision and an acceptance test can share a mistaken assumption. The API key experiment changed both together.",
      "Read the warning test", "labs/keys.html"],
    [1, "Try the ambitious version cheaply", "p213",
      "Pick an idea that felt out of reach. Design the smallest experiment that could produce a convincing surprise. Decide how much you’ll spend and what would make you stop.",
      "A successful demonstration leaves the recurring costs open. Put support and recovery into the next decision.",
      "Write a project brief", "#brief"],
    [1, "Find the condition that changes the rule", "p213",
      "Put two reasonable recommendations side by side. For example, try several approaches when a comparison would change your mind. Start with one when the question is already settled.",
      "Choose the deciding condition in advance. Otherwise almost any outcome can sound like a justification for the approach you took.",
      "Trace a decision", "#map"],
    [5, "Start with what people have already built", "p187",
      "Ask a colleague to show you their prototype with a real exception they handle. Look for a feature you wouldn’t have thought to request.",
      "The person who built it may understand the work deeply and still need help with access, deployment or recovery.",
      "Marek Zaremba-Pike at Photoroom", "https://www.photoroom.com/inside-photoroom/how-we-made-ai-feature-development-self-service-at-photoroom"],
    [1, "Look for product judgment in the details", "p049",
      "Try the error paths. Paste a long list with one duplicate near the end. See whether the application helps you find and repair it.",
      "Choosing a helpful interaction is one example of judgment. Changing the date a customer loses access carries a very different obligation.",
      "Test duplicate handling", "labs/equipment.html"],
    [5, "Spend the time you save on breadth", "p023",
      "Trace one customer need from the screen through the API, deployment, cloud bill, access rules and compliance review. Find the handoff you could take responsibility for.",
      "Taking on a broader problem includes knowing when to bring in someone with deeper expertise. Find that person before a release depends on them.",
      "Follow a customer promise", "labs/options.html"],
    [5, "Make the next change possible for others", "p195",
      "Give the person closest to the work a supported way to publish a change. Validate inputs, check dependencies and preserve the versions they tried.",
      "Photoroom’s engineers built the building blocks Alex Billington assembled. A working platform still leaves someone responsible for the release decision.",
      "Photoroom’s account", "https://www.photoroom.com/inside-photoroom/how-we-made-ai-feature-development-self-service-at-photoroom"],
    [5, "Measure the coordination tax", "p171",
      "For one recent change, separate hands-on time from waiting between teams. Ask what information disappeared at each handoff. Talk to people who stopped filing requests, too.",
      "A ticket can signal ownership. Shopify saw duplicate work during a mobile rebuild and assigned areas to pairs of engineers.",
      "Remi Vanhee at Shopify", "https://shopify.engineering/shopify-app-rebuild"],
    [4, "Decide where inference pays", "p091",
      "Use a model to surface ambiguity in an amendment. Once the policy is settled, version the rate table and use deterministic decimal arithmetic. Check dates on both sides of the boundary.",
      "A repeatable calculation can reproduce the wrong policy perfectly. Keep a path for exceptions and compare the total cost per accepted outcome.",
      "Explore a rule change", "labs/decision.html"],
    [1, "Price the obligation to keep it running", "p209",
      "Ask what a customer would actually switch for, how little of the product a competitor would need to match and who will take the support call. Compare the proposal with a change to an existing process.",
      "A screen may be cheap to reproduce. That tells you little about the data, expertise or operating history behind it.",
      "Compare a search app and a spreadsheet", "labs/catalog.html"],
    [2, "Decide what should interrupt you", "p097",
      "Even with no direct reports, you’re managing delegated work. Set a goal, a protected constraint and a budget. Authorize reversible tests and agree on what requires a decision.",
      "If every step needs approval, parallel work can turn into a single queue. If the experiment would change a customer promise, that interruption is worth having.",
      "Vivek Nair’s staging experiment", "https://claude.dev/blog/chaos-loop-claude-docs-launch/"]
  ];
  const byId = id => document.getElementById(id);
  const find = byId("query");
  let active = 0;
  const cards = lessons.map(([topic,title,cue,use,limit,label,href],index) => {
    const number = String(index+1).padStart(2,"0");
    const card = document.createElement("details");
    card.id = "lesson-"+number;
    card.innerHTML = '<summary><span class="number">'+number+'</span><strong>'+title+
      '</strong><span class="toggle" aria-hidden="true"></span></summary>'+
      '<p>'+use+'</p><p class="limit">'+limit+'</p>'+
      '<div class="references"><a href="recording/index.html#'+cue+'">In the talk</a>'+
      '<a href="'+href+'">'+label+(href.startsWith("https") ? " ↗" : "")+'</a>'+
      '<a href="#lesson-'+number+'" aria-label="Link to lesson '+number+'">#'+number+'</a></div>';
    byId("lessons").append(card);
    return {card,topic,keywords:[number,title,use,limit,label,topics[topic]].join(" ").toLowerCase()};
  });
  const filters = topics.map((name,index) => {
    const b = document.createElement("button");
    b.textContent = name;
    b.addEventListener("click",() => {active=index; filter();});
    byId("topics").append(b);
    return b;
  });
  function filter() {
    filters.forEach((button,i) => button.setAttribute("aria-pressed",String(i === active)));
    const words = find.value.trim().toLowerCase().split(/\s+/);
    let count = 0;
    for (const {card,topic,keywords} of cards) {
      card.hidden = Boolean((active && topic !== active) || words.some(word => !keywords.includes(word)));
      if (!card.hidden) count++;
    }
    byId("count").textContent = count+" of "+cards.length;
    byId("none").hidden = count !== 0;
  }
  function reset() {
    active = 0;
    find.value = "";
    filter();
  }
  function reveal() {
    const entry = cards.find(({card})=>"#"+card.id === location.hash);
    if (!entry) return;
    if (entry.card.hidden) reset();
    entry.card.open = true;
    requestAnimationFrame(() => entry.card.scrollIntoView());
  }
  byId("reset").addEventListener("click",reset);
  find.addEventListener("input",filter);
  document.addEventListener("click",e => {
    if (e.target.closest('a[href^="#lesson-"]')?.hash === location.hash) reveal();
  });
  window.addEventListener("hashchange",reveal);
  filter();
  reveal();
})();
