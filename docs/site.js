(() => {
  const byId = id => document.getElementById(id);
  const menu = document.querySelector(".menu");
  function toggle(open) {
    menu.setAttribute("aria-expanded",String(open));
    byId("nav").classList.toggle("open",open);
  }
  menu.addEventListener("click",() => toggle(menu.getAttribute("aria-expanded") === "false"));
  document.addEventListener("click",e => {
    if (!menu.contains(e.target)) toggle(false);
  });
  document.addEventListener("keydown",e => {
    if (e.key === "Escape" && byId("nav").classList.contains("open")) {
      toggle(false);
      menu.focus();
    }
  });
  document.querySelectorAll("dialog").forEach(dialog => {
    dialog.addEventListener("click",e => {
      const bounds = dialog.getBoundingClientRect();
      if (e.target === dialog && (e.clientX < bounds.left || e.clientX > bounds.right ||
          e.clientY < bounds.top || e.clientY > bounds.bottom)) dialog.close();
    });
  });
  const brief = byId("brief");
  const questions = [
    ["What outcome would matter, and to whom?", "Name the person and the change they would notice."],
    ["Why was this project shelved?", "Which constraint put the work out of reach?"],
    ["What changed?", "What’s now cheaper or easier to do?"],
    ["What still costs time or money?", "Consider support, access, review and maintenance."],
    ["What’s the smallest useful experiment?", "Include an alternative to building anything new."],
    ["What independent check would you trust?", "Name an input, the required result and a failure case."],
    ["Who owns it and what can they spend?", "Give a name, time limit, budget and approval boundary."],
    ["When will you stop or change direction?", "Which observation would change your decision?"]
  ];
  const fields = questions.map(([question,hint],i) => {
    const label = document.createElement("label");
    label.textContent = question;
    const input = document.createElement("textarea");
    input.placeholder = hint;
    input.name = "answer-" + (i+1);
    input.maxLength = 160;
    input.rows = 2;
    label.append(input);
    byId("fields").append(label);
    return {question,input};
  });
  function panel() {
    if (location.hash === "#brief") {
      brief.open = true;
      brief.scrollIntoView();
    }
  }
  window.addEventListener("hashchange",panel);
  document.querySelectorAll('a[href="#brief"]').forEach(a => a.addEventListener("click",() => {brief.open = true;}));
  byId("walk").addEventListener("click",e => {
    if (e.target.closest('a[href="#brief"]')) brief.open = true;
  });
  panel();

  byId("download").addEventListener("click",() => {
    const lines = ["# Project brief",""];
    for (const {question,input} of fields) {
      const value = input.value.trim();
      lines.push("## "+question,"",value.replace(/[\\`*_[\]<>#]/g,"\\$&"),"");
    }
    const blob = new Blob([lines.join("\n")],{type:"text/markdown;charset=utf-8"});
    const anchor = document.createElement("a");
    anchor.download = "project-brief.md";
    anchor.href = URL.createObjectURL(blob);
    anchor.click();
    setTimeout(() => URL.revokeObjectURL(anchor.href),30000);
  });
  function prepare() {
    const paper = byId("paper");
    paper.replaceChildren();
    const heading = document.createElement("h1");
    heading.textContent = "Project brief";
    paper.append(heading);
    for (const {question,input} of fields) {
      const prompt = document.createElement("h2");
      prompt.textContent = question;
      const reply = document.createElement("p");
      reply.textContent = input.value.trim();
      paper.append(prompt,reply);
    }
  }
  window.addEventListener("beforeprint", prepare);
  byId("print").addEventListener("click",() => window.print());

  const months = byId("months");
  const scale = m => 2 ** (m / 3.61);
  const point = m => [32 + 438*m/12,176 - 16*scale(m)];
  function segment(end) {
    const points = Array.from({length:end*10+1},(_,i) => point(i/10).join(" "));
    return "M"+points.join("L");
  }
  byId("curve").setAttribute("d",segment(12));
  function project() {
    const m = Number(months.value);
    const [x,y] = point(m);
    byId("factor").value = scale(m).toFixed(1)+"×";
    byId("span").value = m + (m === 1 ? " month" : " months");
    byId("elapsed").setAttribute("d",segment(m));
    byId("dot").setAttribute("cx",x);
    byId("dot").setAttribute("cy",y);
    byId("guide").setAttribute("d","M"+x+" "+y+"V174");
    months.style.setProperty("--fill",(100*m/12)+"%");
    months.setAttribute("aria-valuetext",byId("span").value+", "+byId("factor").value+" task length");
  }
  months.addEventListener("input",project);
  project();
})();
