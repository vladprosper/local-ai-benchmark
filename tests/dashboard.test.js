// Run with node --test tests/dashboard.test.js. No dependencies or model calls.
"use strict";
const assert = require("node:assert/strict");
const test = require("node:test");
const fs = require("node:fs");
const compare = require("../docs/score.js");
const raw = fs.readFileSync(require.resolve("../docs/example.js"),"utf8");
const data = JSON.parse(raw.slice(raw.indexOf("{"),raw.lastIndexOf("}")+1));
const rules = {weights:[1,1,1],arm:"base",floor:50,sources:true,format:false,deadline:null};
const run = settings => compare(data,{...rules,...settings});

test("Opening view and all combinations of optional checks", () => {
  const out = run();
  assert.deepEqual([out.original,out.passes,out.gained,out.lost],[11,23,12,0]);
  assert.deepEqual(out.models.map(m=>m.count),[8,6,3,3,3]);
  assert.deepEqual(out.models.map(m=>m.rank),[1,2,3,3,3]);
  assert.deepEqual(out.models.filter(m=>m.qualifies).map(m=>m.name),["Qwen3.5 9B"]);
  assert.equal(run({format:true}).passes,11);
  assert.equal(run({format:true,sources:false}).passes,12);
  assert.equal(run({sources:false}).passes,31);
  assert.equal(run().passes,23);
});

test("Zero-weight jobs and an exact threshold", () => {
  const refunds = run({weights:[0,1,0]});
  assert.equal(refunds.rows.length,30);
  assert.deepEqual(refunds.models.slice(0,2).map(m=>[m.name,m.baseline,m.score,m.qualifies]),
    [["Qwen3.5 4B",2,4,true],["Ministral 3 3B",2,3,true]]);
  const empty = run({weights:[0,0,0]});
  assert.equal(empty.rows.length,0);
  assert.equal(empty.models.length,0);
});

test("Weights change the leader, without changing raw counts", () => {
  const out = run({weights:[1,5,1]});
  assert.equal(out.models[0].name,"Qwen3.5 4B");
  assert.equal(out.passes,23);
  assert.equal(out.models[0].score,22);
  assert.equal(out.models[0].total,39);
  assert.equal(out.models[0].baseline,10);
});

test("No qualifiers, per-reply time cap and exact boundary", () => {
  assert.equal(run({floor:100}).models.filter(m=>m.qualifies).length,0);
  const none = run({deadline:0,floor:0});
  assert.equal(none.lost,11);
  assert.equal(none.models.filter(m=>m.qualifies).length,0);
  const fast = run({deadline:396.4});
  const granite = fast.models.find(m=>m.name.startsWith("Granite"));
  assert.equal(granite.count,2);
  assert.equal(fast.passes,fast.original+fast.gained-fast.lost);
  assert.equal(fast.rows.length,75);
});

test("Even medians and prompt conditions stay separate", () => {
  const sample = {...data, rows:[...data.rows, ...data.rows.map(r=>({...r,arm:"other",ms:100}))]};
  const out = compare(sample,{...rules,arm:"other"});
  assert.equal(out.rows.length,75);
  assert.equal(out.models[0].median,100);
  const refs = run({weights:[0,0,1]});
  const times = refs.rows.filter(r=>r.modelIndex === refs.models[0].index).map(r=>r.ms).sort((a,b)=>a-b);
  assert.equal(refs.models[0].median,(times[2]+times[3])/2);
});
