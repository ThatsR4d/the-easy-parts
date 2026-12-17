// The 26 boxes follow the arrows in engineering-map.svg. The other eight areas
// are principles and side notes that can be opened without taking a branch.
(() => {
  const byId = id => document.getElementById(id);
  const groups = [
    ["Discovery", ["need","purpose","simplify","worth","defer"]],
    ["Execution", ["options","single","parallel","assign","limits","delegate","supervise","trial"]],
    ["Learning and expansion", ["premise","reframe","result","retry","understand","resolve","support","stop","authorize","hold","release","enable","expand"]],
    ["Side notes", ["rules","uncertainty","check","coordination"]],
    ["Operating principles", ["taste","flexibility","curiosity","simplicity"]]
  ];
  // Title, short name, working question, transcript paragraph, lesson, choices.
  const points = {
    need: ["Define the outcome", "Define the outcome",
      "Who needs something to change? Ask an agent for other explanations of the problem, then check them with the people doing the work.", "p189",17,
      [["Examine the process","purpose"]]],
    purpose: ["Does this work still need to be done this way?", "Is this process necessary?",
      "Take the last request all the way back to the person who made it. Which step actually changed the outcome?", "p175",10,
      [["Yes","worth"],["No","simplify"]]],
    simplify: ["Return to first principles", "Simplify the process",
      "Could you remove a step, or combine two of them and preserve what they protect? If the need disappears, stop here.", "p179",21,
      [["A need remains","worth"],["No need remains","defer"]]],
    defer: ["Narrow the question or stop", "Set it aside",
      "Write down why the work can wait and what would make it worth another look. A lower build cost only matters if that was the constraint.", "p205",1,[]],
    worth: ["Is it worth a small experiment?", "Would a trial help?",
      "Name the observation that would change what you do next. Estimate the cost of learning it, including the time it takes to judge the result.", "p213",15,
      [["Yes","options"],["No","defer"]]],
    options: ["Would competing approaches help me decide?", "Compare alternatives?",
      "What would the two approaches settle? Choose the same inputs and a way to measure the difference before anyone starts.", "p219",2,
      [["No","single"],["Yes","parallel"]]],
    single: ["Start simple", "Start simple",
      "Build just enough to test the idea. Give one agent a clean handoff and a way to check its work before adding orchestration.", "p121",6,
      [["Divide the work","assign"]]],
    parallel: ["Explore in parallel", "Explore in parallel",
      "Choose the score and the budget first. Give independent attempts separate worktrees. Try another model family or a second person with a different approach.", "p127",8,
      [["Divide the work","assign"]]],
    assign: ["Decide how to divide the work", "Divide the work",
      "Which parts have a stable rule you can put into code? Where would another interpretation or a specialist’s judgment change the answer?", "p085",22,
      [["Set delegation limits","limits"]]],
    limits: ["Can I check the result cheaply and afford to discard a bad attempt?", "Cheap to verify and undo?",
      "Price the check as well as the attempt. Ask what happens if an error reaches a customer before anyone notices.", "p027",11,
      [["Yes","delegate"],["No","supervise"]]],
    delegate: ["Delegate within limits", "Delegate within limits",
      "Name the discoveries that should interrupt you. Enforce permissions and spending limits outside the agent’s control.", "p107",24,
      [["Run the trial","trial"]]],
    supervise: ["Keep the trial supervised", "Supervise the trial",
      "Delegate the investigation. Reserve the consequential choices for the person responsible for the promise to the customer.", "p057",24,
      [["Run the trial","trial"]]],
    trial: ["Run the trial", "Run the trial",
      "Use comparable conditions. Keep the failures alongside the successes, including the inputs, versions, cost and time spent reviewing them.", "p043",3,
      [["Review the evidence","premise"]]],
    premise: ["Has new evidence overturned an assumption?", "Did a premise change?",
      "Reassess this at any stage. A perfectly successful implementation can still expose a mistake in the question you asked.", "p069",5,
      [["Yes","reframe"],["No","result"]]],
    reframe: ["Reopen the affected decision", "Revisit a decision",
      "Return to the earliest choice affected. If the goal itself has changed, a better implementation of the old goal can wait.", "p175",16,
      [["Goal changed","need"],["Approach or roles changed","options"]]],
    result: ["Does independent evidence confirm the intended result?", "Verified independently?",
      "Try an input the builder never saw. Deliberately corrupt the output and make sure the check fails for the right reason.", "p047",13,
      [["Yes","understand"],["No","retry"]]],
    retry: ["Stop unless a retry is justified", "Is a retry justified?",
      "Will another attempt be safe, informative and within budget? Check whether the first attempt could already have had an effect.", "p141",13,
      [["Retry within scope","trial"],["Stop here","stop"]]],
    understand: ["Do I understand the tradeoffs and the cost of being wrong?", "Understand the tradeoffs?",
      "Predict where the alternatives will disagree. Can you explain the consequences to the person who will have to live with them?", "p219",2,
      [["Yes","support"],["No","resolve"]]],
    resolve: ["Resolve the uncertainty", "Resolve uncertainty",
      "Test one prediction. If you still can’t explain what happened, take the smallest case you can reproduce to a specialist.", "p225",9,
      [["Recheck","understand"]]],
    support: ["Is it worth supporting over time?", "Worth maintaining?",
      "Weigh the value to a customer against ongoing support, operational risk and the next best use of the same people’s time.", "p209",23,
      [["Yes","authorize"],["No","stop"]]],
    stop: ["End the experiment", "End the experiment",
      "Record why you stopped. Save the evidence, including any promising result that fell short of the cost or reliability requirement.", "p211",23,[]],
    authorize: ["Is this change authorized at this level of risk?", "Change authorized?",
      "Check the exact scope, permissions, release criteria and rollback plan. Who can approve the risk that remains?", "p149",11,
      [["Yes","release"],["No","hold"]]],
    hold: ["Hold the change", "Hold for approval",
      "Seek approval for the tested scope. Reassess if the change, users, dependencies or risks have shifted.", "p151",11,
      [["Recheck authorization","authorize"]]],
    release: ["Put the change into use", "Release and monitor",
      "Confirm the impact where the original problem occurred. Correct or reverse the change if the customer still has the problem.", "p141",3,
      [["Help others","enable"],["Take on more","expand"]]],
    enable: ["Enable others", "Enable others",
      "Who could make the next change themselves with better tools or documentation? Watch them try, including how they recover from a mistake.", "p195",20,[]],
    expand: ["Expand your scope", "Expand your scope",
      "What larger problem does this put within reach? Revisit the work you set aside because of a constraint that may have disappeared.", "p245b",19,
      [["Define a new outcome","need"]]],
    rules: ["Stable rules","Stable rules",
      "Encode the rule once. Version the inputs and test both sides of each boundary, including the exact point where the rule changes.", "p091",22,
      [["Divide the work","assign"]]],
    uncertainty: ["Uncertain decisions","Uncertain decisions",
      "Ask a domain expert and an agent to identify tradeoffs. Record who resolves the cases where the existing rules are silent.", "p089",14,
      [["Divide the work","assign"]]],
    check: ["Test the check itself","Test the check",
      "Could the test pass while the user’s problem persists? Construct an example that exposes the gap.", "p067",13,
      [["Verify the result","result"]]],
    coordination: ["Coordination tax","Coordination tax",
      "Trace work from product design through infrastructure. Measure the time spent waiting and find the handoff where the most context disappeared.", "p171",21,
      [["Revisit the process","purpose"]]],
    taste: ["Taste and judgment","Taste and judgment",
      "Learn what the customer values. Explain your intent clearly and take responsibility for the outcome.", "p051",18,
      [["Define the outcome","need"]]],
    flexibility: ["Intellectual flexibility","Intellectual flexibility",
      "Challenge your own assumptions. Be ambitious about what you try and selective about what you keep.", "p165",16,
      [["Reassess assumptions","premise"]]],
    curiosity: ["Curiosity","Curiosity",
      "If answers come faster than you can understand them, predict an outcome and test it yourself.", "p225",9,
      [["Resolve uncertainty","resolve"]]],
    simplicity: ["Simplicity","Simplicity",
      "With each new model, retest old workarounds. Keep the safeguards. Remove what no longer helps.", "p161",6,
      [["Start simple","single"]]]
  };
  const areas = {
    need: [82, 267, 474, 126],
    purpose: [635, 274, 570, 112],
    simplify: [1284, 267, 474, 126],
    defer: [82, 431, 474, 110],
    worth: [635, 428, 570, 116],
    options: [635, 634, 570, 104],
    single: [82, 631, 474, 110],
    parallel: [1284, 623, 474, 126],
    assign: [635, 787, 570, 110],
    limits: [635, 942, 570, 108],
    delegate: [82, 933, 474, 126],
    supervise: [1284, 933, 474, 126],
    trial: [635, 1100, 570, 106],
    premise: [635, 1293, 570, 104],
    reframe: [82, 1289, 474, 112],
    result: [635, 1443, 570, 104],
    retry: [1284, 1441, 474, 108],
    understand: [635, 1595, 570, 104],
    resolve: [82, 1593, 474, 108],
    support: [635, 1752, 570, 114],
    stop: [1284, 1755, 474, 108],
    authorize: [635, 1908, 570, 104],
    hold: [1284, 1906, 474, 108],
    release: [635, 2064, 570, 110],
    enable: [82, 2056, 474, 126],
    expand: [1284, 2056, 474, 126],
    rules: [82, 787, 474, 110],
    uncertainty: [1284, 787, 474, 110],
    check: [82, 1443, 474, 110],
    coordination: [82, 1830, 474, 165],
    taste: [82, 2270, 400, 156],
    flexibility: [509, 2270, 400, 156],
    curiosity: [941, 2270, 400, 156],
    simplicity: [1371, 2270, 400, 156]
  };
  const point = byId("point");
  const dialog = byId("overview");
  const back = byId("back");
  const trail = [];
  const phase = {};
  let current = "need";
  function stepButton(key, label, className = "") {
    const button = document.createElement("button");
    button.textContent = label;
    button.className = className;
    button.addEventListener("click", () => {
      if (dialog.open) dialog.close();
      go(key);
    });
    return button;
  }
  for (const [name,ids] of groups) {
    const group = document.createElement("optgroup");
    group.label = name;
    point.append(group);
    for (const id of ids) {
      phase[id] = name;
      group.append(new Option(points[id][1], id));
      const hit = stepButton(id, "");
      hit.dataset.point = id;
      hit.setAttribute("aria-label", points[id][0]);
      hit.title = points[id][0];
      const [x,y,w,h] = areas[id];
      hit.style.cssText = [
        "left:"+(100*x/1840)+"%", "top:"+(100*y/2450)+"%",
        "width:"+(100*w/1840)+"%", "height:"+(100*h/2450)+"%"
      ].join(";");
      byId("sheet").append(hit);
    }
  }
  function draw() {
    const [title,short,hint,cue,lesson,choices] = points[current];
    point.value = current;
    byId("phase").textContent = phase[current];
    byId("question").textContent = title;
    byId("hint").textContent = hint;
    const container = byId("choices");
    container.replaceChildren();
    for (const [label,target] of choices) {
      const button = stepButton(target,label,"choice");
      button.insertAdjacentHTML("beforeend",'<svg class="ico" aria-hidden="true"><use href="#arrow"/></svg>');
      container.append(button);
    }
    if (!choices.length) {
      container.innerHTML = '<a class="button primary" href="#brief">Write up the decision ↓</a>';
    }
    const number = String(lesson).padStart(2,"0");
    byId("related").innerHTML =
      '<a href="recording/index.html#'+cue+'">In the talk</a>' +
      '<a href="#lesson-'+number+'">Lesson '+number+'</a>' +
      '<a href="#brief">Project worksheet</a>' +
      '<a href="#decision-'+current+'">Link to step</a>';
    back.disabled = trail.length === 0;
    byId("restart").disabled = !trail.length && current === "need";
    document.querySelector("#sheet .selected")?.classList.remove("selected");
    byId("sheet").querySelector('[data-point="'+current+'"]').classList.add("selected");
    const diagram = byId("diagram");
    diagram.replaceChildren();
    function row() {
      const r = document.createElement("div");
      r.className = "diagram-row";
      diagram.append(r);
      return r;
    }
    if (trail.length) {
      const prior = trail[trail.length-1];
      const prev = document.createElement("button");
      prev.textContent = points[prior][1];
      prev.insertAdjacentHTML("afterbegin","<small>Previous</small>");
      prev.addEventListener("click", () => back.click());
      row().append(prev);
    }
    const here = document.createElement("button");
    here.className = "current";
    here.textContent = short;
    here.setAttribute("aria-current","step");
    here.title = "Locate this step in the full map";
    here.addEventListener("click", () => byId("full").click());
    row().append(here);
    function nextRows(branches) {
      const destinations = row();
      for (const [label,key] of branches) {
        const next = stepButton(key,points[key][1],["stop","retry","hold","defer"].includes(key) ? "terminal" : "");
        if (branches.length > 1) {
          const branch = document.createElement("small");
          branch.textContent = label;
          next.prepend(branch);
        }
        destinations.append(next);
      }
    }
    if (choices.length) nextRows(choices);
    if (!trail.length && choices.length === 1 && points[choices[0][1]][5].length) {
      nextRows(points[choices[0][1]][5]);
    }
  }
  function go(key, remember = true, focus = true) {
    if (remember && key !== current) trail.push(current);
    current = key;
    draw();
    if (focus) byId("question").focus({preventScroll:true});
    if (byId("walk").getBoundingClientRect().top < 66) byId("walk").scrollIntoView();
  }
  point.addEventListener("change", () => go(point.value,true,false));
  back.addEventListener("click", () => { if (trail.length) go(trail.pop(),false); });
  byId("restart").addEventListener("click", () => {
    trail.length = 0;
    go("need",false);
  });
  function zoom(enabled) {
    byId("sheet").classList.toggle("zoom",enabled);
    byId("zoom").textContent = enabled ? "Fit width" : "Zoom in";
    byId("sheet").querySelector(".selected").scrollIntoView({block:"center",inline:"center"});
  }
  byId("full").addEventListener("click", () => {
    dialog.showModal();
    zoom(false);
  });
  byId("zoom").addEventListener("click", () => zoom(!byId("sheet").classList.contains("zoom")));
  function fromHash() {
    const key = location.hash.match(/^#decision-([a-z]+)$/)?.[1];
    if (!Object.hasOwn(points, key)) return;
    if (current !== key) go(key);
    byId("walk").scrollIntoView();
  }
  window.addEventListener("hashchange", fromHash);
  byId("related").addEventListener("click", e => {
    if (e.target.closest('a[href^="#decision-"]')?.hash === location.hash) fromHash();
  });
  draw();
  fromHash();
})();
