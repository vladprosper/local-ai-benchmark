"use strict";

// The browser only combines checks. The Python scorer remains authoritative.
function compare(data, rules) {
  const {weights, sources, format, deadline, floor, arm} = rules;
  const tasks = new Map(data.tasks.map(t => [t.id, t]));
  const selected = data.rows.filter(r => r.arm === arm && weights[tasks.get(r.case).jobIndex] > 0);
  const rows = selected.map(r => {
    const task = tasks.get(r.case);
    const inTime = deadline === null || r.ms <= deadline;
    const pass = r.values && (!sources || r.sources) && (!format || r.format) && inTime;
    return {...r, task, pass, inTime, weight: weights[task.jobIndex]};
  });
  const passes = rows.filter(r => r.pass).length;
  const original = rows.filter(r => r.accepted).length;
  const gained = rows.filter(r => r.pass && !r.accepted).length;
  const lost = rows.filter(r => !r.pass && r.accepted).length;
  const models = [];
  for (const [index, model] of data.models.entries()) {
    const block = rows.filter(r => r.modelIndex === index);
    if (!block.length) continue;
    const sum = key => block.reduce((n, r) => n + (!key || r[key] ? r.weight : 0), 0);
    const total = sum(), score = sum("pass"), baseline = sum("accepted");
    const times = block.map(r => r.ms).sort((a,b) => a-b);
    const n = block.length;
    const median = (times[Math.floor(n/2)] + times[Math.floor((n-1)/2)]) / 2;
    models.push({index, ...model, n, median, count: block.filter(r => r.pass).length,
      score, baseline, total, qualifies: score > 0 && 100 * score >= floor * total});
  }
  // Every model has the same trial schedule. Use integer comparisons for ties.
  models.sort((a,b) => b.score - a.score);
  models.forEach((m,i) => {
    m.rank = i && m.score === models[i-1].score ? models[i-1].rank : i+1;
  });
  return {models, rows, passes, original, gained, lost};
}

if (typeof module !== "undefined") module.exports = compare;
