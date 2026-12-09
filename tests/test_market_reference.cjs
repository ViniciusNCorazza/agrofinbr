const assert=require("node:assert/strict"),fs=require("node:fs"),vm=require("node:vm");
const read=p=>fs.readFileSync("docs/"+p+".html","utf8").match(/<script>([\s\S]*?)<\/script>/)[1];
const load=p=>{const ctx={module:{exports:{}},Intl,Date,console};vm.runInNewContext(read(p),ctx);return ctx.module.exports;};
const core=p=>read(p).match(/\/\/ BEGIN MARKET REFERENCE v1[\s\S]*?\/\/ END MARKET REFERENCE v1/)[0];
assert.equal(core("safra"),core("pecuaria"));assert.equal(core("safra"),core("hedge"));
const ref=(...a)=>"#ref="+encodeURIComponent(JSON.stringify(a)),day="2026-12-08",c=load("safra"),b=load("pecuaria"),h=load("hedge");
const r=c.refDecode(ref("milho","MT","BRL/sc60kg","producer","weekly","conab_painel","2026-11-30","60"),day);
assert.equal(c.refTarget(r,"crop","kg").value,"1.000000");assert.equal(c.refTarget(r,"crop","t").value,"1000.000000");assert.equal(c.refTarget(r,"crop","sc").value,"60.000000");
assert.throws(()=>b.refTarget(r,"beef"));assert.throws(()=>h.refTarget(r,"hedge","CCM"));
const x=b.refDecode(ref("boi","MT","BRL/15kg","producer","weekly","conab_siagro","2026-10-02","329.33"),day);assert.equal(b.refTarget(x,"beef").value,"329.33");assert.throws(()=>c.refTarget(x,"crop","kg"));
const milk=b.refDecode(ref("leite","PR","BRL/L","producer","monthly","deral","2026-01-01","2.5"),day);assert.equal(b.refTarget(milk,"milkdetail").id,"milkdetail-price");
const ft=h.refDecode(ref("milho","CCMF27","BRL/sc60kg","future_settlement","daily","b3","2026-12-04","72.345"),day);assert.equal(h.refTarget(ft,"hedge","CCM").value,"72.35");assert.throws(()=>h.refTarget(ft,"hedge","BGI"));assert.throws(()=>c.refTarget(ft,"crop","sc"));
for(const a of [["milho","MT","BRL/sc60kg","producer","weekly","conab_painel","2026-02-30","60"],["milho","MT","BRL/sc60kg","producer","weekly","conab_painel","2027-01-01","60"],["milho","MT","BRL/sc60kg","producer","weekly","conab_painel","2026-11-30","0"],["milho","<script>","BRL/sc60kg","producer","weekly","conab_painel","2026-11-30","60"],["milho","CCMF25","BRL/sc60kg","future_settlement","daily","b3","2026-12-04","60"],["milho","CCMF27","BRL/sc60kg","producer","daily","b3","2026-12-04","60"]])assert.throws(()=>c.refDecode(ref(...a),day));
console.log("Market reference validation passed.");
const buy=b.refDecode(ref("boi_magro","MG","BRL/cabeca","producer","weekly","conab_siagro","2026-10-02","2750"),day);assert.equal(b.refTarget(buy,"buy").id,"beef-buy");
assert.throws(()=>b.refTarget(buy,"beef"));

for(const api of [c,b,h]){
 for(const a of [
  ["milho","CCMF27","BRL/sc60kg","future_settlement","daily","local","2026-12-04","60"],
  ["milho","CCMF00","BRL/sc60kg","future_settlement","daily","b3","1999-12-31","60"],
  ["milho","CCMF27","BRL/sc60kg","producer","daily","b3","2026-12-04","60"]
 ])assert.throws(()=>api.refDecode(ref(...a),day));
 assert.equal(api.refDecode(ref("milho","CCMF00","BRL/sc60kg","future_settlement","daily","b3","2000-01-01","60"),day).date,"2000-01-01");
}
