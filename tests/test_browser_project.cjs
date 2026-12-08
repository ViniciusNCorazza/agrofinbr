const assert=require("node:assert/strict"),fs=require("node:fs"),path=require("node:path"),vm=require("node:vm"),crypto=require("node:crypto");
const html=fs.readFileSync(path.join(__dirname,"../docs/projeto.html"),"utf8"),script=html.match(/<script>([\s\S]*?)<\/script>/)[1],ctx={module:{exports:{}}};vm.runInNewContext(script,ctx);
const {analyze,parseProject,makeExample,replaceComponent,budgetCsv,readBudget,conabCsv}=ctx.module.exports;
const p=makeExample(),r=analyze(p);
assert.equal(r[0].base.closing,614000000000n);
assert.equal(r[0].base.min,-255000000000n);
assert.equal(r[0].base.minMonth,5);assert.equal(r[1].base.closing,200000000000n);
assert.equal(JSON.stringify(parseProject(JSON.stringify(p))),JSON.stringify(p));
const part=p[1][0][5][0];assert.equal(JSON.stringify(replaceComponent(p,"2026-01",part)),JSON.stringify(p));
const raw=budgetCsv(r[0].rows),parsed=readBudget(raw);
assert.equal(parsed[5][0],"910000.00");
for(const bad of ["{}","[]","[null,null,null]","[".repeat(10000)])assert.throws(()=>parseProject(bad));
const invalid=JSON.parse(JSON.stringify(p));invalid[1][0][5][0][2][0][4]="1.00";assert.throws(()=>analyze(invalid));
const ref="fonte,produto,safra,uf,produtividade,levantamento,data_publicacao\nconab,soja,2025/26,MG,3600.5,12,2026-09-01\n";
assert.equal(conabCsv(ref)[0][4],"3600.5");assert.throws(()=>conabCsv(ref.replace("2026-09-01","2026-02-30")));
assert.ok(html.includes("script-src 'sha256-"+crypto.createHash("sha256").update(script,"utf8").digest("base64")+"'"));
assert.ok(html.includes("connect-src 'none'"));assert.ok(html.includes("form-action 'none'"));
assert.ok(!/\b(?:innerHTML|fetch|XMLHttpRequest|localStorage|sessionStorage|sendBeacon)\b/.test(script));
console.log("Project reference:",JSON.stringify({p,r},(_,v)=>typeof v==="bigint"?String(v):v));
console.log("Project: bounded schema, exact aggregation, period independence, local reference contract, CSP and replacement passed.");

const duplicate=JSON.parse(JSON.stringify(p));const copy=JSON.parse(JSON.stringify(duplicate[1][0][5][0]));copy[0]="safra_duplicada";duplicate[1][0][5].push(copy);
assert.match(ctx.module.exports.componentWarnings(analyze(duplicate)[0].components)[0],/Fluxos idênticos/);
const general=JSON.parse(JSON.stringify(p));general[1][0][5][0][1]="general";
assert.match(ctx.module.exports.componentWarnings(analyze(general)[0].components)[0],/Orçamento geral/);

const {upgrade,formatMicro}=ctx.module.exports;
assert.equal(r[0].knownFuture,9200000n);
assert.deepEqual(Array.from(r[0].unknownFuture),["credito_2"]);
const legacy=JSON.parse(JSON.stringify(p));legacy[0]="agrofinbr-project-v1";for(const period of legacy[1])for(const part of period[5])part.pop();
assert.equal(analyze(legacy)[0].knownFuture,0n);
assert.deepEqual(Array.from(analyze(upgrade(legacy))[0].unknownFuture),["credito_1","credito_2"]);
const tails=JSON.parse(JSON.stringify(p));tails[1][0][5][3][3]="0.00";
assert.equal(analyze(tails)[0].unknownFuture.length,0);
assert.equal(analyze(tails)[0].base.closing,r[0].base.closing);
for(const bad of ["1.00\n","1.00\r","-1.00","1000000000001.00",null,false]){
 const test=JSON.parse(JSON.stringify(p));test[1][0][5][1][3]=bad;assert.throws(()=>analyze(test));
}
assert.equal(formatMicro(132999999999998680000n),"R$ 132.999.999.999.998,68");
assert.equal(formatMicro(-5000n),"-R$ 0,01");
assert.equal(formatMicro(-4999n),"R$ 0,00");
