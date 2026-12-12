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


// A deterministic, independently generated suite: 64 cases with several
// components, both schema versions, decimal shocks and varied cash timing.
let seed=0xabc12345;
const rng=()=>{seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed;};
const centsText=ctx.module.exports.textCents;
const cases=[];
for(let i=0;i<64;i++){
 const modern=i%2===0,version=modern?"agrofinbr-project-v2":"agrofinbr-project-v1";
 const components=Array.from({length:1+i%5},(_,j)=>{
  const scope=["activity","credit","other","general"][j%4];
  const allowed={activity:[0,1],credit:[4,5],other:[2,3],general:[0,1,2,3,4,5]}[scope];
  const rows=Array.from({length:12},(_,m)=>Array.from({length:6},(_,k)=>centsText(allowed.includes(k)&&(rng()%4!==0)?BigInt(rng()%10000001):0n)));
  const part=["parte_"+j,scope,rows];
  if(modern)part.push(["credit","general"].includes(scope)&&j%2===1?centsText(BigInt(rng()%1000000)):"");
  return part;
 });
 const project=[version,[["2026-07",centsText(BigInt(rng()%10000001)),centsText(BigInt(rng()%5000001)),centsText(BigInt(rng()%110001)-10000n),centsText(BigInt(rng()%110001)-10000n),components]],[]];
 cases.push({p:project,r:analyze(project)});
}
const extreme=JSON.parse(JSON.stringify(legacy));extreme[1]=[["2026-12","1000000000000.00","0.01","1000.00","-100.00",[["fluxo","general",Array.from({length:12},()=>["999999999999.99","0.01","0.00","0.00","0.00","0.00"])]]]];
cases.push({p:extreme,r:analyze(extreme)});
console.log("Project cases:",JSON.stringify(cases,(_,v)=>typeof v==="bigint"?String(v):v));

const {applyDebt}=ctx.module.exports;
const schedule="mes,servico_divida,financiamentos_aportes\n"+Array.from({length:36},(_,i)=>[String(2026+Math.floor(i/12))+"-"+String(i%12+1).padStart(2,"0"),({11:"52000.00",23:"48000.00",35:"44000.00"})[i]||"0.00",i===0?"120000.00":"0.00"].join(",")).join("\n")+"\n";
const applied=applyDebt(p,"credito_1",schedule),integrated=analyze(applied);
assert.equal(integrated[0].base.closing,614000000000n);
assert.equal(integrated[1].base.totals[4],48000000000n);
assert.equal(integrated[1].knownFuture,4400000n);
assert.equal(JSON.stringify(applyDebt(applied,"credito_1",schedule)),JSON.stringify(applied));
assert.throws(()=>applyDebt(p,"safra_1",schedule));
const overlapping=JSON.parse(JSON.stringify(p));overlapping[1][1][0]="2026-12";assert.throws(()=>applyDebt(overlapping,"credito_1",schedule));

// One activity at a time. Verify timing separately from economic changes.
const {simulate,openPlan}=ctx.module.exports;
const baseCopy=JSON.stringify(p);
const params=["safra_1","-10","-20","5","7"];
const stressed=simulate(r[0],params);
assert.equal(stressed.tail,64800000n);
assert.equal(stressed.later[0].due,12);
assert.equal(stressed.trial.closing,-311000000000n);
assert.equal(stressed.parts[0].net,-52500000n);
assert.equal(stressed.parts[1].net,4800000n);
assert.equal(JSON.stringify(p),baseCopy);
const wrapper=["agrofinbr-comparison-v1",p,"2026-01",params];
assert.equal(JSON.stringify(openPlan(JSON.stringify(wrapper)).data),baseCopy);
for(const invalid of [["credito_1","0","0","0","0"],["safra_1","0","-101","0","0"],
 ["safra_1","1e2","0","0","1"],["safra_1","0","0","0","13"],["safra_1","0","0","0",2]]){
 assert.throws(()=>openPlan(JSON.stringify([...wrapper.slice(0,3),invalid])));
}
const variants=[];
for(let delay=0;delay<=12;delay++){
 const result=simulate(r[0],["leite_1","0","0","0",String(delay)]);
 assert.equal(result.tail,1000000n*BigInt(delay));
 assert.equal(result.trial.closing+result.tail*10000n,r[0].base.closing);
 for(const [i,m] of result.trial.months.entries()){
  assert.deepEqual(m.amounts.slice(1),r[0].base.months[i].amounts.slice(1));
 }
 const settings=["leite_1","-3,75","1.27","7.55",String(delay)];
 variants.push({settings,...simulate(r[0],settings)});
}
const tiny=JSON.parse(baseCopy);
tiny[1][0][5][0][2][5][0]="0.01";
assert.equal(simulate(analyze(tiny)[0],["safra_1","-50","0","0","12"]).tail,1n);
tiny[1][0][5][0][2][5][0]="900000000000.00";
assert.throws(()=>simulate(analyze(tiny)[0],["safra_1","20","0","0","0"]));
console.log("Activity scenarios: "+JSON.stringify(variants,(_,v)=>typeof v==="bigint"?String(v):v));
