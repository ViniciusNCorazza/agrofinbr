const assert=require("node:assert/strict"),fs=require("node:fs"),path=require("node:path"),vm=require("node:vm"),crypto=require("node:crypto");
const html=fs.readFileSync(path.join(__dirname,"../docs/painel.html"),"utf8");
const script=html.match(/<script>([\s\S]*?)<\/script>/)[1],ctx={module:{exports:{}},TextEncoder};vm.runInNewContext(script,ctx);
const {snapshot,parseReport,compareYield,source}=ctx.module.exports;
const near=(a,b,tol=1e-8)=>assert.ok(Math.abs(a-b)<tol,a+" != "+b);
const soy=snapshot("soybean"),corn=snapshot("corn"),milk=snapshot("milk"),cattle=snapshot("cattle");
const get=(r,key)=>r.metrics.find(m=>m.key===key).current;
near(get(soy,"yield_kg_per_ha"),3404.772241524844);
near(get(corn,"yield_kg_per_ha"),6038.350657323514);
near(get(milk,"implied_value_brl_per_litre"),2.475087859327758);
assert.equal(get(cattle,"herd_heads"),22064637);assert.equal(soy.previous,null);
const r=compareYield(350000,100,3500);near(r.ownYield,3500);near(r.pct,0);
near(compareYield(400000,100,3500).pct,100/7);
assert.throws(()=>compareYield(100,0,100));assert.throws(()=>compareYield(1,1,null));
assert.throws(()=>source("soybean","https://example.org",2024));
const report={
 product:"milk",geography_code:"31",geography_name:"Região fictícia",geography_level:"UF",previous_year:2023,current_year:2024,source_table:74,source_url:source("milk","31",2024),
 observations:[
  {year:2023,metric:"production_litres",value:"10000",unit:"L",raw_value:"10",source_unit:"Mil litros",variable_code:"106"},
  {year:2023,metric:"production_value_brl",value:"20000",unit:"BRL",raw_value:"20",source_unit:"Mil Reais",variable_code:"215"},
  {year:2024,metric:"production_litres",value:"12000",unit:"L",raw_value:"12",source_unit:"Mil litros",variable_code:"106"},
  {year:2024,metric:"production_value_brl",value:"36000",unit:"BRL",raw_value:"36",source_unit:"Mil Reais",variable_code:"215"}
 ],
 indicators:[
  {metric:"production_litres",unit:"L",previous_value:"10000",current_value:"12000",change_pct:"20"},
  {metric:"production_value_brl",unit:"BRL",previous_value:"20000",current_value:"36000",change_pct:"80"},
  {metric:"implied_value_brl_per_litre",unit:"BRL/L",previous_value:"2",current_value:"3",change_pct:"50"}
 ]
};
const parsed=parseReport(JSON.stringify(report));assert.equal(parsed.origin,"local");assert.equal(get(parsed,"implied_value_brl_per_litre"),3);
assert.throws(()=>parseReport(JSON.stringify({...report,source_url:"https://example.org"})));
assert.throws(()=>parseReport(JSON.stringify({...report,geography_code:"99"})));
assert.throws(()=>parseReport(JSON.stringify({...report,indicators:report.indicators.slice(1)})));
assert.throws(()=>parseReport(JSON.stringify({...report,observations:report.observations.slice(1)})));
const bad=structuredClone(report);bad.indicators[2].current_value="4";bad.indicators[2].change_pct="100";
assert.throws(()=>parseReport(JSON.stringify(bad)));
const badUnit=structuredClone(report);badUnit.observations[0].source_unit="Toneladas";
assert.throws(()=>parseReport(JSON.stringify(badUnit)));
const missing=structuredClone(report);missing.observations[2].value=null;missing.observations[2].raw_value="...";
missing.indicators[0].current_value=null;missing.indicators[0].change_pct=null;
missing.indicators[2].current_value=null;missing.indicators[2].change_pct=null;
assert.equal(get(parseReport(JSON.stringify(missing)),"implied_value_brl_per_litre"),null);
assert.throws(()=>parseReport("a".repeat(131073)));
assert.ok(!/\b(?:innerHTML|outerHTML|insertAdjacentHTML|eval)\b/.test(script));
assert.ok(!/\b(?:fetch|XMLHttpRequest|localStorage|sessionStorage|sendBeacon)\b/.test(script));
assert.ok(html.includes("script-src 'sha256-"+crypto.createHash("sha256").update(script,"utf8").digest("base64")+"'"));
assert.ok(html.includes("connect-src 'none'"));assert.ok(html.includes("form-action 'none'"));
for(const p of ["index.html","pecuaria.html","investimentos.html","liquidez.html","risco.html"])assert.ok(html.includes('href="'+p+'"'));
console.log("Dashboard: official example values, benchmark calculation, regional JSON validation, local navigation and CSP passed.");

const compareValue=ctx.module.exports.compareProductionValue;
near(compareValue(36000,12000,2.5).pct,20);
near(compareValue(36000,12000,2.5).delta,.5);
assert.equal(compareValue(0,1,0).pct,null);
assert.throws(()=>compareValue(10,0,1));
assert.throws(()=>compareValue(10,1,null));

for(const [name,code] of Object.entries({coffee:"2723",arabica:"31619",canephora:"31620",cocoa:"2722",orange:"2733",banana:"2720",grape:"2748",apple:"2735",acai:"45981",mango:"2737",lemon:"2734",papaya:"2736"})){
 assert.equal(source(name,"31",2025),"https://apisidra.ibge.gov.br/values/t/1613/n3/31/v/216,214,215/p/2024,2025/c82/"+code);
 const first=["arabica","canephora","acai"].includes(name)?2013:name==="coffee"?2003:["grape","cocoa"].includes(name)?2001:2002;
 assert.throws(()=>source(name,"31",first-1));
 assert.ok(source(name,"31",first).endsWith("/p/"+(first-1)+","+first+"/c82/"+code));
}

const {annual,PRODUCTION,HISTORY,historyCsv}=ctx.module.exports;
let combinations=0;
assert.equal(Object.keys(HISTORY).length,120);
for(const [code,places] of Object.entries(PRODUCTION)){
 assert.equal(Object.keys(places).length,28);
 for(const [place,series] of Object.entries(places)){
  for(const metric of series.length===2?[0,1,2]:[0])for(const range of [0,5,10,20]){
   const r=annual(code,place,metric,range),csv=historyCsv(code,place,metric,range).trimEnd().split("\r\n");
   assert.equal(r.rows.length,Math.min(range||series[0].length,series[0].length));
   assert.equal(csv.length,r.rows.length+1);
   for(const [i,row] of r.rows.entries()){
    const j=row.year+series[0].length-2026;
    const v=metric===2?(series[0][j]>0&&Number.isFinite(series[1][j])?series[1][j]*1000/series[0][j]:null):series[metric][j];
    assert.equal(row.value,Number.isFinite(v)?v:null);
    const fields=csv[i+1].split(";");
    assert.equal(fields[6],String(row.year));assert.equal(fields.at(-2),r.unit);
    assert.equal(fields.at(-1),row.value===null?"":String(row.value).replace(".",","));
   }
   combinations++;
  }
 }
}
assert.equal(annual("2714","24",0,0).rows.find(r=>r.year===1998).value,0);
assert.equal(annual("2714","24",2,0).rows.find(r=>r.year===1998).value,null);
assert.throws(()=>annual("2670","31",2,0));
assert.throws(()=>annual("__proto__","31",0,0));
console.log("IBGE series, windows, units, absent markers and CSV:",combinations);
const {creditWindows}=ctx.module.exports;
const july=creditWindows("07"),jan=creditWindows("01");
assert.equal(july.length,15);assert.equal(jan.length,14);
assert.equal(july[0].total,222518);assert.equal(july[0].balance,562807);
assert.equal(jan[0].total,232740);assert.equal(jan[0].balance,558348);
{
 const {creditCsv}=ctx.module.exports,rolling=creditWindows("rolling"),stocks=creditWindows("stock");
 assert.equal(rolling.length,178);
 assert.equal(rolling.filter(p=>p.flowChange).length,166);
 assert.equal(stocks.length,20);
 assert.throws(()=>creditWindows("13"));
 const combined=JSON.parse(html.match(/^const CREDIT=(.*);$/m)[1]);
 const early=JSON.parse(html.match(/^const CREDIT_EARLY=(.*);$/m)[1]);
 const history=[...early.map(([date,stock])=>[date,null,stock]),...combined];
 assert.equal(history.length,237);
 assert.equal(JSON.stringify(stocks.slice().reverse().flatMap(p=>p.rows)),JSON.stringify(history));
 assert.equal(creditCsv(history).split("\r\n")[1],"2007-03,,43997");
 assert.equal(creditCsv(history).split("\r\n")[49],"2011-03,2562,66705");
 assert.ok(stocks.every(p=>p.total===null&&p.flowChange===null));
 const sum=rows=>rows.reduce((s,r)=>s+r[1],0);
 function checkChange(change,current,previous){
  if(previous===null){assert.equal(change,null);return;}
  assert.equal(change.previous,previous);assert.equal(change.delta,current-previous);
  const raw=Math.abs(current-previous)*10000;
  assert.equal(change.percent,Math.sign(current-previous)*Math.floor((raw+previous/2)/previous)/100);
 }
 for(const [i,p] of rolling.slice().reverse().entries()){
  const rows=combined.slice(i,i+12);
  assert.equal(JSON.stringify(p.rows),JSON.stringify(rows));
  assert.equal(p.total,sum(rows));
  assert.equal(p.balance,rows[11][2]);
  assert.equal(p.priorEnd,history[47+i][0]);
  assert.equal(p.priorStart,i<12?null:combined[i-12][0]);
  checkChange(p.flowChange,p.total,i<12?null:sum(combined.slice(i-12,i)));
  checkChange(p.stockChange,p.balance,history[47+i][2]);
  assert.equal(creditCsv(p.rows).split("\r\n").slice(1,-1).join("\n"),rows.map(row=>row.join(",")).join("\n"));
 }
 for(const periods of [july,jan])for(const p of periods)assert.deepEqual(p,rolling.find(x=>x.rows[0][0]===p.rows[0][0]));
 assert.equal(rolling[0].total,193830);assert.equal(rolling[0].flowChange.percent,-16.72);
 assert.equal(rolling[0].stockChange.percent,-1.70);
 // The August and October revisions also affect previous twelve-month sums.
 assert.equal(rolling[1].total,198337);assert.equal(rolling[1].flowChange.percent,-14.76);
 assert.equal(rolling[1].stockChange.percent,.19);
 assert.equal(rolling[2].total,204349);assert.equal(rolling[3].total,210246);
 assert.equal(rolling.at(-1).stockChange.previous,65622);
 assert.equal(rolling.at(-1).flowChange,null);
 const {creditReport}=ctx.module.exports;
 const format=n=>n===null?"—":n.toLocaleString("pt-BR");
 const sign=n=>n>0?"+":n<0?"-":"";
 const dateLabel=m=>m.slice(5)+"/"+m.slice(0,4);
 let files=0,observations=0;
 for(const [mode,periods] of [["01",jan],["07",july],["rolling",rolling],["stock",stocks]]){
  for(const period of periods){
   const end=period.rows.at(-1)[0],page=creditReport(mode,end);
   assert.match(page,/^<!doctype html><html lang="pt-BR">/);
   assert.match(page,/default-src 'none'/);
   assert.doesNotMatch(page,/<(?:script|form|iframe|img|link|object|embed|a)\b|\s(?:src|href|on\w+)=/i);
   assert.ok(page.includes("Banco Central do Brasil")&&page.includes("ODbL 1.0"));
   assert.ok(page.includes(html.match(/Dados até [^,]+, conferidos em ([0-9/]+)/)[1]));
   assert.ok(page.includes(dateLabel(period.rows[0][0])+" a "+dateLabel(end)));
   assert.ok(page.includes("R$ "+format(period.balance)+" milhões"));
   if(mode==="stock"){
    assert.doesNotMatch(page,/report-flows|Concessões no período/);
   }else assert.ok(page.includes("R$ "+format(period.total)+" milhões"));
   for(const col of mode==="stock"?[2]:[1,2]){
    const id=col===1?"report-flows":"report-stocks";
    const table=page.split('<table id="'+id+'">')[1].split("</table>")[0];
    const rows=[...table.matchAll(/<tr><th scope="row">([^<]+)<\/th>(.*?)<\/tr>/g)];
    assert.equal(rows.length,period.rows.length);
    for(const [i,[,label,cells]] of rows.entries()){
     const [date]=period.rows[i],index=history.findIndex(([m])=>m===date);
     const value=history[index][col],previous=history[index-12]?.[col]??null;
     const change=previous===null?null:value-previous;
     const points=previous?Math.floor((Math.abs(change)*10000+previous/2)/previous):null;
     const pct=previous?(points?sign(change):"")+(points/100).toFixed(2).replace(".",",")+"%":"—";
     const delta=change===null?"—":sign(change)+format(Math.abs(change));
     assert.equal(label,dateLabel(date));
     assert.deepEqual([...cells.matchAll(/<td>([^<]*)<\/td>/g)].map(m=>m[1]),[format(value),format(previous),delta,pct]);
     observations++;
    }
   }
   files++;
  }
 }
 assert.deepEqual([files,observations],[227,5205]);
 for(const pair of [["stock","2026-10"],["rolling","2012-01"],["07","2025-12"],["01","<img>"],["constructor","2026-11"]])
  assert.throws(()=>creditReport(...pair));
 console.log("BCB standalone reports:",files,"periods,",observations,"monthly comparisons.");
 console.log("BCB: 178 rolling windows, prior 12-month flows, month-end balances and 237 monthly CSV rows.");
}
assert.equal(annual("32877","1",0,0).rows.at(-1).value,533656294);
assert.equal(annual("32886","1",0,0).unit,"milheiros");

// PAM 215 is published in nominal thousands of reais. Rebuild each ratio
// from its corresponding physical year, independently of annual()'s offset.
{
 const counts=[0,0,0],ties=[0,0,0];
 let cells=0;
 for(const [code,[,table]] of Object.entries(HISTORY)){
  if(![1612,1613].includes(table))continue;
  for(const [place,[ha,tonnes]] of Object.entries(PRODUCTION[code])){
   const source=annual(code,place,3,0).rows;
   assert.equal(source[0].year,Math.max(1995,2026-ha.length));
   assert.equal(source.at(-1).year,2025);
   cells+=source.length;
   for(const metric of [3,4,5]){
    const report=annual(code,place,metric,0);
    assert.equal(report.unit,["mil R$","R$/ha","R$/t"][metric-3]);
    counts[metric-3]+=report.valid.length;
    const [header,...csv]=historyCsv(code,place,metric,0).trimEnd().split("\r\n");
    assert.match(header,/;area_ha;producao_t;valor_producao_mil_reais_nominais;unidade;valor$/);
    for(const [i,{year,raw,tonnes:t,thousands:k,value}] of report.rows.entries()){
     assert.equal(raw,ha.at(year-2026));
     assert.equal(t,tonnes.at(year-2026));
     assert.equal(k,source[i].thousands);
     const divisor=metric===4?raw:t;
     let expected=null;
     if(Number.isInteger(k)){
      if(metric===3)expected=k;
      else if(Number.isInteger(divisor)&&divisor>0){
       const cents=k*100000,rest=cents%divisor;
       if(2*rest===divisor)ties[metric-3]++;
       expected=((cents-rest)/divisor+(2*rest>=divisor?1:0))/100;
      }
     }
     assert.equal(value,expected);
     assert.deepEqual(csv[i].split(";").slice(6),[year,raw,t,k,report.unit,
      value===null?"":(metric===3?String(expected):expected.toFixed(2).replace(".",","))].map(String));
    }
    for(const n of [5,10,20])assert.deepEqual(annual(code,place,metric,n).rows,report.rows.slice(-n));
   }
  }
 }
 assert.equal(cells,66080);
 assert.deepEqual(counts,[25573,25566,25566]);
 assert.deepEqual(ties,[0,33,22]);
 const row=(code,place,metric,year)=>annual(code,place,metric,0).rows.find(x=>x.year===year);
 for(const [name,id] of [["watermelon","2709"],["melon","2710"]]){
  assert.equal(source(name,"24",2002),"https://apisidra.ibge.gov.br/values/t/1612/n3/24/v/216,214,215/p/2001,2002/c81/"+id);
  assert.throws(()=>source(name,"24",2001));
  for(const metric of [0,1,2,3,4,5])assert.equal(annual(id,"1",metric,0).rows[0].year,2001);
 }
 assert.equal(row("2709","1",1,2001).value,1450324);
 assert.equal(row("2709","1",4,2001).value,3471.39);
 assert.equal(row("2710","24",4,2025).value,54886.52);
 assert.equal(row("2710","24",5,2025).value,2007.48);
 assert.equal(row("2748","43",2,1974).raw,35000);
 assert.equal(row("2748","43",2,1974).tonnes,342000);
 assert.equal(row("2748","43",4,1994),undefined);
 assert.equal(row("2748","43",4,1995).value,6288.65);
 assert.equal(row("2748","43",5,1995).value,498.35);
 assert.equal(row("2723","31",2,2001),undefined);
 assert.equal(row("2720","1",2,2000),undefined);
 assert.equal(row("2733","41",2,2000),undefined);
 assert.equal(row("2730","32",5,2001).value,0);
 assert.equal(row("2689","13",4,2005).value,null);
 assert.equal(row("2689","13",4,2006).value,0);
 assert.equal(row("2714","24",3,1998).value,0);
 assert.equal(row("2714","24",5,1998).value,null);
 assert.equal(row("2689","23",5,2013).value,3015.63);
 assert.equal(row("2692","35",4,1997).value,459.83);
 assert.equal(row("2713","41",4,2025).value,7282.14);
 assert.equal(row("2713","41",5,2025).value,1997.51);
 for(const metric of [1,2,4,5])assert.throws(()=>annual("2682","1",metric,5));
 for(const metric of [3,6])assert.throws(()=>annual("2670","1",metric,5));
 assert.throws(()=>annual("2713","41",6,5));
 console.log("PAM nominal value cells:",cells,"valid totals and ratios:",counts,"half-cent ties:",ties);
}

// Rebuild real values from the monthly series in Mercado. Verify the numerator,
// denominator, year and CSV independently of the sums embedded in the dashboard.
{
 const market=fs.readFileSync(path.join(__dirname,"../docs/mercado.html"),"utf8");
 const [,ipca]=JSON.parse(market.match(/^const PUBLIC_IPCA=(.*);$/m)[1]);
 const sums={};
 for(const [date,v] of ipca){
  const year=date.slice(0,4);
  if(+year>=1995&&+year<=2025)sums[year]=(sums[year]??0n)+BigInt(Math.round(Number(v)*100));
 }
 const toCSV=x=>(Number(x)/100).toFixed(2).replace(".",",");
 let values=0;
 for(const [code,[,table]] of Object.entries(HISTORY)){
  if(![1612,1613].includes(table))continue;
  for(const place of Object.keys(PRODUCTION[code]))for(const metric of [3,4,5]){
   const r=annual(code,place,metric,0,"2025");
   const [header,...rows]=historyCsv(code,place,metric,0,"2025").trimEnd().split("\r\n");
   assert.match(header,/soma_12_indices_ipca_ano;soma_12_indices_ipca_base;ano_base_ipca;/);
   for(const [i,row] of r.rows.entries()){
    const {year,thousands:k}=row,unit=metric===3?1:metric===4?row.raw:row.tonnes;
    let result=null;
    if(Number.isInteger(k)&&unit>0){
     const n=BigInt(k)*sums[2025]*(metric===3?100n:100000n),d=BigInt(unit)*sums[year];
     result=n/d+(2n*(n%d)>=d?1n:0n);
     values++;
    }
    assert.equal(row.value,result===null?null:Number(result)/100);
    assert.deepEqual(rows[i].split(";").slice(9),[String(k),toCSV(sums[year]),"87610,10","2025",r.unit,result===null?"":toCSV(result)]);
   }
   if(r.valid.length<2||!r.valid[0].value)assert.equal(r.change,null);
   else assert.ok(Number.isFinite(r.change));
  }
 }
 assert.equal(values,76705);
 const real=(code,place,metric,span=0)=>annual(code,place,metric,span,"2025");
 const year=(code,place,metric,y)=>real(code,place,metric).rows.find(r=>r.year===y).value;
 assert.equal(year("2709","1",4,2001),14498.79);
 assert.equal(year("2709","1",5,2001),773.85);
 assert.equal(year("2733","41",4,2001),21143.99);
 assert.equal(year("2733","41",5,2001),959.05);
 assert.equal(year("2748","43",4,1995),40232.98);
 assert.equal(year("2748","43",5,1995),3188.31);
 assert.equal(year("2713","41",3,1995),5330427.94);
 assert.equal(year("2713","41",4,1995),2416.06);
 assert.equal(year("2713","41",5,1995),936.08);
 assert.equal(year("109179","24",4,2013),981.86); // rounding the corrected total first gives 981.87
 assert.equal(year("2736","43",4,2025),27390.63);
 assert.equal(real("2713","41",4).change,201.41);
 assert.equal(real("2713","41",4,5).change,-33.71);
 assert.equal(real("2713","41",4,10).change,33.76);
 assert.throws(()=>real("2713","41",2));
 assert.throws(()=>annual("2713","41",4,5,"2026"));
 console.log("Real annual values independently rebuilt from monthly IPCA:",values);

 // SIDRA reports milk and eggs in thousands, fry per thousand, and other goods by kg.
 // Rebuild from original vectors, using independent product codes and exact remainders.
 const source=JSON.parse(html.match(/^const PPM_VALUES=(.*);$/m)[1]);
 const counts=[0,0],ties=[0,0];
 let cells=0,zeros=0,missing=0;
 for(const [code,[,table,u]] of Object.entries(HISTORY)){
  if(![74,3940].includes(table))continue;
  const [unit,multiplier]=code==="2682"?["R$/L",1n]:["2685","2686"].includes(code)?["R$/dúzia",1n]:
    [["32886","32888","32890"].includes(code)?"R$/milheiro":"R$/kg",1000n];
  for(const [place,[physical]] of Object.entries(PRODUCTION[code])){
   const rawValues=source[code][place].split(",");
   cells+=rawValues.length;
   for(const metric of [3,6])for(const basis of ["nominal","2025"]){
    const report=annual(code,place,metric,0,basis),adjusted=basis==="2025";
    assert.equal(report.unit,metric===3?"mil R$":unit);
    assert.equal(report.rows.length,table===74?31:13);
    assert.equal(report.rows.length,rawValues.length);
    const [header,...csv]=historyCsv(code,place,metric,0,basis).trimEnd().split("\r\n");
    assert.match(header,/;quantidade_original;unidade_quantidade;valor_producao_mil_reais_nominais;/);
    for(const [i,{year,raw,thousands:k,value}] of report.rows.entries()){
     assert.equal(raw,physical.at(year-2026));
     assert.equal(String(k),rawValues[i]);
     let expected=null;
     if(Number.isInteger(k)&&(metric===3||raw>0)){
      const n=BigInt(k)*(metric===3?1n:multiplier)*100n*(adjusted?sums[2025]:1n);
      const d=(metric===3?1n:BigInt(raw))*(adjusted?sums[year]:1n);
      if(2n*(n%d)===d)ties[+adjusted]++;
      expected=n/d+(2n*(n%d)>=d?1n:0n);
      if(!adjusted)counts[metric===3?0:1]++;
      if(metric===6&&!adjusted&&k===0)zeros++;
     }else if(metric===3&&!adjusted)missing++;
     assert.equal(value,expected===null?null:Number(expected)/100);
     assert.deepEqual(csv[i].split(";").slice(6),[String(year),String(raw),u,String(k),
      ...(adjusted?[toCSV(sums[year]),"87610,10","2025"]:[]),report.unit,
      expected===null?"":metric===3&&!adjusted?String(k):toCSV(expected)]);
    }
    for(const n of [5,10,20])assert.deepEqual(annual(code,place,metric,n,basis).rows,report.rows.slice(-n));
   }
  }
 }
 assert.deepEqual([cells,missing,zeros],[13580,4804,21]);
 assert.deepEqual(counts,[8776,8773]);
 assert.deepEqual(ties,[12,1]);
 assert.equal(real("2682","1",6,5).change,.77);
 assert.equal(real("2685","1",6,5).change,11.63);
 assert.equal(real("2687","1",6,5).change,-10.95);
 assert.equal(real("32886","1",6,5).change,-5.26);
 assert.equal(year("2686","17",6,2025),null);
 assert.equal(year("2686","17",3,2025),1);
 assert.equal(year("32861","22",6,2018),15.43);
 assert.equal(annual("32861","22",6,0).rows.find(r=>r.year===2018).value,10.63);
 console.log("PPM value cells:",cells,"valid totals and ratios:",counts,"half-cent ties:",ties);
}

// The public fragment must name the same physical observation in both pages.
{
 const {regionalRequest}=ctx.module.exports;
 const guide={module:{exports:{}}};
 const page=fs.readFileSync(path.join(__dirname,"../docs/projeto.html"),"utf8");
 vm.runInNewContext(page.match(/<script>([\s\S]*?)<\/script>/)[1],guide);
 const crops=JSON.parse(html.match(/^const guidedCrops=(.*);$/m)[1]);
 assert.equal(Object.keys(crops).length,69);
 let accepted=0,missing=0;
 for(const [code,key] of Object.entries(crops)){
  for(const [place,[area,tonnes]] of Object.entries(PRODUCTION[code])){
   for(let i=0;i<area.length;i++){
    const year=String(2026-area.length+i),record=regionalRequest("#pam-"+key+"-"+place+"-"+year);
    const rate=guide.module.exports.regionalYield(key,place,year);
    if(area[i]>0&&tonnes[i]>0){
     assert.deepEqual({...record},{code,place,year});
     assert.ok(Number(rate)>0);accepted++;
    }else{
     assert.equal(record,null);assert.equal(rate,null);missing++;
    }
   }
  }
 }
 assert.equal(accepted,33710);assert.equal(missing,47994);
 for(const invalid of ["#pam-melao-24-2000","#pam-melancia-1-2000","#pam-cafe-31-2001","#pam-banana-1-2000","#pam-laranja-41-2000","#pam-cafe-31-2011","#pam-cafe-31-2026","#pam-milho-01-2025","#pam-soja-99-2025",
                       "#pam-constructor-41-2025","#pam-leite-1-2025","#pam-soja-41-2025\n","#pam-soja-41-2025?x=123"])
  assert.equal(regionalRequest(invalid),null);
 console.log("Plan to dashboard and back:",accepted,"public references and",missing,"gaps.");

 const {compareDairy,dairyComparison,historyPair,historyReport}=ctx.module.exports;
 const signed=new Intl.NumberFormat("pt-BR",{signDisplay:"exceptZero",minimumFractionDigits:2,maximumFractionDigits:2});
 const amount=new Intl.NumberFormat("pt-BR",{minimumFractionDigits:2,maximumFractionDigits:2});
 function percent(a,b){
  const delta=b-a,cents=(delta<0n?-delta:delta)*10000n;
  const rounded=cents/a+(cents%a*2n>=a?1n:0n);
  return signed.format(Number(delta<0n?-rounded:rounded)/100)+"%";
 }
 let milk=0,gaps=0,pairs=0,differ=0;
 for(const place of Object.keys(PRODUCTION["2682"])){
  const source=new Map(guide.module.exports.dairyHistory(place).map(r=>[r.year,r]));
  const report=annual("2682",place,7,0),[header,...csv]=historyCsv("2682",place,7,0).trimEnd().split("\r\n");
  assert.equal(report.unit,"L/vaca");
  assert.equal(report.rows.length,52);
  assert.equal(report.monetary,false);
  assert.match(header,/;quantidade_original;unidade_quantidade;tabela_vacas;vacas_ordenhadas_cabecas;unidade;valor$/);
  for(const [i,row] of report.rows.entries()){
   const year=String(1974+i),item=source.get(year),link=regionalRequest("#ppm-leite-"+place+"-"+year);
   assert.equal(String(row.year),year);
   if(!item){
    assert.equal(link,null);
    assert.equal(row.value,null);
    assert.deepEqual(csv[i].split(";").slice(7),["...","mil litros","94","...","L/vaca",""]);
    gaps++;
    continue;
   }
   assert.deepEqual({...link},{code:"2682",place,year});
   assert.equal(row.value.toFixed(2),item.liters);
   assert.deepEqual(csv[i].split(";").slice(7),[item.milk,"mil litros","94",item.cows,"L/vaca",item.liters.replace(".",",")]);
   assert.deepEqual({...compareDairy(String(Number(item.milk)*1000),item.cows,row)},{ownYield:row.value,delta:0,pct:0});
   milk++;
   if(row.year>=2001){
    const previous=source.get(String(row.year-1));
    const a=BigInt(previous.milk),b=BigInt(item.milk),c=BigInt(previous.cows),d=BigInt(item.cows);
    const change=percent(a*d,b*c);
    if(change!==percent(BigInt(previous.liters.replace(".","")),BigInt(item.liters.replace(".",""))))differ++;
    const pair=historyPair("2682",place,row.year);
    assert.equal(pair.metrics.length,3); // SIDRA 74 JSON stays independent of the local supplement.
    const dairy=dairyComparison(pair),file=historyReport("2682",place,row.year);
    const geo=place==="1"?"n1/all":"n3/"+place;
    assert.equal(dairy.url,"https://apisidra.ibge.gov.br/values/t/94/"+geo+"/v/107/p/"+(row.year-1)+","+year);
    assert.equal(dairy.changes,"Vacas ordenhadas "+percent(c,d)+" · Litros por vaca "+change+".");
    for(const [j,obs] of [previous,item].entries()){
     const expected=obs.year+" · "+Number(obs.cows).toLocaleString("pt-BR")+" vacas e "+amount.format(Number(obs.liters))+" L/vaca.";
     assert.equal(dairy.years[j],expected);assert.ok(file.includes(expected));
    }
    assert.ok(file.includes(dairy.url)&&file.includes(dairy.changes));
    pairs++;
   }
  }
  for(const span of [5,10,20])assert.deepEqual(annual("2682",place,7,span).rows,report.rows.slice(-span));
 }
 assert.deepEqual([milk,gaps,pairs,differ],[1435,21,700,33]);
 assert.equal(dairyComparison(snapshot("milk")),null);
 assert.equal(dairyComparison(parsed),null);
 assert.equal(dairyComparison(historyPair("2670","31",2025)),null);
 const absent=historyPair("2682","1",2025);
 absent.metrics[0].previous=null;
 assert.equal(dairyComparison(absent),null);
 for(const ref of ["#ppm-leite-01-2025","#ppm-leite-1-2026","#ppm-leite-14-1990","#ppm-leite-31-2025?x=1",
  "#ppm-ovos-1-2025","#ppm-leite-99-1974","#ppm-leite-17-1988","#ppm-leite-1-2025\n"])assert.equal(regionalRequest(ref),null);
 for(const code of ["2685","2670","2713","32886"])assert.throws(()=>annual(code,"1",7,0));
 assert.throws(()=>annual("2682","1",7,0,"2025"));
 const ref=annual("2682","1",7,0).rows.at(-1);
 assert.deepEqual({...compareDairy("100000","40",ref)},{ownYield:2500,delta:1.31,pct:.05});
 assert.deepEqual({...compareDairy("0","1",ref)},{ownYield:0,delta:-2498.69,pct:-100});
 assert.deepEqual({...compareDairy("0,995","1",{raw:1,cows:1000})},{ownYield:1,delta:-.01,pct:-.5});
 for(const value of ["-1","1e8","2.300","0,0000001","1000000000000,000001",""])assert.throws(()=>compareDairy(value,"1",ref));
 for(const count of ["0","1,5","1.5","1e2","-1","1000000000",""])assert.throws(()=>compareDairy("10",count,ref));
 assert.throws(()=>compareDairy("10","1",null));
 console.log("Milk, milked cows and farm comparisons:",milk,"public references and",gaps,"gaps.");
}

// Rebuild all pairs from annual columns, independently of rounded cards.
{
 const {historyPair,historyReport,pairPlanLinks}=ctx.module.exports;
 const mapping=JSON.parse(html.match(/^const guidedCrops=(.*);$/m)[1]);
 const coverage=[0,0,0];
 assert.equal(pairPlanLinks(snapshot("soybean")).length,0);
 const reportNumber=new Intl.NumberFormat("pt-BR",{maximumFractionDigits:2});
 const reportAmount=new Intl.NumberFormat("pt-BR",{minimumFractionDigits:2,maximumFractionDigits:2});
 const totals={...JSON.parse(html.match(/^const PAM_VALUES=(.*);$/m)[1]),...JSON.parse(html.match(/^const PPM_VALUES=(.*);$/m)[1])};
 let seen=0,allowed=0,partial=0,metrics=0,changes=0;
 const raw=(v,scale=1)=>Number.isSafeInteger(v)?[BigInt(v*scale),1n]:null;
 const per=(a,b,scale=1)=>a&&b&&b[0]>0n?[a[0]*BigInt(scale),b[0]]:null;
 const value=f=>f===null?null:Number(f[0])/Number(f[1]);
 for(const [id,places] of Object.entries(PRODUCTION)){
  if(![1612,1613].includes(HISTORY[id][1])&&!["2670","2682"].includes(id)){
   assert.equal(historyPair(id,"1",2025),null);
   continue;
  }
  const first=["31619","31620","45981","83385","83386","83387"].includes(id)?2013:
   id==="2723"?2003:Math.max(2001,2027-places["1"][0].length);
  for(const [place,series] of Object.entries(places)){
   const money=totals[id]?.[place].split(",").map(v=>/^\d+$/.test(v)?Number(v):null);
   function expected(year){
    const idx=year-2026,v=series[0].at(idx);
    if(id==="2670")return [raw(v)];
    const brl=raw(money.at(idx),1000);
    if(id==="2682")return [raw(v,1000),brl,per(brl,raw(v,1000))];
    const ha=raw(v),tonnes=raw(series[1].at(idx));
    return [ha,tonnes,brl,per(tonnes,ha,1000),per(brl,tonnes),per(brl,ha)];
   }
   for(let year=2001;year<=2025;year++){
    seen++;
    const report=historyPair(id,place,year),prev=expected(year-1),now=expected(year);
    if(year<first||!prev.some((v,i)=>v&&now[i])){assert.equal(report,null);continue;}
    allowed++;
    if(prev.includes(null)||now.includes(null))partial++;
    assert.equal(report.origin,"history");
    assert.equal(report.url,source(report.product,place,year));
    assert.equal(report.metrics.length,now.length);
    const options=pairPlanLinks(report);
    const yields=mapping[id]?[prev[3],now[3]]:[];
    const expectedYears=yields.flatMap((v,i)=>value(v)>0?[year-1+i]:[]);
    assert.deepEqual(Array.from(options,o=>o.year),expectedYears);
    for(const o of options){
     assert.equal(o.href,"projeto.html#pam-"+mapping[id]+"-"+place+"-"+o.year);
     assert.equal(o.rate,value(o.year===year?now[3]:prev[3]));
    }
    coverage[options.length]++;
    const file=historyReport(id,place,year);
    assert.ok(file.includes(report.url)&&file.includes("default-src 'none'"));
    assert.doesNotMatch(file,/<(?:script|form|iframe|img|object|input)\b|(?:href|src)=|\b(?:NaN|Infinity|undefined)\b/i);
    const cells=Array.from(file.matchAll(/<td><span aria-hidden="true">[^<]+<\/span>([^<]+)<\/td>/g),x=>x[1]);
    for(const m of report.metrics){
     if(m.previous===null&&m.current===null)continue;
     const fmt=m.key.includes("_brl")?reportAmount:reportNumber;
     for(const n of [m.previous,m.current])assert.equal(cells.shift(),n===null?"—":fmt.format(n));
     assert.equal(cells.shift(),m.change===null?"—":(m.displayChange>0?"+":"")+reportAmount.format(m.displayChange)+"%");
    }
    const columns=money?[...series,totals[id][place].split(",").map(v=>v===""?"...":/^\d+$/.test(v)?Number(v):v)]:series;
    for(const column of columns)for(const y of [year-1,year]){
     const rawValue=column.at(y-2026);
     assert.equal(cells.shift(),Number.isInteger(rawValue)?reportNumber.format(rawValue):rawValue);
    }
    assert.equal(cells.length,0);
    for(const [i,m] of report.metrics.entries()){
     metrics++;
     const old=prev[i],next=now[i];
     assert.equal(m.previous,value(old));assert.equal(m.current,value(next));
     if(!old||!next||!old[0]){assert.equal(m.change,null);continue;}
     changes++;
     const base=old[0]*next[1],delta=next[0]*old[1]-base;
     const cents=(delta<0n?-delta:delta)*10000n;
     const rounded=cents/base+(cents%base*2n>=base?1n:0n);
     assert.equal(m.displayChange,Number(delta<0n?-rounded:rounded)/100);
     // Unit factors cancel before division in the UI. Allow floating-point noise only on the unrounded ratio.
     const expectedChange=Number(100n*delta)/Number(base);
     near(m.change,expectedChange,4*Number.EPSILON*Math.max(1,Math.abs(expectedChange)));
    }
   }
  }
 }
 assert.deepEqual(coverage,[2463,2,20354]);
 const melon=historyPair("2710","24",2025);
 assert.equal(pairPlanLinks({...melon,origin:"local"}).length,0);
 assert.deepEqual([seen,allowed,partial,metrics,changes],[58100,22819,6,131314,131260]);
 for(const invalid of [["2713","__proto__",2024],["__proto__","1",2025],["2670","31","2024"],["2713","1",2026],["2713","3106200",2024]]){
  assert.equal(historyPair(...invalid),null);
  assert.throws(()=>historyReport(...invalid));
 }
 assert.throws(()=>historyReport("83384","43",2025)); // A single PAM year is insufficient.
 assert.throws(()=>historyReport("2713","1<img>",2025));
 assert.match(historyReport("2733","35",2002),/2001 em 22\/12\/2026.*2002.*13\/12\/2026.*17\/12\/2026/);
 assert.match(historyReport("2710","24",2025),/preliminares[\s\S]*29\/12\/2026/);
 assert.match(historyReport("2689","27",2013),/\+228,13%/);
 assert.match(historyReport("2691","21",2022),/-2,63%/);
 console.log("Adjacent-year regional comparisons and static reports:",{seen,allowed,partial,metrics,changes});
}
