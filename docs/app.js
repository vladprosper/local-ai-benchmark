"use strict";

const $ = id => document.getElementById(id);
const data = benchmarkData;
const el = (tag, cls, text) => {
  const node = document.createElement(tag);
  if (cls) node.className = cls;
  if (text !== undefined) node.textContent = text;
  return node;
};
const pct = (n, d) => (100 * n / d).toFixed(1).replace(/\.0$/, "") + "%";
const seconds = ms => (ms / 1000).toFixed(2) + " s";
const number = (n, noun) => n + " " + noun + (n === 1 ? "" : "s");
let pageSize = 8, result;

$("dataset").textContent = data.label + "  /  " + number(data.models.length,"model") +
  "  /  " + number(data.tasks.length,"task");
$("origin").textContent = data.origin;
$("sourceDetails").append(el("p","",data.description));
for (const id of data.arms) $("arm").add(new Option(id,id));
$("armBox").hidden = data.arms.length === 1;
$("model").add(new Option("All models",""));
data.models.forEach((m,i) => $("model").add(new Option(m.name,String(i))));
$("task").add(new Option("All active tasks",""));
data.tasks.forEach(t => $("task").add(new Option(t.id + " · " + t.title,t.id)));

const weights = data.jobs.map((job,i) => {
  const row = el("div","weight"), label = el("button","text",job);
  const range = el("input"), out = el("output");
  range.type = "range";
  range.min = 0; range.max = 5; range.value = 1;
  range.id = "weight" + i;
  range.setAttribute("aria-label",job);
  label.title = "Only " + job;
  label.onclick = () => {
    weights.forEach((w,k) => w.value = i === k ? 1 : 0);
    render();
  };
  out.setAttribute("for", range.id);
  row.append(label,range,out);
  $("weights").append(row);
  return range;
});

function rules() {
  return {
    sources: $("sources").checked, format: $("format").checked,
    floor: Number($("floor").value), arm: $("arm").value,
    deadline: $("deadline").value ? Number($("deadline").value) : null,
    weights: weights.map(input => Number(input.value))
  };
}

function modelRow(m, floor) {
  const row = el("button","line modelrow");
  const name = el("span","modelname");
  name.append(el("span","rank",m.rank),el("span","",m.name));
  const graph = el("span","graph"), track = el("span","track");
  const bar = el("span","bar"), marker = el("span","marker");
  bar.style.width = pct(m.score, m.total);
  marker.style.left = pct(m.baseline, m.total);
  const target = el("span","target");
  target.style.left = floor + "%";
  if (floor > 0) track.append(target);
  track.append(bar, marker);
  graph.append(track,el("strong","",pct(m.score,m.total)));
  const passes = el("span","passes",m.count + "/" + m.n);
  const time = el("span","time",seconds(m.median));
  row.append(name, graph, passes, time);
  const detail = el("span","status " + (m.qualifies ? "met" : ""),
    m.qualifies ? "Qualifies" : m.count ? "Below minimum" : "No passes");
  name.append(detail);
  row.title = m.tag + " · Original weighted score " + pct(m.baseline,m.total) + " · Inspect replies";
  row.setAttribute("aria-label", [m.name, detail.textContent, "Rank " + m.rank,
    "Score " + pct(m.score,m.total), "Original " + pct(m.baseline,m.total),
    passes.textContent + " replies passed", "Median " + time.textContent,"Inspect replies"].join(". "));
  row.onclick = () => inspect(String(m.index), "");
  return row;
}

function stat(id, n, total) {
  $(id).replaceChildren(document.createTextNode(String(n)),el("small",""," / " + total));
}

function render() {
  const r = rules();
  result = compare(data,r);
  const {models,rows,passes,original,gained,lost} = result;
  const eligible = models.filter(m => m.qualifies);
  const empty = !rows.length;
  $("mode").textContent = empty ? "No tasks" : !r.sources && !r.format ? "Values only" :
    !r.format ? "Flexible format" : !r.sources ? "Optional sources" : "Strict checks";
  $("target").textContent = r.floor + "%";
  $("goal").textContent = r.floor + "% minimum";
  $("goal").hidden = !r.floor;
  weights.forEach(input => input.nextElementSibling.value = input.value + "×");
  data.tasks.forEach((task,i) => {
    const op = $("task").options[i+1];
    op.disabled = !r.weights[task.jobIndex];
    if (op.disabled && op.selected) $("task").value = "";
  });
  stat("original",original,rows.length);
  stat("current",passes,rows.length);
  stat("qualified",eligible.length,data.models.length);
  $("rankingRows").replaceChildren(...models.map(m => modelRow(m,r.floor)));
  $("message").textContent = empty ? "Give at least one job a positive weight to compare models." :
    !eligible.length ? "No model qualifies. Inspect the failed checks before changing your rules." : "";
  $("message").hidden = !!eligible.length;
  const active = data.jobs.filter((_,i) => r.weights[i] > 0);
  $("note").textContent = empty ? "Weights apply to each reply in a workload." :
    (active.length === data.jobs.length ? "All workloads" : active.join(" · ")) +
    " · Counts and medians are unweighted. Select a model to inspect its replies.";
  const changes = gained+lost;
  $("delta").textContent = empty ? "No replies selected" : changes ?
    (changes === 1 ? "1 reply changed status" : changes + " replies changed status") :
    "No pass decisions changed";
  $("summary").textContent = empty ? "Restore a workload or reset the dashboard." :
    changes ? (gained + " gained a pass · " + lost + " lost a pass") :
    "Compare the original checks with your rules on each reply.";
  $("inspect").textContent = changes ? "Review changes ↓" : "Review replies ↓";
  $("inspect").disabled = empty;
  pageSize = 8;
  renderEvidence();
}

function reply(r) {
  const card = el("article","reply"), heading = el("div","replyhead");
  const changed = r.pass !== r.accepted;
  const badge = el("span","badge" + (r.pass ? " yes" : ""),
    changed ? (r.pass ? "Fail → Pass" : "Pass → Fail") : (r.pass ? "Pass" : "Fail"));
  heading.append(el("strong","",data.models[r.modelIndex].name),badge,
    el("small","",r.case + " · Trial " + r.repeat + " · " + r.ms + " ms"));
  const marks = el("div","marks");
  for (const [check,label,required] of [["values","Values",true],["sources","Sources",$("sources").checked],
      ["format","Format",$("format").checked],["inTime","Time",!!$("deadline").value]]) {
    if (check === "inTime" && !required) continue;
    marks.append(el("span",required && !r[check] ? "missing" : "",
      label + (r[check] ? " ✓" : " ×") + (required ? "" : " (optional)")));
  }
  if (r.reason !== "stop") marks.append(el("span","missing","Stopped · " + r.reason));
  const t = r.task, more = el("details"), records = el("ul");
  t.records.forEach(x => records.append(el("li","",x)));
  more.append(el("summary","","Question, records and answer key"),el("p","",t.question),records,
    el("pre","",t.values.join(" | ") + " | [" + t.sources.join(", ") + "]"),el("p","",t.reason));
  card.append(heading,el("pre","",r.answer || "(empty reply)"),marks,more);
  return card;
}

function renderEvidence() {
  const model = $("model").value, task = $("task").value, status = $("status").value;
  const filtered = result.rows.filter(r => (!model || String(r.modelIndex) === model) &&
    (!task || r.case === task) && (!status || {
      changed: r.pass !== r.accepted, gain: r.pass && !r.accepted,
      loss: !r.pass && r.accepted, pass: r.pass, fail: !r.pass
    }[status]));
  $("count").textContent = filtered.length ?
    "Showing " + Math.min(pageSize,filtered.length) + " of " + filtered.length + " matching replies" :
    "No replies match these filters and rules.";
  $("answers").replaceChildren(...filtered.slice(0,pageSize).map(reply));
  $("more").hidden = pageSize >= filtered.length;
}

function filter(model,status) {
  $("model").value = model; $("status").value = status; $("task").value = "";
  pageSize = 8;
  renderEvidence();
}
function inspect(model,status) {
  filter(model,status);
  $("evidenceTitle").focus({preventScroll:true});
  $("evidence").scrollIntoView();
}
function reset(strict) {
  $("sources").checked = true; $("format").checked = strict;
  $("deadline").value = ""; $("floor").value = strict ? 0 : 50;
  weights.forEach(w => w.value = 1);
  $("arm").selectedIndex = 0;
  render();
  filter("","");
}
$("reset").onclick = () => reset(false);
$("strict").onclick = () => reset(true);
$("inspect").onclick = () => inspect("", result.gained + result.lost ? "changed" : "");
$("help").onclick = () => $("guide").showModal();
$("advanced").onclick = () => {
  const show = $("advanced").getAttribute("aria-expanded") !== "true";
  $("advanced").setAttribute("aria-expanded",String(show));
  $("advanced").textContent = "Time, minimum score & weights " + (show ? "−" : "+");
};
$("clear").onclick = () => filter("","");
$("more").onclick = () => {pageSize += 8; renderEvidence();};
document.querySelectorAll("aside input,aside select").forEach(x => x.oninput = render);
document.querySelectorAll(".filters select").forEach(x => x.onchange = () => {pageSize = 8; renderEvidence();});
reset(false);
