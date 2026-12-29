const assert=require("node:assert/strict"),fs=require("node:fs"),path=require("node:path"),vm=require("node:vm"),crypto=require("node:crypto");
const html=fs.readFileSync(path.join(__dirname,"../docs/projeto.html"),"utf8"),script=html.match(/<script>([\s\S]*?)<\/script>/)[1],ctx={module:{exports:{}}};vm.runInNewContext(script,ctx);
const {analyze,parseProject,makeExample,replaceComponent,budgetCsv,readBudget,conabCsv}=ctx.module.exports;
// Keep the draft in its own tab when consulting another tool or the manual.
const editor=html.slice(html.indexOf("<main"),html.indexOf("<footer>"));
const outLinks=Array.from(editor.matchAll(/<a [^>]*href="[^"#][^"]*"[^>]*>[^<]+<\/a>/g),m=>m[0]);
assert.equal(outLinks.length,8);
for(const link of outLinks){
 assert.match(link,/target="_blank"/);
 assert.match(link,/rel="noopener noreferrer"/);
 assert.match(link,/outra aba/);
}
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

{
 const {previewActivity,activityImpacts,simulate}=ctx.module.exports;
 // The same monthly BRL contract on both standalone exporters, including year rollover.
 const load=name=>{
  const body=fs.readFileSync(path.join(__dirname,"../docs/"+name+".html"),"utf8");
  const env={module:{exports:{}}};
  vm.runInNewContext(body.match(/<script>([\s\S]*?)<\/script>/)[1],env);
  return env.module.exports.activityDocument;
 };
 const generate=load("safra");
 assert.equal(generate.toString(),load("pecuaria").toString());
 const example=Array.from({length:12},()=>({receipts:8000000n,operating:5000000n}));
 const file=generate("leite","2026-07",example);
 const base=["agrofinbr-project-v2",[["2026-07","0.00","0.00","0.00","0.00",[]]],[]];
 const first=previewActivity(base,"2026-07",file);
 assert.equal(first.next[1][0][5].length,1);
 assert.equal(first.months[6][0],"2027-01");
 assert.equal(base[1][0][5].length,0);
 assert.equal(first.after.closing,360000000000n);
 const second=previewActivity(first.next,"2026-07",file);
 assert.equal(second.replace,true);
 assert.equal(JSON.stringify(second.next),JSON.stringify(first.next));
 assert.equal(previewActivity(first.next,"2026-07",file,"2").warnings.length,1);
 for(const wrong of [file.replace("BRL","USD"),file.replace("2027-06","2027-05"),
   file.replace("leite","__proto__"),file.replace("50000.00","-1.00"),file.replace("80000.00","NaN")])
  assert.throws(()=>previewActivity(base,"2026-07",wrong));
 const clash=JSON.parse(JSON.stringify(base));
 clash[1][0][5].push(["leite","credit",example.map(()=>Array(6).fill("0.00")),"0.00"]);
 assert.throws(()=>previewActivity(clash,"2026-07",file));
 const check=[{p,r},...cases,{p:first.next,r:analyze(first.next)}];
 const impacts=check.map(({r})=>r.map(period=>{
  const items=activityImpacts(period);
  for(const {code,drop} of items){
   if(drop===null)continue;
   const gap=n=>simulate(period,[code,centsText(-n),"0","0","0"]).trial.reserveGap;
   assert.equal(gap(drop),0n);
   if(drop<10000n)assert.ok(gap(drop+1n)>0n);
  }
  return items;
 }));
 assert.equal(impacts.at(-1)[0][0].drop,3750n);
 console.log("Activity impacts:",JSON.stringify(impacts.slice(0,-1),(_,v)=>typeof v==="bigint"?String(v):v));
}

// Original monthly receipts are the only sources available to the ledger.
const {reconcile,exposureCsv,exposureMonths}=ctx.module.exports;
const reconciliationCases=[];
const reconciliationUnits=vm.runInNewContext("Object.keys(saleUnits)",ctx);
console.log("Reconciliation units:",JSON.stringify(reconciliationUnits));
assert.equal(reconciliationUnits.length,72);
for(const unit of reconciliationUnits){
 const size=unit==="milho_sc60"?450:unit==="boi_arroba"?330:0;
 for(const scenario of ["fixed","free","mixed","advances","loss"]){
  const quantity=size||100,booked=scenario==="free"?0:quantity,total=scenario==="mixed"||scenario==="advances"||scenario==="loss"?quantity*2:quantity;
  const prior=scenario==="advances"?[["2026-01","1500.00"],["2026-04","-2500.90"]]:[];
  const future=size&&total>booked?["1","60.00",scenario==="loss"?"80.00":"55.00","10.45","2026-06",prior]:[];
  const sale=["sale","safra_1","2026-06","lote",unit,total+".00",booked+".00",booked?"75.01":"",booked?"2026-07":"",
   total>booked?"52.99":"",total>booked?"2026-06":"",future];
  const transfer=["internal","leite_1","2026-01","safra_1","8500.00"];
  const plan=["agrofinbr-reconciliation-v1",p,"2026-01",[sale,transfer]];
  const result=reconcile(plan);
  assert.equal(result.rows[0][1],9750000n);
  assert.equal(result.removed[5],90000000n);
  assert.ok(ctx.module.exports.openPlan(JSON.stringify(plan)).entries);
  reconciliationCases.push({plan,result,exposure:exposureCsv(result)});
  for(const invalid of [[...plan[3],sale],[transfer,transfer],[["internal","leite_1","2026-01","leite_1","1.00"]],
      [["internal","leite_1","2026-01","safra_1","10000.01"]]]){
   assert.throws(()=>reconcile([...plan.slice(0,3),invalid]));
  }
  if(!size&&scenario==="free"){
   const withFuture=[...sale.slice(0,-1),["1","60.00","55.00","10.00","2026-06",[]]];
   assert.throws(()=>reconcile([...plan.slice(0,3),[withFuture]]),/Futuro incompatível/);
  }
  if(future.length){
   for(const bad of [["2",...future.slice(1)],[...future.slice(0,5),[["2026-06","1.00"]]]])
    assert.throws(()=>reconcile([...plan.slice(0,3),[[...sale.slice(0,-1),bad]]]));
  }
 }
}
{
 // Both contracts settle in March. A zero net adjustment can hide a cash outflow.
 const activity=(code,i)=>{
  const months=Array.from({length:12},()=>Array(6).fill("0.00"));
  months[i][0]="100000.00";
  return [code,"activity",months,""];
 };
 const base=[p[0],[["2026-01","3000.00","1000.00","0.00","0.00",[activity("graos",3),activity("corte",4)]]],[]];
 const sales=[
  ["sale","graos","2026-04","milho","milho_sc60","1000.50","100.00","65.00","2026-02","60.00","2026-05",
   ["2","68.00","70.00","10.00","2026-03",[["2026-01","-5000.00"]]]],
  ["sale","corte","2026-05","boi","boi_arroba","500.00","100.00","250.00","2026-02","200.00","2026-03",
   ["1","280.00","265.00","10.00","2026-03",[["2026-01","5000.00"]]]]
 ];
 const scenario=()=>{
  const plan=["agrofinbr-reconciliation-v1",base,"2026-01",JSON.parse(JSON.stringify(sales))];
  const result=reconcile(plan),exposure=exposureCsv(result);
  reconciliationCases.push({plan,result,exposure});
  return exposureMonths(result);
 };
 const months=scenario();
 assert.equal(months[0].received,500000n);assert.equal(months[0].paid,500000n);
 assert.equal(months[0].cumulative,0n);assert.equal(months[0].extra,0n);
 assert.equal(months[2].received,318000n);assert.equal(months[2].paid,6000n);
 assert.equal(months[2].events.find(e=>e.kind==="livre").uncovered,7000n);
 assert.equal(months[4].events[0].uncovered,50n);
 assert.equal(months[4].close,17165000n);assert.equal(months[4].physical,16853000n);
 sales[1][11][5][0][0]="2026-02";
 const later=scenario();
 assert.equal(later[0].extra,300000n);assert.equal(later[0].close,-200000n);
 assert.equal(later[11].close,months[11].close);
 sales[0][11][5][0][1]="-1820.00";
 const settled=scenario();
 assert.equal(settled[2].events.find(e=>e.lot==="milho").amount,0n);
 assert.equal(settled[11].close,months[11].close);
}
console.log("Reconciliations:",JSON.stringify(reconciliationCases,(_,v)=>typeof v==="bigint"?String(v):v));

// Four production units, different calendars, loan cent allocation,
// collateral, two deliveries and three receipts. All examples are synthetic.
const {guidePlan}=ctx.module.exports;
const guide=["agrofinbr-guide-v1","own",[
 ["soja","30.00","60.00","120.00","5000.00","unit"],
 ["milho","20.00","100.00","60.00","84000.00","total"],
 ["corte","100.00","18.00","300.00","4750.00","unit"],
 ["leite","120000.00","","2.50","2.00","unit"]
],["10.00","5.00"],["2026-07","30000.00","10000.00",[
 ["soja","2027-03","2026-10"],["milho","2027-05","2026-12"],
 ["corte","2027-02","2026-08"],["leite","all","all"]
],["150000.00","2026-09","165000.01","2027-04","3"],["10000.00","2026-08"],["12000.00","2026-11","10000.00","2027-05"]],
[["soja","1800.00","1400.00",[["2027-03","900.00","120.00","60000.00","150000.00"],["2027-04","200.00","125.00","45000.00","0.00"],["2027-05","0.00","","12000.00","0.00"]]]]];
const guideResult=guidePlan(guide);
assert.equal(guideResult.items[0].floor,8334n);
assert.equal(guideResult.tracking[0].due,1600000n);
assert.equal(guideResult.tracking[0].free,40000n);
assert.equal(guideResult.tracking[0].remaining,30000n);
assert.equal(guideResult.tracking[0].stored,70000n);
assert.equal(guideResult.base.debt[9],5500001n);
assert.equal(guideResult.base.held[11],200000n);
for(const change of [
 x=>x[2].push(x[2][0]),x=>x[2][0][0]="invalid",x=>x[2][2][1]="1.10",
 x=>x[2][1][2]="0.00",x=>x[2][3][2]="1.00",x=>x[3][1]="100.01",
 x=>x[4][1]="1e3",x=>x[4][3][0][1]="2027-07",x=>x[4][4][4]="4",
 x=>x[4][6][2]="12000.01",x=>x[4][6][3]="2026-10",x=>x[4][4][1]="2027-05",
 x=>x[5][0][1]="1000.00",x=>x[5][0][2]="900.00",x=>x[5][0][3][1][0]="2027-03",
 x=>x[5][0][3][0][3]="108000.01",x=>x[5][0][3][2][2]="1.00",x=>x[5].push(x[5][0]),
 x=>x[4]=[],x=>x[2][0][1]="1000000000000.00",x=>x[2][0][1]=[1],x=>x[0]=""
]){
 const invalid=structuredClone(guide);change(invalid);assert.throws(()=>guidePlan(invalid));
}
const guides=[];
for(let i=0;i<24;i++){
 const data=structuredClone(guide);
 data[2][0][1]=(10.11+i).toFixed(2);data[2][0][2]="51.05";
 data[2][3][1]=(240.23+i).toFixed(2);
 data[3]=[(i*1.11).toFixed(2),(i*2.41).toFixed(2)];
 data[4][3][2][1]=i%2?"all":"2027-02";
 if(i%3===1)data[4][6]=[];
 if(i%3===2)data[4][6]=["5000.00","2026-07","0.00",""];
 if(i%2)data[4][4]=[];
 if(i%4)data[4][5]=[];
 guides.push({data,result:guidePlan(data)});
}
// Combined changes affect the stress calendar only. Include both feeding bases.
for(let i=0;i<24;i++){
 const data=structuredClone(guides[i].data);
 data[2][2].push(null,null,[["3000.00","1500.11","","249.89",""],null]);
 const milk=data[2][3];
 if(i%2){
  milk[4]="100.01";milk[5]="total";
  milk.push(null,null,[["75.00","25.01","","",""],null]);
 }else milk.push(null,null,[["1.01","0.99","","",""],null]);
 data[3].push(i? (i*3.77).toFixed(2):"100.00");
 if(i===1)data[3][1]="100.00";
 const result=guidePlan(data);
 const base=structuredClone(data);base[3].pop();
 const unchanged=guidePlan(base);
 for(const key of ["base","project","tracking","sales","cost"])assert.deepEqual(result[key],unchanged[key]);
 if(i===1)assert.equal(result.items[3].scenario.floor,null);
 guides.push({data,result});
}
for(const mutate of [p=>p[3][2]="0.00",p=>p[3][2]="-1.00",p=>p[3][2]="100.01",p=>p[3].push("1.00"),
 p=>p[2][3].length=6,p=>{p[2][2][8][0]=["4750.00","","","",""];}]){
 const data=structuredClone(guides[24].data);mutate(data);assert.throws(()=>guidePlan(data));
}
const {marginsCsv,marginComparison,quoteCoverage,fundingCsv}=ctx.module.exports;
const combinedGuide=JSON.parse(fs.readFileSync(path.join(__dirname,"../scripts/evaluation/integrado.json"),"utf8"));
const examples=JSON.parse(script.match(/const guideExamples=(.*);/)[1]);
assert.deepEqual(Object.keys(examples).sort(),["arroz","estoque","fazenda","integrado","laranja-pr","revenda","soja-pr"]);
for(const [name,data] of Object.entries(examples)){
 assert.equal(data[1],"demo");
 assert.deepEqual(data,JSON.parse(fs.readFileSync(path.join(__dirname,"../scripts/evaluation",name+".json"),"utf8")));
 guidePlan(data);
}
guides.push({data:combinedGuide,result:guidePlan(combinedGuide)});
// October already contributes to the November maximum. A later recovery
// must neither withdraw the money nor count the same deficit twice.
const combinedResult=guides.at(-1).result;
assert.deepEqual([...combinedResult.base.funding],[0n,0n,0n,0n,220000n,530000n,...Array(7).fill(0n)]);
assert.deepEqual([...combinedResult.stress.funding],[0n,0n,0n,0n,2580000n,1120000n,...Array(7).fill(0n)]);
const openingGap=structuredClone(combinedGuide);
openingGap[4][1]="9999.99";
guides.push({data:openingGap,result:guidePlan(openingGap)});
assert.equal(guides.at(-1).result.base.funding[0],1n);
const exportedFunding=fundingCsv(combinedGuide);
assert.ok(exportedFunding.startsWith("\uFEFForigem;inicio;cenario;corte_faturas;momento;"));
assert.equal(exportedFunding.trimEnd().split("\r\n").length,27);
assert.ok(exportedFunding.includes("demo;2026-07;previsto;;2026-11;2500,00;10000,00;7500,00;5300,00;7500,00;10000,00;12000,00;0,00;0,00;0,00;0,00\r\n"));
assert.ok(exportedFunding.includes("demo;2026-07;simulado;;2026-12;-26200,00;10000,00;36200,00;0,00;37000,00;10800,00;12000,00;0,00;10,00;5,00;20,00\r\n"));
const flat=structuredClone(combinedGuide);
flat[3]=[];flat[2].length=1;flat[4]=["2026-07","100.00","100.01",[["soja","2027-05","2027-05"]],[],[],[]];
assert.deepEqual([...guidePlan(flat).base.funding],[1n,...Array(12).fill(0n)]);
assert.equal(fundingCsv(flat).trimEnd().split("\r\n").length,14);
flat[4][2]="100.00";
assert.ok(guidePlan(flat).base.funding.every(n=>n===0n));
flat[4]=[];
assert.throws(()=>fundingCsv(flat),/calendário/);
const {paymentOptions,paymentCsv}=ctx.module.exports;
assert.throws(()=>paymentCsv(flat,1,""),/calendário/);
for(const n of [0,1.5,13,NaN])assert.throws(()=>paymentCsv(combinedGuide,n,""));
for(const raw of ["0","-1","100.001","0,1;"])assert.throws(()=>paymentCsv(combinedGuide,1,raw));
const offers=paymentOptions(combinedResult,combinedGuide,3);
assert.equal(offers.length,2);
assert.equal(offers[0].windows[0].shortfall,750000n);
assert.equal(offers[0].windows[0].binding,4);
assert.equal(offers[0].windows[6].limit,590000n);
assert.equal(offers[0].windows[8].before,750000n);
assert.equal(offers[0].windows[8].limit,2906901n);
assert.equal(offers[1].windows[8].limit,134584n);
assert.equal(offers[1].windows[8].binding,11);
const atLimit=paymentCsv(combinedGuide,3,"1345,84");
assert.equal(atLimit.trimEnd().split("\r\n").length,21);
assert.ok(atLimit.includes("demo;simulado;;2027-03;2027-05;3;10000,00;1345,84;2027-06;37000,00;0,00;1345,84;4037,52;sim\r\n"));
assert.ok(paymentCsv(combinedGuide,3,"1345.85").includes(";1345,85;4037,55;nao\r\n"));
assert.equal(paymentCsv(combinedGuide,12,"").trimEnd().split("\r\n").length,3);
const oranges=JSON.parse(fs.readFileSync(path.join(__dirname,"../scripts/evaluation/laranja-pr.json"),"utf8"));
const orangePlan=guidePlan(oranges);
guides.push({data:oranges,result:orangePlan});
assert.deepEqual([orangePlan.sales,orangePlan.cost,orangePlan.items[0].floor,orangePlan.base.gap],
 [16537500n,15000000n,44445n,1000000n]);
assert.equal(marginComparison(orangePlan).rows[0].base.yieldNeeded,3062n);
assert.match(marginsCsv(oranges),/;laranja;laranja_t;ha;10,00;previsto;.*;337,50;490,00;165375,00;150000,00;15375,00;/);
const oilseeds=["agrofinbr-guide-v1","demo",[
 ["mamona","10.00","14.67","120.00","1350.00","unit",["29","2025"]],
 ["canola","5.00","27.56","110.50","12000.00","total",["43","2025"]],
 ["girassol","20.00","30.08","99.00","2500.00","unit",["51","2025"]]
],["11.25","5.00"],["2026-07","80000.00","10000.00",[
 ["mamona","2027-02","2026-08"],["canola","2026-11","2026-08"],["girassol","2027-05","2026-12"]
],[],[],[]],[]];
guides.push({data:oilseeds,result:guidePlan(oilseeds)});
for(const [code] of oilseeds[2]){
 assert.ok(marginsCsv(oilseeds).includes(";"+code+";"+code+"_sc60;ha;"));
 assert.equal(quoteCoverage(code,0n).length,0);
}
for(const change of [a=>a[0]="laranja_industria",a=>a[0]="laranja_in_natura",a=>a[3]="0.49",
 a=>a[2]="33.76",a=>a[7][2]="local",a=>a[7].pop()]){
 const draft=structuredClone(oranges);change(draft[2][0]);assert.throws(()=>guidePlan(draft));
}
for(const entry of guides){
 entry.windows={base:[],stress:[]};
 for(let count=1;count<=12;count++){
  const [base,stress]=paymentOptions(entry.result,entry.data,count);
  entry.windows.base.push(base.windows);
  entry.windows.stress.push((stress||base).windows);
 }
 entry.comparison=marginComparison(entry.result);
 entry.csv=marginsCsv(entry.data);
}
const farmExample=JSON.parse(fs.readFileSync(path.join(__dirname,"../scripts/evaluation/fazenda.json"),"utf8"));
farmExample[3].push("20.00");
const mixedExample=marginComparison(guidePlan(farmExample));
assert.equal(mixedExample.trough,7);
assert.equal(mixedExample.leaders.join(),"leite");
assert.deepEqual(Array.from(mixedExample.rows,m=>[m.base.margin,m.scenario.margin,m.loss,m.throughTrough]),[
 [6600000n,3468000n,3132000n,0n],[3600000n,1860000n,1740000n,0n],[6000000n,-750000n,6750000n,4500000n]
]);
assert.ok(marginsCsv(farmExample).includes("leite;leite_l;litro;120000,00;simulado;10,00;5,00;20,00;114000,00;2,25;256500,00;264000,00;-7500,00;-2,92;-0,06;2,32;67500,00;2027-02;45000,00;;;;;;-2,84;117333,34;;;\r\n"));
const tiedPlan=["agrofinbr-guide-v1","own",["soja","milho"].map(code=>[code,"2.00","2.00","1.00","1.01","total"]),["0.00","100.00"],[],[]];
const tie=marginComparison(guidePlan(tiedPlan));
assert.equal(tie.leaders.join(),"soja,milho");
assert.equal(tie.rows[0].scenario.perScale,-51n);
assert.equal(tie.rows[0].scenario.rate,null);
assert.equal(tie.rows[0].throughTrough,null);
tiedPlan[3]=[];
assert.equal(marginComparison(guidePlan(tiedPlan)).leaders.length,0);
assert.ok(!marginsCsv(tiedPlan).includes(";simulado;"));

// Use the Market snapshot as an independent source of state and price pairs.
const marketCtx={module:{exports:{}},TextEncoder};
const marketHtml=fs.readFileSync(path.join(__dirname,"../docs/mercado.html"),"utf8");
vm.runInNewContext(marketHtml.match(/<script>([\s\S]*?)<\/script>/)[1],marketCtx);
const {weeklyPrice}=ctx.module.exports;
const {SNAPSHOT,SUPPLEMENTAL}=marketCtx.module.exports;
let pointsChecked=0,seriesChecked=0;
for(const [product,uf,unit,,,source,points] of [...SNAPSHOT[1],...SUPPLEMENTAL[1]]){
 const code=({boi:"corte",cafe_robusta:"canephora",feijao_generico:"feijao",laranja_generica:"laranja"})[product]||product;
 if(!["corte","leite","canephora","arroz","mandioca","soja","milho","trigo","cafe","cana","feijao","sorgo","laranja"].includes(code))continue;
 const prices=points.map(([,price])=>Math.round(Number(price)*(unit==="BRL/kg"?100000:100)));
 for(const [i,[day]] of points.entries()){
  const quote=source==="conab_siagro"?[uf,day]:[uf,day,source];
  assert.equal(weeklyPrice(code,quote),(prices[i]/100).toFixed(2));
  for(const floor of [prices[i],prices[i]+1]){
   const coverage=quoteCoverage(code,BigInt(floor),uf).find(x=>x.source===source);
   assert.equal(coverage.count,prices.length);
   assert.equal(coverage.covered,prices.filter(x=>x>=floor).length);
  }
 }
 pointsChecked+=prices.length;seriesChecked++;
}
assert.deepEqual([pointsChecked,seriesChecked],[9668,197]);
assert.equal(weeklyPrice("laranja",["SE","2026-02-02","conab_painel"]),"485.00");
assert.throws(()=>weeklyPrice("laranja",["RS","2026-02-02","conab_painel"]));
assert.equal(quoteCoverage("laranja",44445n,"PR")[0].covered,48);
assert.equal(quoteCoverage("aveia",0n).length,0);
assert.equal(weeklyPrice("mandioca",["RJ","2026-11-30","conab_painel"]),"1365.00");
assert.equal(weeklyPrice("leite",["PR","2026-11-30","conab_painel"]),"2.63");
assert.equal(weeklyPrice("laranja",["RS","2026-12-14","conab_painel"]),"370.00");
assert.throws(()=>weeklyPrice("laranja",["RS","2026-12-21","conab_painel"]));
assert.equal(weeklyPrice("mandioca",["AC","2026-06-01","conab_painel"]),"1285.00");
assert.equal(weeklyPrice("arroz",["MA","2026-11-30","conab_painel"]),"85.75");
const regionalPlan=JSON.parse(fs.readFileSync(path.join(__dirname,"../scripts/evaluation/soja-pr.json"),"utf8"));
assert.equal(regionalPlan[1],"demo");
assert.equal(guidePlan(regionalPlan).sales,8424000n);
assert.match(marginsCsv(regionalPlan),/;PR;2026-12-07;conab_painel;0,29;598,30;59,83;;2026-12-29\r\n$/);
const legacyPlan=structuredClone(regionalPlan);
legacyPlan[2][0][3]="142.04";legacyPlan[2][0][7]=["MT","2026-10-02"];
assert.match(marginsCsv(legacyPlan),/;MT;2026-10-02;conab_siagro;[^\r]+;2026-12-29\r\n$/);
for(const quote of [["PR","2026-12-07"],["PR","2026-12-07",null],["PR","2026-12-07","conab_painel",0],
 ["PR","2026-12-07","conab_siagro"],["PR","2026-12-07","=formula"],["MT","2026-10-02","conab_painel"]]){
 assert.throws(()=>weeklyPrice("soja",quote));
}
for(const [product,state] of [["arroz","RS"],["milho","MT"]]){
 assert.throws(()=>weeklyPrice(product,[state,"2026-12-07","conab_painel"]));
}
// The MG corn revision must not silently change the price in an older plan.
{
 const preserved=["agrofinbr-guide-v1","own",[["milho","10.00","100.00","57.00","5000.00","unit",null,["MG","2026-12-07","conab_painel"]]],[],[],[]];
 assert.equal(weeklyPrice("milho",preserved[2][0][7]),"58.80");
 assert.equal(guidePlan(preserved).sales,5700000n);
 assert.match(marginsCsv(preserved),/;2026-12-15\r\n$/);
 preserved[2][0][3]="57.01";
 assert.throws(()=>guidePlan(preserved));
 preserved[2][0][3]="58.20";
 assert.equal(guidePlan(preserved).sales,5820000n);
 assert.match(marginsCsv(preserved),/;2026-12-22\r\n$/);
 preserved[2][0][3]="58.80";
 assert.equal(guidePlan(preserved).sales,5880000n);
 assert.match(marginsCsv(preserved),/;2026-12-29\r\n$/);
}
// Simulate a revised week and a discontinued PAM series in an isolated edition.
{
 const saved=structuredClone(combinedGuide);
 assert.deepEqual(examples.integrado,saved);
 const original=JSON.stringify(saved),next={module:{exports:{}}};
 vm.runInNewContext(script,next);
 vm.runInNewContext(`
  referenceData().EDITIONS.splice(0,3,"2027-01-01","simulation",[["2026-12-14","previous",{
    "soja|conab_painel|PR|2026-12-07":"140.40","soja|pam|41|2025":"60.76","leite|conab_painel|PR|2026-11-30":"2.67"
  }]]);
  priceBooks("soja").conab_painel.PR["2026-12-07"]="145.00";
  delete referenceData().YIELDS.soja["41"];
 `,next);
 const updated=next.module.exports;
 assert.equal(updated.guidePlan(saved).sales,40570704n);
 assert.match(updated.marginsCsv(saved),/;59,83;2026-12-14;2026-12-14/);
 assert.equal(JSON.stringify(saved),original);
 saved[2][0][2]="60.77";
 assert.throws(()=>updated.guidePlan(saved));
 saved[2][0][2]="60.76";
 saved[2][0][3]="140.41";
 assert.throws(()=>updated.guidePlan(saved));
 saved[2][0][3]="145.00";
 assert.equal(updated.guidePlan(saved).sales,40850200n);
}
regionalPlan[2][0][3]="140.41";
assert.throws(()=>marginsCsv(regionalPlan));
console.log("Guided cases:",JSON.stringify(guides,(_,v)=>typeof v==="bigint"?String(v):v));

const {regionalYield,minimumOutput,dairyHistory}=ctx.module.exports;
const {yieldCoverage,yieldCsv}=ctx.module.exports;
assert.equal(yieldCoverage("laranja","41",3062n).base,8);
assert.equal(yieldCoverage("canola","43",2756n).count,1);
assert.equal(regionalYield("canola","43","2024"),null);
assert.equal(regionalYield("mamona","51","2022"),null);
assert.equal(regionalYield("girassol","51","2025"),"30.08");
assert.equal(regionalYield("algodao_caroco","1","2025"),"4610.44");
assert.equal(regionalYield("milho_verde","1","2025"),"9345.24");
assert.equal(regionalYield("milho_verde","1","2024"),null);
assert.equal(regionalYield("algodao_pluma","1","2025"),null);
assert.equal(regionalYield("tomate","1","2025"),"73423.57");
assert.throws(()=>weeklyPrice("milho_verde",["MG","2026-12-07","conab_painel"]));
const pamPr=yieldCoverage("soja","41",5983n,6648n);
assert.deepEqual([pamPr.base,pamPr.scenario,pamPr.count],[4,0,10]);
assert.deepEqual(Array.from(pamPr.years.filter(([,v])=>v>=5983n),x=>x[0]),["2017","2020","2023","2025"]);
assert.equal(yieldCoverage("cafe","32",3000n).base,1);
assert.equal(yieldCoverage("canephora","32",3000n).base,8);
assert.equal(yieldCoverage("soja","28",0n).count,0);
const pamCsv=yieldCsv(combinedGuide,"soja","41").trimEnd().split("\r\n");
assert.equal(pamCsv.length,11);
assert.match(pamCsv[10],/^demo;soja;IBGE PAM;\d{4}-\d{2}-\d{2};41;Paraná;2025;140,40;126,36;84000,00;10,00;soja_sc60;60,76;59,83;sim;66,48;nao$/);
const pamGaps=yieldCsv(combinedGuide,"soja","25").trimEnd().split("\r\n");
assert.equal(pamGaps.filter(x=>x.endsWith(";soja_sc60;;59,83;;66,48;")).length,9);
assert.ok(pamGaps[7].endsWith(";2022;140,40;126,36;84000,00;10,00;soja_sc60;25,23;59,83;nao;66,48;nao"));
const pamNoPrice=structuredClone(combinedGuide);
pamNoPrice[3][0]="100.00";
assert.ok(yieldCsv(pamNoPrice,"soja","41").includes(";2025;140,40;0,00;84000,00;10,00;soja_sc60;60,76;59,83;sim;;\r\n"));
const pamNoShock=structuredClone(combinedGuide);
pamNoShock[3]=[];
assert.ok(yieldCsv(pamNoShock,"soja","41").includes(";2025;140,40;;84000,00;10,00;soja_sc60;60,76;59,83;sim;;\r\n"));
for(const [code,place] of [["leite","41"],["soja","28"],["soja","=1"],["milho","41"],["soja","41;"]])
 assert.throws(()=>yieldCsv(combinedGuide,code,place));
assert.throws(()=>yieldCsv(regionalPlan,"soja","41")); // mismatched price above
assert.equal(dairyHistory("31").at(-1).liters,"3398.31");
assert.equal(dairyHistory("31").length,52);
assert.equal(dairyHistory("99").length,0);
assert.equal(minimumOutput(8400000n,14040n,1000n,"soja").yieldNeeded,5983n);
assert.equal(minimumOutput(155n,0n,100n,"milho").yieldNeeded,null);
assert.equal(minimumOutput(0n,0n,100n,"milho").yieldNeeded,0n);
assert.equal(minimumOutput(10000n,199n,150n,"leite").yieldNeeded,null);
assert.equal(minimumOutput(1n,100n,50n,"soja").yieldNeeded,1n);
assert.equal(tie.rows[0].scenario.returnPct,-10000n);
console.log("PPM values:",JSON.stringify(Object.fromEntries(["1",...Object.keys(vm.runInNewContext("referenceData().PLACES",ctx))].map(k=>[k,dairyHistory(k)]))));
assert.equal(regionalYield("cafe","31","2025"),"23.73");
assert.equal(regionalYield("cafe","31","2009"),null);
assert.equal(regionalYield("cafe","99","2025"),null);
assert.equal(regionalYield("cafe","31","2025\n"),null);
const coffee=["agrofinbr-guide-v1","own",[["cafe","10.00","23.73","1800.00","300000.00","total",["31","2025"]]],[],[],[]];
assert.equal(guidePlan(coffee).sales,42714000n);
coffee[2][0][2]="23.74";assert.throws(()=>guidePlan(coffee));
const partial=structuredClone(guide);partial[4][4][2]="50000.00";assert.throws(()=>guidePlan(partial));

// Synthetic receivables. Two invoices in March, one opening balance, one
// prepayment and one sale whose second instalment falls outside the plan.
const bills=[
 ["1","2027-03","900.00","120.00","",[
  ["2027-03","60000.00",[["2027-03","40000.00"],["2027-04","10000.00"]]],
  ["2027-05","48000.00",[["2027-04","8000.00"]]]]],
 ["2","2027-03","200.00","125.00","",[["2027-04","25000.00",[["2027-04","10000.00"]]]]],
 ["3","","","","5000.00",[["2026-06","5000.00",[["2026-07","3000.00"],["2027-04","2000.00"]]]]]
];
const invoiced=structuredClone(guide);
invoiced[0]="agrofinbr-guide-v2";
invoiced.push("2027-04");
invoiced[5]=[["soja","1800.00","1400.00",[],bills]];
const firstReview=guidePlan(invoiced),ledger=firstReview.tracking[0].ledger;
const billedFunding=fundingCsv(invoiced).trimEnd().split("\r\n");
assert.equal(billedFunding.length,40);
assert.equal(billedFunding.filter(row=>row.includes(";com_faturas;2027-04;")).length,13);
const remainingOffers=paymentCsv(invoiced,2,"1,00").trimEnd().split("\r\n").slice(1);
assert.equal(remainingOffers.length,3);
assert.ok(remainingOffers.every(row=>row.includes(";2027-04;2027-05;2027-06;2;")));
assert.ok(remainingOffers[2].includes(";com_faturas;"));
assert.throws(()=>paymentCsv(invoiced,3,"1"),/conferidos/);
assert.equal(ledger.due,6500000n);
assert.equal(ledger.overdue,2500000n);
assert.equal(ledger.future,4000000n);
assert.equal(ledger.beyond,0n);
assert.equal(ledger.delivered,110000n);
assert.equal(ledger.received,7300000n);
assert.equal(firstReview.invoiceCash.closing-firstReview.base.closing,-10300000n);
assert.equal(firstReview.project[1][0][5][0][2][8][0],"216000.00");
assert.equal(firstReview.invoiceProject[1][0][5][0][2][8][0],"40000.00");
const file=ctx.module.exports.invoiceCsv(firstReview);
assert.equal(file.split("\r\n").length,6);
assert.match(file,/soja;1;2027-03;2;2027-05;48000,00;8000,00;40000,00;A vencer/);
assert.match(file,/soja;3;Saldo inicial;1;2026-06;5000,00;5000,00;0,00;Quitada/);
for(const mutate of [
 (b,x)=>x.pop(),(b,x)=>x[6]="2026-06",(b,x)=>x[6]="2027-07",
 (b,x)=>x[5][0][3].push(["2027-03","1.00","1.00","1.00","0.00"]),
 (b,x)=>x[5][0][2]="1099.99",b=>b.splice(0),b=>b.push(b[0]),b=>b[0][0]="=1+1",
 b=>b[0][1]="2027-05",b=>b[1][5][0][0]="2027-02",b=>b[0][5][1][0]="2027-03",
 b=>b[0][5][1][1]="47999.99",b=>b[0][5][1][1]="48000.01",b=>b[0][5][0][2][1][1]="20000.01",
 b=>b[0][5][0][2][1][0]="2027-03",b=>b[0][5][0][2][1][0]="2027-05",
 b=>b[0][5][0][2][0][0]="2027-02",b=>b[0][5][0][2][0][1]="0.00",
 b=>b[2][2]="1.00",b=>b[2][5][0][2][0][0]="2026-06",b=>b[2][4]=[5000],
 b=>b[1][5][0][2][0][1]="25000.01",b=>b[1][5][0][2][0][1]="-1.00",
 b=>b[1][5][0][2][0][1]="1e2",b=>b[0][5]=[],b=>b.push(...Array(24).fill(b[0]))
]){
 const x=structuredClone(invoiced);mutate(x[5][0][4],x);assert.throws(()=>guidePlan(x));
}
const invoiceCases=[];
for(let n=0;n<12;n++){
 const data=structuredClone(invoiced),lines=data[5][0][4];
 lines[0][5][1][0]=n%2?"2027-07":"2027-05";
 lines[1][5][0][2][0][1]=(10000+0.01*n).toFixed(2);
 if(n%3===1)data[6]="2027-06";
 if(n%3===2)data[4][6]=[];
 if(n%2)data[5].push(["milho","1.00","1.00",[],[
  ["1","2026-07","0.50","100.01","",[["2026-08","50.01",[]]]]
 ]]);
 data[5].push(["leite","100.00","80.00",[["2026-07","10.00","2.50","20.00","0.00"]]]);
 const result=guidePlan(data);
 assert.equal(result.invoiceCash.closing,result.invoiceCash.balances[11]);
 assert.equal(result.tracking[0].ledger.beyond,n%2?4000000n:0n);
 assert.equal(result.tracking.at(-1).due,500n);
 invoiceCases.push({data,result});
}
console.log("Invoice cases:",JSON.stringify(invoiceCases,(_,v)=>typeof v==="bigint"?String(v):v));

// Synthetic July-to-June handover. A paid instalment disappears without
// renumbering the next one. A paid opening balance must not carry again.
const {closingBalances,attachBalances}=ctx.module.exports;
const closeData=structuredClone(invoiced);
closeData[6]="2027-06";
closeData[5][0][4][0][5][1][0]="2027-08";
assert.throws(()=>closingBalances(invoiced),/último mês/);
assert.throws(()=>closingBalances(guide),/faturas/);
const closeYear=closingBalances(closeData);
assert.equal(closeYear.total,6500000n);
assert.equal(closeYear.next,"2027-07");
assert.equal(closeYear.transfer[1].length,3);
const carryOnly=["agrofinbr-guide-v3","own",[],["0.00","0.00"],
 ["2027-07","5000.00","2000.00",[],[],[],[]],[],"2027-06",closeYear.transfer];
const openReview=guidePlan(carryOnly);
assert.equal(openReview.sales,0n);
assert.equal(openReview.base.closing,500000n);
assert.equal(openReview.invoiceCash.closing,4500000n);
assert.equal(openReview.tracking[0].ledger.overdue,2500000n);
assert.equal(openReview.tracking[0].ledger.future,4000000n);
assert.equal(openReview.tracking[0].ledger.delivered,undefined);
const newCrop=["agrofinbr-guide-v1","own",[["soja","10.00","50.00","100.00","10000.00","total"]],[],
 ["2027-07","5000.00","2000.00",[["soja","2028-02","2027-12"]],[],[],[]],[]];
const added=attachBalances(newCrop,closingBalances(closeData));
assert.equal(guidePlan(newCrop).invoiceProject,undefined);
assert.equal(guidePlan(added).sales,5000000n);
assert.equal(guidePlan(added).invoiceCash.closing,8500000n);
added[6]="2027-07";
added[7][1][1][6].push(["2027-07","10000.00"]);
const repeated=attachBalances(added,closingBalances(closeData));
assert.equal(repeated,added);
assert.equal(guidePlan(repeated).invoiceCash.closing,8500000n);
assert.match(ctx.module.exports.invoiceCsv(guidePlan(added)),/soja;1;Plano 2026-07;2;2027-08;40000,00;10000,00;30000,00/);
added[6]="2027-08";
assert.equal(guidePlan(added).invoiceCash.closing,5500000n);
assert.equal(guidePlan(added).tracking[0].due,5500000n);
const changedSource=structuredClone(closeData);
changedSource[5][0][4][1][5][0][2][0][1]="10000.01";
assert.throws(()=>attachBalances(added,closingBalances(changedSource)),/outra conferência/);
const other=structuredClone(newCrop);other[1]="demo";
assert.throws(()=>attachBalances(other,closeYear),/fictícios/);
other[1]="own";other[4][0]="2027-08";
assert.throws(()=>attachBalances(other,closeYear),/destino/);
for(const change of [
 (r,x)=>x[4]=[],(r,x)=>x[7][0]="2027-05",(r,x)=>x[6]="2028-07",
 r=>r.push(r[0]),r=>r.length=0,r=>r[0][0]="2026-06",r=>r[0][0]="2027-07",
 r=>r[0][1]="__proto__",r=>r[0][2]="=2+3",r=>r[0][3]="13",r=>r[0][3]=1,
 r=>r[1][4]="2027-03",r=>r[1][5]="0.00",r=>r[1][6][0][1]="40000.01",
 r=>r[1][6][0][0]="2027-06",r=>r[1][6][0][0]="2027-09",
 (r,x)=>x[5].push(["soja","0.00","0.00",[],[["4","","","","1.00",[["2027-01","1.00",[]]]]]])
]){
 const bad=structuredClone(added);change(bad[7][1],bad);assert.throws(()=>guidePlan(bad));
}
const closedAgain=structuredClone(added);
closedAgain[6]="2028-06";
closedAgain[7][1][0][6].push(["2028-01","10000.00"]);
const third=closingBalances(closedAgain);
assert.equal(third.total,4500000n);
assert.equal(third.transfer[1][0][3],"2");
assert.equal(third.transfer[1][0][0],"2026-07");
assert.equal(third.transfer[1][0][6].length,0);
closedAgain[7][1][1][6].push(["2028-02","30000.00"]);
closedAgain[7][1][2][6].push(["2028-06","15000.00"]);
assert.throws(()=>closingBalances(closedAgain),/quitadas/);
const rolloverCases=[];
for(let m=0;m<12;m++){
 const source=structuredClone(closeData);
 const date=k=>new Date(Date.UTC(2027,6+k,1)).toISOString().slice(0,7);
 source[5][0][4][0][5][1][0]=date(m+1);
 const current=attachBalances(newCrop,closingBalances(source));
 current[6]=date(m);
 current[7][1][1][6].push([date(m),(100.01+27.35*m).toFixed(2)]);
 current[7][1][0][6].push([date(0),"9999.99"]);
 if(m%2)current[5]=[["soja","500.00","400.00",[],[
  ["1","2027-07","400.00","130.00","",[["2027-08","52000.00",[["2027-07","29999.99"]]]]]
 ]]];
 rolloverCases.push({source,current,result:guidePlan(current)});
}
console.log("Yearly cases:",JSON.stringify(rolloverCases,(_,v)=>typeof v==="bigint"?String(v):v));

// Check a full ledger and the last valid year without building a huge DOM.
const many=structuredClone(carryOnly);
many[7][1]=Array.from({length:240},(_,i)=>["2026-07","soja",String(i+1),"1","2027-09","0.01",[]]);
assert.equal(guidePlan(many).invoiceCash.closing,500240n);
many[7][1].push(["2026-07","soja","241","1","2027-09","0.01",[]]);
assert.throws(()=>guidePlan(many),/240/);
const finalYear=structuredClone(carryOnly);
finalYear[4][0]="2199-01";
finalYear[6]="2199-12";
finalYear[7]=["2198-12",[["2198-01","soja","2","1","2199-01","100.00",[]]]];
assert.equal(guidePlan(finalYear).tracking[0].ledger.overdue,10000n);
assert.throws(()=>closingBalances(finalYear),/2199/);
const monthlyWithPrior=structuredClone(newCrop);
monthlyWithPrior[5]=[["soja","500.00","50.00",[["2027-07","20.00","120.00","0.00","10.00"]]]];
const mixed=guidePlan(attachBalances(monthlyWithPrior,closeYear));
assert.equal(mixed.tracking[0].due,240000n);
assert.equal(mixed.tracking[1].due,6500000n);
assert.equal(mixed.invoiceCash.closing,8500000n);

// Fixed-price deliveries. Two instalments for a single delivery, one later
// shipment, a spot sale and a paid opening balance all share an activity.
const contracted=structuredClone(invoiced);
contracted[0]="agrofinbr-guide-v4";
contracted[5][0][4].push(["4","2027-04","200.00","120.00","",[["2027-06","24000.00",[]]]]);
contracted[5][0].push([["17","soja_sc60","1200.00","120.00",[["1","1"],["4","2"]]]]);
const fixedReview=guidePlan(contracted),deal=fixedReview.tracking[0].contracts[0];
assert.equal(deal.delivered,110000n);
assert.equal(deal.remaining,10000n);
assert.equal(deal.billed,13200000n);
assert.equal(deal.received,5800000n);
assert.equal(deal.due,7400000n);
assert.equal(fixedReview.tracking[0].due,8900000n);
assert.equal(fixedReview.invoiceCash.closing-firstReview.invoiceCash.closing,2400000n);
const linkedFile=ctx.module.exports.invoiceCsv(fixedReview);
assert.match(linkedFile,/situacao;contrato;entrega\r\n/);
assert.equal(linkedFile.split(";17;1\r\n").length,3);
assert.match(linkedFile,/24000,00;A vencer;17;2\r\n/);
assert.match(linkedFile,/15000,00;Vencida;;\r\n/);
for(const change of [
 (c,r,x)=>x[0]="agrofinbr-guide-v2", (c,r,x)=>x.push([]),
 (c,r)=>r[5]=[], (c,r)=>r[5]=null, (c,r)=>r[5].push(c),
 c=>c[0]="=2+2", c=>c[1]="milho_sc60", c=>c[2]="1099.99", c=>c[2]="1200.01",
 c=>c[3]="119.99", c=>c[4]=[], c=>c[4][0][0]="3", c=>c[4][0][0]="77",
 c=>c[4][1][1]="1", c=>c[4][0][1]="-5", c=>c[4][0][1]=1, c=>c[4][0][1]="1\n",
 c=>c[4][1][0]="1", (c,r)=>r[5].push(["18","soja_sc60","900.00","120.00",[["1","3"]]])
]){
 const x=structuredClone(contracted),row=x[5][0];
 change(row[5][0],row,x);assert.throws(()=>guidePlan(x));
}
// A duplicate shipment billed under another invoice still fits the total
// quantity sold and the contract. Only the delivery reference exposes it.
const twice=structuredClone(contracted);
twice[5][0][4].push(["5","2027-04","100.00","120.00","",[["2027-06","12000.00",[]]]]);
twice[5][0][5][0][4].push(["5","2"]);
assert.throws(()=>guidePlan(twice),/entrega único/);
twice[5][0][5][0][4][2][1]="3";
assert.equal(guidePlan(twice).tracking[0].contracts[0].remaining,0n);
const handover=structuredClone(contracted);
handover[6]="2027-06";
assert.equal(closingBalances(handover).total,8900000n);
assert.equal(closingBalances(handover).pending,true);
const withPrior=structuredClone(rolloverCases[1].current);
withPrior[0]="agrofinbr-guide-v4";
withPrior[5][0].push([["17","soja_sc60","400.00","130.00",[["1","1"]]]]);
const noPrior=withPrior.slice(0,7);
const merged=attachBalances(noPrior,closeYear);
assert.equal(merged[0],"agrofinbr-guide-v4");
assert.equal(guidePlan(merged).tracking[0].contracts[0].billed,5200000n);
assert.equal(guidePlan(withPrior).invoiceCash.closing,rolloverCases[1].result.invoiceCash.closing);
const contractCases=[];
for(let n=0;n<12;n++){
 const data=structuredClone(contracted),row=data[5][0];
 // Some contracts span two deliveries in one month, others span months.
 if(n%2)row[4][3][1]="2027-03";
 row[4][3][5][0][2].push(["2027-04",(700.25*n+0.01).toFixed(2)]);
 if(n%3===1)data[6]="2027-06";
 if(n%3===2)row[4][3][5][0][0]="2027-07";
 if(n%2)row[5].push(["18","soja_sc60","200.00","125.00",[["2","1"]]]);
 // An independent activity with the same IDs and half-cent rounding.
 data[5].push(["milho","5.00","2.00",[],[
  ["1","2026-07","0.50","100.01","",[["2026-08","50.01",[]]]]
 ],[["17","milho_sc60","2.00","100.01",[["1","1"]]]]]);
 const result=guidePlan(data);
 const plain=structuredClone(data);plain[0]="agrofinbr-guide-v2";
 for(const record of plain[5])record.pop();
 const unlinked=guidePlan(plain);
 assert.deepEqual(result.invoiceProject,unlinked.invoiceProject);
 assert.deepEqual(result.invoiceCash,unlinked.invoiceCash);
 contractCases.push({data,result});
}
console.log("Contract cases:",JSON.stringify(contractCases,(_,v)=>typeof v==="bigint"?String(v):v));

// A contract can outlive the previous year's last payment. Carry its open
// quantity and shipment references without adding a sale, stock or cash.
const allPaid=structuredClone(handover);
for(const invoice of allPaid[5][0][4])for(const part of invoice[5])part[2]=[["2027-06",part[1]]];
const physicalOnly=closingBalances(allPaid),both=closingBalances(handover);
assert.equal(physicalOnly.total,0n);
assert.equal(physicalOnly.transfer[1].length,0);
assert.equal(both.transfer[1].length,4);
assert.deepEqual(physicalOnly.transfer[2],both.transfer[2]);
const openPhysical=["agrofinbr-guide-v5","own",[],["0.00","0.00"],
 ["2027-07","5000.00","2000.00",[],[],[],[]],[],"2027-06",physicalOnly.transfer];
// A signed contract can still await its first shipment at year-end.
const waiting=structuredClone(handover),pendingRow=waiting[5][0];
pendingRow[2]="1200.00";pendingRow[4]=[];pendingRow[5][0][4]="pending";
const reserved=guidePlan(waiting),locked=reserved.tracking[0];
assert.equal(locked.free,60000n);
assert.equal(locked.contracts[0].remaining,120000n);
assert.equal(locked.billed+locked.received+locked.due+locked.delivered,0n);
assert.equal(reserved.base.closing,guidePlan(handover).base.closing);
assert.equal(reserved.base.closing-reserved.invoiceCash.closing,21600000n);
const toShip=closingBalances(waiting);
assert.equal(toShip.total,0n);
assert.equal(toShip.transfer[2][0][6],"pending");
const firstShipment=structuredClone(openPhysical);
firstShipment[7]=toShip.transfer;
assert.equal(guidePlan(firstShipment).invoiceCash.closing,500000n);
firstShipment[6]="2027-07";
firstShipment[7][2][0][7].push(["1",["1","2027-07","60.00","120.00","",[["2027-08","7200.00",[]]]]]);
const shipped=guidePlan(firstShipment);
assert.equal(shipped.tracking[0].remaining,114000n);
assert.equal(shipped.tracking[0].due,720000n);
assert.equal(shipped.invoiceCash.closing,1220000n);
firstShipment[6]="2028-06";
assert.equal(JSON.stringify(closingBalances(firstShipment).transfer[2][0][6]),'["1"]');
for(const change of [r=>r[2]="1199.99",r=>r[5][0][4]=[],r=>r[5][0][4]="",r=>r.pop(),
 r=>r[4].push(["1","2027-03","1.00","120.00","",[["2027-03","120.00",[]]]])]){
 const invalid=structuredClone(waiting);change(invalid[5][0]);assert.throws(()=>guidePlan(invalid));
}
const initialPhysical=guidePlan(openPhysical);
assert.equal(initialPhysical.sales,0n);
assert.equal(initialPhysical.items.length,0);
assert.equal(initialPhysical.tracking[0].remaining,10000n);
assert.equal(initialPhysical.invoiceCash.closing,500000n);
assert.deepEqual(initialPhysical.project,initialPhysical.invoiceProject);
const july=structuredClone(openPhysical);
july[6]="2027-07";
july[7][2][0][7].push(["3",["1","2027-07","60.00","120.00","",[["2027-08","7200.00",[["2027-07","2000.00"]]]]]]);
const julyReport=guidePlan(july);
assert.equal(julyReport.invoiceCash.closing,1220000n);
assert.equal(julyReport.tracking[0].due,520000n);
assert.match(ctx.module.exports.deliveriesCsv(julyReport),/2026-07;soja;soja_sc60;17;100,00;60,00;40,00;120,00/);
assert.match(ctx.module.exports.invoiceCsv(julyReport),/5200,00;A vencer;17;3;2026-07/);
assert.equal(attachBalances(july,physicalOnly),july);
const badSource=structuredClone(physicalOnly);
badSource.transfer[2][0][4]="99.99";
assert.throws(()=>attachBalances(july,badSource),/outra conferência/);
const legacyBalance=structuredClone(carryOnly);
legacyBalance[7]=structuredClone(both.transfer.slice(0,2));
legacyBalance[6]="2027-07";
legacyBalance[7][1][0][6]=[["2027-07","99.99"]];
const upgraded=attachBalances(legacyBalance,both);
assert.equal(upgraded[0],"agrofinbr-guide-v5");
assert.equal(guidePlan(upgraded).invoiceCash.closing,509999n);
assert.equal(guidePlan(upgraded).tracking.at(-1).due,8890001n);
for(const change of [
 (c,x)=>x[0]="agrofinbr-guide-v3",(c,x)=>x[7][2]=[],(c,x)=>x[7][2].push(c),
 (c,x)=>x[6]="2027-06",(c,x)=>x[7][0]="2027-05",(c,x)=>x[7][1]=null,
 c=>c[0]="2026-06",c=>c[1]="__proto__",c=>c[2]="milho_sc60",c=>c[3]="=1+2",
 c=>c[4]="59.99",c=>c[5]="119.99",c=>c[6]=[],c=>c[6].push("2"),c=>c[6][0]="=3",
 c=>c[7][0][0]="1",c=>c[7][0][0]="04",c=>c[7][0][1][1]="",
 c=>c[7][0][1][5][0][2][0][1]="7200.01",c=>c[7].push(c[7][0])
]){
 const x=structuredClone(july);change(x[7][2][0],x);assert.throws(()=>guidePlan(x));
}
const august=structuredClone(july);august[6]="2027-08";
assert.equal(guidePlan(august).invoiceCash.closing,700000n);
const endYear=structuredClone(august);endYear[6]="2028-06";
const nextBalance=closingBalances(endYear);
assert.equal(nextBalance.total,520000n);
assert.equal(JSON.stringify(nextBalance.transfer[2]),JSON.stringify([
 ["2026-07","soja","soja_sc60","17","40.00","120.00",["1","2","3"],[]]
]));
const settled=structuredClone(endYear);
settled[7][2][0][7].push(["4",["2","2027-08","40.00","120.00","",[["2027-08","4800.00",[["2027-08","4800.00"]]]]]]);
assert.equal(closingBalances(settled).pending,false);
settled[7][2][0][7][0][1][5][0][2].push(["2027-08","5200.00"]);
assert.throws(()=>closingBalances(settled),/quitadas/);
const conflicting=attachBalances(newCrop,physicalOnly);
conflicting[6]="2027-07";
conflicting[7]=structuredClone(july[7]);
conflicting[5]=[["soja","500.00","400.00",[],[
 ["1","2027-07","400.00","130.00","",[["2027-08","52000.00",[]]]]
]]];
assert.throws(()=>guidePlan(conflicting),/número diferente/);
conflicting[5][0][4][0][0]="2";
assert.equal(guidePlan(conflicting).invoiceCash.closing,5420000n);
conflicting[5][0].push([["17","soja_sc60","400.00","130.00",[["2","1"]]]]);
assert.throws(()=>guidePlan(conflicting),/não repita/);
const crossYearCases=[];
for(let n=0;n<12;n++){
 const source=n%2?handover:allPaid;
 const data=structuredClone(attachBalances(newCrop,closingBalances(source)));
 const month=i=>new Date(Date.UTC(2027,6+i,1)).toISOString().slice(0,7);
 data[6]=month(n);
 if(n%2)data[7][1][0][6].push(["2027-07","50.01"]);
 const amount=100+n;
 data[7][2][0][7].push(["3",["1","2027-07",(amount/10).toFixed(2),"120.00","",[]]]);
 const bill=data[7][2][0][7][0][1];
 bill[5]=[["2027-07","300.00",[["2027-07","300.00"]]],
          [month(n&&n%3===0?n:n+1),(amount*12-300).toFixed(2),[[month(n),(n+0.01).toFixed(2)]]]];
 const result=guidePlan(data);
 assert.equal(result.items.length,1);
 assert.equal(result.sales,5000000n);
 crossYearCases.push({source,data,result});
}
console.log("Carried deliveries:",JSON.stringify(crossYearCases,(_,v)=>typeof v==="bigint"?String(v):v));

// One prior stock count per product. Two contracts share the same opening,
// even when their plan years differ. The new crop is a separate pool.
const shared=structuredClone(july);
shared[7][2].push(["2025-07","soja","soja_sc60","18","50.00","125.00",["1"],[]]);
const unchecked=guidePlan(shared);
assert.equal(unchecked.stock.length,1);
assert.equal(unchecked.stock[0].shortage,null);
assert.match(ctx.module.exports.stockCsv(unchecked),/150,00;;60,00;;;90,00;;;Não conferido/);
const countedPlan=structuredClone(shared);
countedPlan[0]="agrofinbr-guide-v6";
countedPlan.push([["soja","soja_sc60","140.00","10.00"]]);
const covered=guidePlan(countedPlan);
assert.equal(covered.stock[0].contracts,2);
assert.equal(covered.stock[0].available,7000n);
assert.equal(covered.stock[0].remaining,9000n);
assert.equal(covered.stock[0].shortage,2000n);
assert.equal(covered.stock[0].excess,0n);
assert.match(ctx.module.exports.stockCsv(covered),/150,00;140,00;60,00;10,00;70,00;90,00;20,00;0,00;Insuficiente/);
assert.deepEqual(covered.invoiceCash,unchecked.invoiceCash);
assert.deepEqual(covered.invoiceProject,unchecked.invoiceProject);
assert.equal(ctx.module.exports.invoiceCsv(covered),ctx.module.exports.invoiceCsv(unchecked));
assert.equal(ctx.module.exports.deliveriesCsv(covered),ctx.module.exports.deliveriesCsv(unchecked));
for(const change of [
 x=>x.pop(),x=>x[8]=[],x=>x[8]=null,x=>x[8].push(x[8][0]),x=>x[8][0][1]="milho_sc60",
 x=>x[8][0][0]="__proto__",x=>x[8][0][3]="-1.00",x=>x[8][0][3]="",x=>x[8][0][3]=0,
 x=>x[8][0][2]="69.99",x=>x[8][0][3]="80.01",x=>x[8][0][2]="0.001",x=>x[0]="agrofinbr-guide-v5"
]){
 const x=structuredClone(countedPlan);change(x);assert.throws(()=>guidePlan(x));
}
const zeroStock=structuredClone(openPhysical);
zeroStock[0]="agrofinbr-guide-v6";zeroStock.push([["soja","soja_sc60","0.00","0.00"]]);
assert.equal(guidePlan(zeroStock).stock[0].shortage,10000n);
assert.equal(attachBalances(zeroStock,physicalOnly),zeroStock);
zeroStock[8][0].splice(2,2,"120.00","1.00");
assert.throws(()=>guidePlan(zeroStock),/abertura/);
const stockYear=structuredClone(countedPlan);
stockYear[6]="2028-06";
const nextStock=closingBalances(stockYear);
assert.equal(nextStock.transfer.length,3);
assert.equal(nextStock.transfer[2].length,2);
assert.equal(nextStock.total,520000n);
const stockCases=[];
for(const [n,base] of crossYearCases.entries()){
 const data=structuredClone(base.data);
 data[0]="agrofinbr-guide-v6";
 const carried=data[7][2];
 carried.push(["2025-07","soja","soja_sc60","18","50.00","125.00",["1"],[]]);
 carried.push(["2026-07","milho","milho_sc60","17","75.00","60.00",["1"],[]]);
 // Same price and shipment IDs in different products must not merge stocks.
 carried.push(["2026-07","cafe","arabica_sc60","17","1.00","60.00",["1"],[]]);
 const loss=(n*0.11).toFixed(2),diff=[-100,-0.01,0,0.01][n%4];
 data.push([["soja","soja_sc60",(150+Number(loss)+diff).toFixed(2),loss],
            ["milho","milho_sc60","1000.00","5.01"]]);
 const result=guidePlan(data);
 assert.equal(result.stock[2].available,null);
 assert.equal(result.stock[1].excess,91999n);
 assert.deepEqual(result.invoiceCash,base.result.invoiceCash);
 assert.deepEqual(result.invoiceProject,base.result.invoiceProject);
 assert.equal(result.sales,base.result.sales);
 assert.equal(result.cost,base.result.cost);
 stockCases.push({data,stock:result.stock,balances:result.invoiceCash.balances});
}
console.log("Stock cases:",JSON.stringify(stockCases,(_,v)=>typeof v==="bigint"?String(v):v));

// The stock history uses physical shipments, not instalment counts. Revisiting
// July must retain August in the saved plan but exclude it from both exports.
const trackedStock=structuredClone(countedPlan);
trackedStock[0]="agrofinbr-guide-v7";
trackedStock[8][0][3]=[["2027-07","10.00","70.00"],["2027-08","3.00","65.00"]];
const {monthlyStockCsv,stockCsv}=ctx.module.exports;
const julyAgain=guidePlan(trackedStock);
assert.equal(stockCsv(julyAgain),stockCsv(covered));
assert.equal(julyAgain.stock[0].savedLater,1);
assert.doesNotMatch(monthlyStockCsv(julyAgain),/2027-08/);
assert.equal(julyAgain.stock[0].history[0].variance,0n);
trackedStock[6]="2027-08";
const augustStock=guidePlan(trackedStock);
assert.equal(augustStock.stock[0].shortage,2300n);
assert.equal(augustStock.stock[0].history[1].variance,-200n);
assert.match(monthlyStockCsv(augustStock),/2027-08;soja;soja_sc60;70,00;0,00;3,00;67,00;65,00;-2,00;90,00;25,00/);
assert.equal(augustStock.invoiceCash.closing,700000n);
for(const change of [
 x=>x[0]="agrofinbr-guide-v6",x=>x[8][0][3]="10.00",x=>x[8][0][3].pop(),
 x=>x[8][0][3][0][0]="2027-08",x=>x[8][0][3][1][0]="2027-10",
 x=>x[8][0][3][1][1]="",x=>x[8][0][3][0][1]="-0.01",x=>x[8][0][3][0][2]=0,
 x=>x[8][0][3][0][2]="0.001",x=>x[8][0][3][1][2]="-1.00",
 x=>x[8][0][3].push(...Array(11).fill([])),
 x=>{x[6]="2027-07";x[8][0][3][1][1]="70.01";}
]){
 const x=structuredClone(trackedStock);change(x);assert.throws(()=>guidePlan(x));
}
const monthlyCases=[];
for(const [n,base] of stockCases.entries()){
 const data=structuredClone(base.data);
 data[0]="agrofinbr-guide-v7";
 const month=i=>new Date(Date.UTC(2027,6+i,1)).toISOString().slice(0,7);
 // A second contract delivers later, while the first invoice has two instalments.
 if(n)data[7][2][1][7].push(["2",["2",month(n),"1.10","125.00","",[[month(n),"137.50",[]]]]]);
 const reference=structuredClone(data);
 reference[0]="agrofinbr-guide-v6";
 data[8][0][3]=Array.from({length:12},(_,i)=>[month(i),i?"0.11":"0.00",["","0.00","150.75","35.00"][i%4]]);
 const result=guidePlan(data),simple=guidePlan(reference);
 assert.equal(stockCsv(result),stockCsv(simple));
 assert.deepEqual(result.invoiceProject,simple.invoiceProject);
 assert.equal(result.stock[0].savedLater,11-n);
 assert.equal(result.stock[0].history.length,n+1);
 assert.equal(monthlyStockCsv(result).trim().split("\r\n").length,n+2);
 monthlyCases.push({data,history:result.stock[0].history});
}
console.log("Monthly stock:",JSON.stringify(monthlyCases,(_,v)=>typeof v==="bigint"?String(v):v));

// The August discrepancy is explained only when the user records the uses.
// Contracts, invoice receipts and the new crop do not change.
const diverted=structuredClone(trackedStock);
diverted[0]="agrofinbr-guide-v8";
diverted[8][0][3][1].push("1.25","0.75");
const explained=guidePlan(diverted),pool=explained.stock[0];
assert.equal(pool.history[1].variance,0n);
assert.equal(pool.available,6500n);
assert.equal(pool.loss,1300n);
assert.equal(pool.shortage,2500n);
assert.match(monthlyStockCsv(explained),/2027-08;soja;soja_sc60;70,00;0,00;3,00;65,00;65,00;0,00;90,00;25,00;1,25;0,75/);
assert.match(stockCsv(explained),/13,00;65,00;90,00;25,00;0,00;Insuficiente;1,25;0,75/);
assert.equal(ctx.module.exports.invoiceCsv(explained),ctx.module.exports.invoiceCsv(augustStock));
assert.equal(ctx.module.exports.deliveriesCsv(explained),ctx.module.exports.deliveriesCsv(augustStock));
const earlier=structuredClone(diverted);
earlier[6]="2027-07";
assert.equal(stockCsv(guidePlan(earlier)),stockCsv(julyAgain));
assert.equal(monthlyStockCsv(guidePlan(earlier)),monthlyStockCsv(julyAgain));
for(const values of [["",""],["0.10"],["","1.01","2.00"],["-0.01",""],["","0.001"],
 ["=2+2",""],[0,""],[null,""],["1.00","66.01"]]){
 const data=structuredClone(earlier);
 data[8][0][3][1].splice(3,2,...values);
 assert.throws(()=>guidePlan(data));
}
for(const [data,v] of [[diverted,7],[trackedStock,8]]){
 const wrong=structuredClone(data);
 wrong[0]="agrofinbr-guide-v"+v;
 assert.throws(()=>guidePlan(wrong));
}
const exactOut=structuredClone(diverted);
exactOut[8][0][3][1].splice(3,2,"","67.00");
assert.equal(guidePlan(exactOut).stock[0].available,0n);
const useCases=monthlyCases.map(({data:source},n)=>{
 const data=structuredClone(source);
 data[0]="agrofinbr-guide-v8";
 for(const [i,entry] of data[8][0][3].entries()){
  if(i%4!==3)entry.push(i%4===2?"":(i*.03).toFixed(2),i%4===0?"":"0.07");
 }
 const result=guidePlan(data),base=guidePlan(source);
 const [stock,corn]=result.stock;
 assert.deepEqual(corn,base.stock[1]);
 assert.deepEqual(result.invoiceProject,base.invoiceProject);
 assert.deepEqual(result.invoiceCash,base.invoiceCash);
 assert.equal(result.sales,base.sales);assert.equal(result.cost,base.cost);
 assert.equal(stock.loss,base.stock[0].loss);
 assert.equal(stock.remaining,base.stock[0].remaining);
 assert.equal(stock.history[0].consumed,0n);
 assert.equal(stock.history[0].moved,null);
 assert.match(monthlyStockCsv(result),/;0,00;\r\n/);
 if(n===11)assert.deepEqual(closingBalances(data),closingBalances(source));
 return {data,history:stock.history,stock:[stock.consumed,stock.moved,stock.available,stock.shortage,stock.excess]};
});
console.log("Other uses:",JSON.stringify(useCases,(_,v)=>typeof v==="bigint"?String(v):v));

// A cancellation releases an obligation without moving stock or cash.
const {cancellationsCsv,deliveriesCsv}=ctx.module.exports;
const reducePlan=(source,contract,events)=>{
 const plan=structuredClone(source);plan[0]="agrofinbr-guide-v9";
 (contract===null?plan[5][0][5][0]:plan[7][2][contract]).push(events);
 return plan;
};
const released=reducePlan(diverted,0,[["2027-08","25.00"]]),revised=guidePlan(released);
const priorPool=revised.stock[0];
assert.equal(priorPool.available,6500n);
assert.equal(priorPool.remaining,6500n);
assert.equal(priorPool.shortage,0n);
assert.equal(priorPool.history[0].remaining,9000n);
assert.equal(priorPool.history[1].uncovered,0n);
assert.equal(priorPool.history[1].variance,0n);
assert.deepEqual(revised.invoiceCash,explained.invoiceCash);
assert.equal(ctx.module.exports.invoiceCsv(revised),ctx.module.exports.invoiceCsv(explained));
assert.match(cancellationsCsv(revised),/2027-08;2026-07;soja;soja_sc60;17;2027-08;25,00/);
assert.match(stockCsv(revised),/65,00;65,00;0,00;0,00;Exato;1,25;0,75;25,00/);
assert.match(deliveriesCsv(revised),/17;100,00;60,00;15,00;120,00;25,00/);
assert.match(monthlyStockCsv(revised),/65,00;65,00;0,00;65,00;0,00;1,25;0,75;25,00/);
const lookBack=structuredClone(released);lookBack[6]="2027-07";
const past=guidePlan(lookBack);
assert.equal(past.tracking[0].later,1);
assert.equal(cancellationsCsv(past).trim().split("\r\n").length,1);
for(const csv of [stockCsv,monthlyStockCsv,deliveriesCsv,ctx.module.exports.invoiceCsv])
 assert.equal(csv(past),csv(julyAgain));
const full=reducePlan(july,0,[["2027-07","40.00"]]);
full[6]="2028-06";
assert.equal(closingBalances(full).pending,false);
assert.equal(closingBalances(full).total,520000n);
const partialRelease=reducePlan(july,0,[["2027-08","25.00"]]);
partialRelease[6]="2028-06";
assert.equal(closingBalances(partialRelease).transfer[2][0][4],"15.00");
assert.equal(attachBalances(partialRelease,physicalOnly),partialRelease);
const newlySigned=reducePlan(waiting,null,[["2026-11","125.50"],["2027-05","74.50"]]);
const reducedNow=guidePlan(newlySigned);
assert.equal(reducedNow.tracking[0].free,80000n);
assert.equal(reducedNow.tracking[0].remaining,100000n);
assert.deepEqual(reducedNow.invoiceProject,reserved.invoiceProject);
assert.equal(closingBalances(newlySigned).transfer[2][0][4],"1000.00");
assert.match(cancellationsCsv(reducedNow),/2027-06;2026-07;soja;soja_sc60;17;2026-11;125,50/);
const beforeCut=structuredClone(newlySigned);beforeCut[6]="2026-10";
assert.equal(guidePlan(beforeCut).tracking[0].free,60000n);
const contractedCut=guidePlan(reducePlan(handover,null,[["2027-05","100.00"]]));
assert.equal(contractedCut.tracking[0].contracts[0].remaining,0n);
assert.equal(contractedCut.tracking[0].due,8900000n);
assert.deepEqual(contractedCut.invoiceCash,guidePlan(handover).invoiceCash);
for(const bad of [[],null,[null],[["2027-07","40.01"]],[["2027-07","0.00"]],
 [["2027-08","-1.00"]],[["2027-08","1.001"]],[["2027-08","1.00",0]],
 [["2027-07","1.00"],["2027-07","2.00"]],[["2027-08","1.00"],["2027-07","2.00"]],
 [["2027-07","0.01"],["2027-08","40.00"]],[["2027-06","1.00"]],[["2028-07","1.00"]]]){
 assert.throws(()=>guidePlan(reducePlan(july,0,bad)));
}
for(const change of [p=>p[0]="agrofinbr-guide-v8",p=>p[7][2][0].pop(),p=>p[7][2][0].push([])]){
 const x=structuredClone(released);change(x);assert.throws(()=>guidePlan(x));
}
assert.throws(()=>guidePlan(reducePlan(handover,null,[["2027-01","100.01"]])));
const releaseCases=useCases.map(({data:source})=>{
 const months=source[8][0][3];
 const data=reducePlan(source,0,months.map(([date],i)=>[date,(1+i*.01).toFixed(2)]));
 data[7][2][1].push([[months[1][0],"0.50"]]);
 const result=guidePlan(data),base=guidePlan(source),[stock]=result.stock;
 assert.deepEqual(result.invoiceProject,base.invoiceProject);
 assert.deepEqual(result.invoiceCash,base.invoiceCash);
 assert.equal(stock.available,base.stock[0].available);
 assert.deepEqual(result.stock.slice(1),base.stock.slice(1));
 return {data,history:stock.history,stock:[stock.consumed,stock.moved,stock.available,stock.shortage,stock.excess]};
});
console.log("Cancellations:",JSON.stringify(releaseCases,(_,v)=>typeof v==="bigint"?String(v):v));

// The gross sales helper may include the resale of a released quantity,
// but neither a single initial commitment nor the net may exceed production.
const resold=structuredClone(newlySigned);
resold[5][0][2]="2000.00";
resold[5][0][5].push(["23","soja_sc60","800.00","125.00","pending"]);
assert.equal(guidePlan(resold).tracking[0].free,0n);
resold[5][0][2]="2000.01";
assert.throws(()=>guidePlan(resold),/produção disponível/);
const excessive=structuredClone(newlySigned);
excessive[5][0][2]=excessive[5][0][5][0][2]="1800.01";
assert.throws(()=>guidePlan(excessive),/volume original/);
const currentWithCuts=structuredClone(noPrior);
currentWithCuts[5][0][5].push(["25","soja_sc60","10.00","120.00","pending"]);
currentWithCuts[5][0][2]="410.00";
currentWithCuts[5][0][5][0][0]="19";
currentWithCuts[5][0][5][1].push([["2027-07","2.25"]]);
currentWithCuts[0]="agrofinbr-guide-v9";
for(const opening of [closeYear,physicalOnly]){
 const attached=attachBalances(currentWithCuts,opening);
 assert.equal(attached[0],"agrofinbr-guide-v9");
 assert.equal(guidePlan(attached).tracking[0].contracts[1].remaining,775n);
 assert.equal(attachBalances(attached,opening),attached);
}
for(const [code,unit] of Object.entries({soja:"soja_sc60",milho:"milho_sc60",cafe:"arabica_sc60",
 canephora:"canephora_sc60",corte:"boi_arroba",leite:"leite_l"})){
 const changed=reducePlan(openPhysical,0,[["2027-07","0.01"]]);
 changed[7][2][0].splice(1,2,code,unit);
 assert.equal(guidePlan(changed).stock[0].remaining,10000n);
 changed[6]="2027-07";
 assert.equal(guidePlan(changed).stock[0].remaining,9999n);
 assert.ok(cancellationsCsv(guidePlan(changed)).includes(";"+code+";"+unit+";17;2027-07;0,01"));
}

// Separate crop sale units from the IBGE denominator. Both references are optional.
assert.equal(regionalYield("arroz","1","2025"),"144.04");
assert.equal(regionalYield("mandioca","1","2025"),"15.71");
const referencedRice=["agrofinbr-guide-v1","demo",[["arroz","10.00","144.04","81.53","8000.00","unit",["1","2025"],["RS","2026-10-02"]]],[],[],[]];
assert.equal(guidePlan(referencedRice).sales,11743581n);
for(const change of [a=>a[3]="81.54",a=>a[7][0]="PR",a=>a[7][1]="2000-10-02",a=>a[0]="soja"]){
 const dirty=structuredClone(referencedRice);change(dirty[2][0]);assert.throws(()=>guidePlan(dirty));
}
const resale=["agrofinbr-guide-v10","demo",[["soja","10.00","50.00","120.00","40000.00","total"]],[],
 ["2026-07","5000.00","0.00",[["soja","2027-04","2026-08"]],[],[],[]],
 [["soja","500.00","550.00",[],[],[
  ["18","soja_sc60","100.00","125.00","pending",null,"2026-11"],
  ["17","soja_sc60","450.00","120.00","pending",[["2026-10","80.00"]],"2026-08"]]]],"2026-07"];
for(const [date,free,count] of [["2026-07",50000n,0],["2026-08",5000n,1],["2026-10",13000n,1],["2026-11",3000n,2]]){
 resale[6]=date;
 const t=guidePlan(resale).tracking[0];
 assert.equal(t.free,free);assert.equal(t.contracts.length,count);
 assert.equal(t.remaining,50000n-free);assert.equal(t.stored,50000n);assert.equal(t.received,0n);
}
for(const change of [a=>a[5][0][6]="2026-09",a=>a[5][1][6]="2026-11",a=>a[2]="560.00",a=>a[5][1].pop(),
 a=>a[5][0][6]="2027-07",a=>a[5][0][5]=[],a=>{a[5][0][4]=[["1","1"]];a[4]=[["1","2026-10","1.00","125.00","",[["2026-10","125.00",[]]]]];}]){
 const dirty=structuredClone(resale);change(dirty[5][0]);assert.throws(()=>guidePlan(dirty));
}

const detailedRice=structuredClone(referencedRice);
detailedRice[2][0].push([["1000.01","2999.99","1500.00","2500.00",""],null]);
assert.deepEqual(guidePlan(detailedRice),guidePlan(referencedRice));
for(const change of [v=>v[8][0].pop(),v=>v[8][0][0]="1000.02",v=>v[8][0][2]="-1500.00",
 v=>v[8][0].fill(""),v=>v[8]=[null,null],v=>v[8][1]={}]){
 const draft=structuredClone(detailedRice);change(draft[2][0]);assert.throws(()=>guidePlan(draft));
}

const allCrops=vm.runInNewContext("Object.keys(guideUnits)",ctx);
assert.equal(allCrops.length,71);
for(const code of allCrops){
 for(const basis of ["unit","total"]){
  const activity=[code,"20.00",code==="leite"?"":"12.00","4.00","2.50",basis];
  const data=["agrofinbr-guide-v1","own",[activity],[],[],[]];
  const expected=guidePlan(data);
  activity.push(null,null,[["1.25","","0.00","1.24","0.01"],null]);
  const result=guidePlan(data);
  assert.deepEqual(result,expected);
  assert.equal(result.cost,basis==="unit"?5000n:250n);
 }
}

{
 const {packageQuote}=ctx.module.exports;
 const test=(...args)=>Object.values(packageQuote(...args));
 assert.deepEqual(test("tomate","1","8","4"),[13n,true,50n,52n]);
 assert.deepEqual(test("arroz","120","60"),[10000n,false,null,null]);
 assert.deepEqual(test("mamona","120","50","1,25"),[14400n,false,18000n,18000n]);
 assert.deepEqual(test("laranja","20","40.8","337.50"),[49020n,true,16544118n,16544250n]);
 assert.deepEqual(test("soja","1000000000000","60","1"),[100000000000000n,false,100000000000000n,100000000000000n]);
 for(const code of ["leite","corte","kg","soja_sc60","__proto__",null,["soja"]])
  assert.throws(()=>packageQuote(code,"12","10"));
 for(const args of [["1","0"],["1","-5"],["0","3"],["1","2.345"],["1","1e3"],["1","2","0"],
                    ["0,01","3"],["1","2",null],["1","1","1000000000001"],["1000000000000","0.01"],
                    ["2","1","1000000000000"],["1","0.99","999999999999"]])
  assert.throws(()=>packageQuote("tomate",...args));
}
