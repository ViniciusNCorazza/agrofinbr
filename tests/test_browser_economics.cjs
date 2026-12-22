const assert=require("node:assert/strict"),fs=require("node:fs"),path=require("node:path"),vm=require("node:vm"),crypto=require("node:crypto");
const html=fs.readFileSync(path.join(__dirname,"../docs/custos.html"),"utf8");
const script=html.match(/<script>([\s\S]*?)<\/script>/)[1],ctx={module:{exports:{}}};vm.runInNewContext(script,ctx);
const {economics,dep,capital,partial,example}=ctx.module.exports;
const r=economics(example);
assert.equal(r.coe,70000);assert.equal(r.cot,100000);assert.equal(r.ct,128000);
assert.equal(r.gross_margin,30000);assert.equal(r.net_margin,0);assert.equal(r.economic_profit,-28000);
assert.equal(r.ct_per_unit,12.8);assert.ok(Math.abs(r.economic_margin_pct+28)<1e-10);
assert.equal(economics({...example,quantity:null}).ct_per_unit,null);
assert.equal(economics({...example,revenue:0,quantity:0}).economic_margin_pct,null);
assert.equal(dep(200000,20000,10),18000);assert.equal(dep(200000,20000,10,.5),9000);
assert.equal(capital(300000,6),18000);assert.equal(capital(300000,6,.5),9000);
assert.equal(partial(20000,10000,18000,5000).incremental_result,7000);
assert.equal(partial(0,500,700,200).incremental_result,-400);
for(const v of [-1,NaN,Infinity,1e13,true])assert.throws(()=>economics({...example,revenue:v}));
assert.throws(()=>dep(100,101,5));assert.throws(()=>dep(100,0,0));
assert.throws(()=>capital(100,1001));assert.throws(()=>partial(0,0,-1,0));
assert.ok(html.includes("script-src 'sha256-"+crypto.createHash("sha256").update(script,"utf8").digest("base64")+"'"));
assert.ok(html.includes("connect-src 'none'"));assert.ok(html.includes("form-action 'none'"));
assert.ok(!/\b(?:innerHTML|fetch|XMLHttpRequest|localStorage|sessionStorage|sendBeacon)\b/.test(script));
console.log("Economic cost layers, depreciation, opportunity cost, partial budget and CSP checks passed.");
console.log("Economic reference:",JSON.stringify(r));

const {parseCostReport,filterCosts,comparableCosts,readCostPrices,matchedCostPrices,referenceScenario,debtCoverage}=ctx.module.exports;
// Synthetic fixtures only. Nothing in this test is market evidence.
function costFixture(){
 const sha="a".repeat(64),url="https://www.gov.br/conab/pt-br/atuacao/informacoes-agropecuarias/custos-de-producao/arquivos-custo-de-producao/agricolas/example.xls/@@download/file";
 const row=(sheet,year,ha,city="Carira",tech="Plantio direto")=>({
   sheet,status:"accepted_local",source_group:"milho1",source_url:url,source_sha256:sha,municipality:city,uf:"SE",harvest:"3ª SAFRA - "+year+"/"+year.slice(2),reference_month:year+"-03",productivity_kg_ha:"6000",technical_description:[tech],crop_description:["MILHO"],calculation_basis:["Ex-Ant"],report_type:["Estimado"],cultivation_stage:null,productivity_basis:"explicit_per_hectare",
   costs:Object.fromEntries(["variavel","operacional","total"].map((l,i)=>[l,{brl_ha:String(ha-1000*(2-i)),brl_sc60kg:String((ha-1000*(2-i))/100),cells:{brl_ha:"B10",brl_sc60kg:"C10"}}]))
 });
 return {audit:{source:"milho1",sha256:sha,url,worksheets:5,counts:{accepted_local:4,review:1,index:0}},
 sheets:[row("a","2024",5000),row("b","2025",6000),row("c","2025",7000,"Outro município"),row("d","2025",8000,"Carira","Outro sistema"),{sheet:"e",status:"review",reason:"unknown"}]};
}
const fixture=costFixture(),parsedCosts=parseCostReport(JSON.stringify(fixture),"2026-12");
assert.equal(parsedCosts.rows.length,4);assert.equal(parsedCosts.review,1);
const ref=parsedCosts.rows[0], allFilters={product:"",uf:"",city:"",harvest:"",tech:"",min:null,max:null,from:"",to:""};
assert.equal(filterCosts(parsedCosts.rows,{...allFilters,city:"Carira",tech:"plantio"}).length,2);
assert.equal(filterCosts(parsedCosts.rows,{...allFilters,min:6001}).length,0);
assert.equal(filterCosts(parsedCosts.rows,{...allFilters,harvest:"3ª SAFRA - 2024/24"}).length,1);
assert.equal(comparableCosts(parsedCosts.rows,ref).length,2);
assert.throws(()=>filterCosts(parsedCosts.rows,{...allFilters,min:6001,max:6000}));
for(const corrupt of [
 x=>x.sheets[0].costs.total.brl_ha="5001x",
 x=>x.sheets[0].costs.total.brl_sc60kg="80",
 x=>x.sheets[0].source_sha256="b".repeat(64),
 x=>x.sheets[0].reference_month="2027-01",
 x=>x.sheets[0].uf="XX",
 x=>x.sheets[1].sheet=x.sheets[0].sheet,
 x=>x.audit.counts.accepted_local=5
]){const x=costFixture();corrupt(x);assert.throws(()=>parseCostReport(JSON.stringify(x),"2026-12"));}
const prices=["agrofinbr-market-v1",[
 ["milho","Carira - SE","BRL/sc60kg","producer","monthly","local",[["2024-03-01","80"],["2025-03-01","90"]]],
 ["milho","SE","BRL/sc60kg","producer","monthly","local",[["2024-03-01","100"]]],
 ["milho","Carira - SE","BRL/sc60kg","wholesale","monthly","local",[["2024-03-01","100"]]],
 ["milho","Carira - SE","BRL/sc60kg","producer","weekly","local",[["2024-03-01","100"]]],
 ["milho","Carira - SE","BRL/kg","producer","monthly","local",[["2024-03-01","100"]]]
]];
const eligible=readCostPrices(JSON.stringify(prices),"2026-12-09"),matched=matchedCostPrices(ref,eligible);
assert.equal(matched.length,1);assert.equal(matched[0].value,80);
const invalid=JSON.parse(JSON.stringify(prices));invalid[1][0][6].push(["2024-03-02","81"]);
assert.throws(()=>readCostPrices(JSON.stringify(invalid),"2026-12-09"));
const scenario=referenceScenario(ref,10,80);
assert.equal(scenario.quantity,1000);assert.equal(scenario.revenue,80000);assert.equal(scenario.total,50000);assert.equal(scenario.totalResult,30000);assert.equal(scenario.breakEven,50);
assert.equal(referenceScenario(ref,10,0).totalResult,-50000);
assert.throws(()=>referenceScenario(ref,0,80));assert.throws(()=>referenceScenario(ref,10,-1));
assert.equal(debtCoverage(20000,10000).coverage,2);assert.equal(debtCoverage(-20000,10000).coverage,-2);assert.equal(debtCoverage(20000,0).coverage,null);
assert.ok(!/\b(?:innerHTML|fetch|XMLHttpRequest|localStorage|sessionStorage|sendBeacon)\b/.test(script));
console.log("Conab reference synthetic tests: schema, filtering, cohorts, precise price matching, planning and independent debt coverage passed.");
if(process.argv[2]){
 const report=parseCostReport(fs.readFileSync(process.argv[2],"utf8"),new Date(Date.now()-3*3600000).toISOString().slice(0,7));
 const original=JSON.parse(fs.readFileSync(process.argv[2],"utf8"));
 assert.equal(report.rows.length,original.audit.counts.accepted_local||0);
 assert.equal(report.review,original.audit.counts.review||0);
 assert.equal(report.index,original.audit.counts.index||0);
 console.log("Real local Conab report browser-model import: "+report.rows.length+" accepted references, "+report.review+" review worksheets.");
}

// A portable reference contains original price strings and source cells,
// not user-entered area, sale price, cash or financing assumptions.
const {portableCostReport,readSelectedCost}=ctx.module.exports;
const exactFixture=costFixture();
exactFixture.sheets[0].costs.total.brl_ha="5000.000";
exactFixture.sheets[0].costs.total.brl_sc60kg="50.000";
exactFixture.sheets[0].productivity_kg_ha="6000.000";
exactFixture.sheets[0].unknown_private_field="do not export";
const parsedExact=parseCostReport(JSON.stringify(exactFixture),"2026-12").rows[0];
const single=portableCostReport(parsedExact);
assert.equal(single.sheets[0].costs.total.brl_ha,"5000.000");
assert.equal(single.sheets[0].productivity_kg_ha,"6000.000");
assert.ok(!JSON.stringify(single).includes("unknown_private_field"));
assert.equal(single.audit.worksheets,1);
const serialized=JSON.stringify(single);
const expected=JSON.stringify(readSelectedCost(serialized,"2026-12"));
const shared=script.slice(script.indexOf("const COST_PRODUCTS="),script.indexOf("function costCohort(r){"));
for(const page of ["safra.html","liquidez.html","projeto.html"]){
 const src=fs.readFileSync(path.join(__dirname,"../docs",page),"utf8");
 const sc=src.match(/<script>([\s\S]*?)<\/script>/)[1],c={module:{exports:{}}};
 const copy=sc.split("/* BEGIN CONAB SELECTED REFERENCE MODEL */\n")[1].split("/* END CONAB SELECTED REFERENCE MODEL */")[0];
 assert.equal(copy,shared,page+" selected reference parser drift");
 vm.runInNewContext(sc,c);
 assert.equal(JSON.stringify(c.module.exports.readSelectedCost(serialized,"2026-12")),expected,page);
 assert.throws(()=>c.module.exports.readSelectedCost(JSON.stringify(exactFixture),"2026-12"));
 assert.throws(()=>c.module.exports.readSelectedCost(serialized,"2023-12"));
 assert.ok(src.includes("script-src 'sha256-"+crypto.createHash("sha256").update(sc,"utf8").digest("base64")+"'"));
}
// Synthetic mamona reference: no automatic producer-price mapping.
const mamona=costFixture();
mamona.audit.source="mamona";
for(const row of mamona.sheets)if(row.status==="accepted_local"){row.source_group="mamona";row.crop_description=["MAMONA"];}
const mamonaParsed=parseCostReport(JSON.stringify(mamona),"2026-12");
assert.equal(mamonaParsed.rows.length,4);
assert.equal(mamonaParsed.rows[0].sourceGroup,"mamona");
assert.equal(matchedCostPrices(mamonaParsed.rows[0],eligible).length,0);
const mamonaPortable=JSON.stringify(portableCostReport(mamonaParsed.rows[0]));
for(const page of ["safra.html","liquidez.html","projeto.html"]){
 const src=fs.readFileSync(path.join(__dirname,"../docs",page),"utf8");
 const sc=src.match(/<script>([\s\S]*?)<\/script>/)[1],c={module:{exports:{}}};vm.runInNewContext(sc,c);
 assert.equal(c.module.exports.readSelectedCost(mamonaPortable,"2026-12").sourceGroup,"mamona");
}
console.log("Portable Conab reference roundtrip, original decimal strings, parser parity and private-field exclusion passed.");
console.log("Cost reference parity:",JSON.stringify({accepted:parsedCosts.rows.length,review:parsedCosts.review,filtered_carira_plantio:filterCosts(parsedCosts.rows,{...allFilters,city:"Carira",tech:"plantio"}).length,cohort:comparableCosts(parsedCosts.rows,ref).length,matched_price:matched[0].value,matched_date:matched[0].date,scenario,portable_total_ha:single.sheets[0].costs.total.brl_ha,portable_productivity:single.sheets[0].productivity_kg_ha}));
{
 const source=fs.readFileSync(path.join(__dirname,"../docs/projeto.html"),"utf8");
 const c={module:{exports:{}}};vm.runInNewContext(source.match(/<script>([\s\S]*?)<\/script>/)[1],c);
 const {guidePlan}=c.module.exports;
 for(const [text,cents] of [["1.005",101n],[".00499",0n],["2.675",268n],["9999999.999",1000000000n],
  ["3E+4",3000000n],["5e-3",1n],["1e-20",0n]])assert.equal(c.referenceCents(text),cents);
 const base=["agrofinbr-guide-v1","demo",[["milho","10.00","100.00","80.00","3750.00","unit"]],[],
  ["2026-01","0.00","0.00",[["milho","2026-10","2026-02"]],[],[],[]],[]];
 const plan=structuredClone(base);
 plan[2][0].push(null,null,[["750.00","2000.00","","1000.00",""],portableCostReport(ref)]);
 assert.deepEqual(guidePlan(plan),guidePlan(base));
 for(const change of [x=>x[0]="soja",x=>x[8][1].sheets[0].crop_description=["SOJA"],x=>x[8][1].sheets[0].status="review"]){
  const bad=structuredClone(plan);change(bad[2][0]);assert.throws(()=>guidePlan(bad));
 }
}
