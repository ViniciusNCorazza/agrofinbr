const assert=require("node:assert/strict"),fs=require("node:fs"),path=require("node:path"),vm=require("node:vm"),crypto=require("node:crypto");
const html=fs.readFileSync(path.join(__dirname,"../docs/safra.html"),"utf8"),script=html.match(/<script>([\s\S]*?)<\/script>/)[1],ctx={module:{exports:{}}};vm.runInNewContext(script,ctx);
const {calculate,number,example,parse}=ctx.module.exports,r=calculate(example);
assert.equal(number(r.base.total_revenue),900000);
assert.equal(number(r.base.layers[2].margin_total),250000);
assert.equal(number(r.stress.layers[2].margin_total),-52000);
assert.equal(r.stress.coverage,"covers_cot_only");
const d=calculate({...example,mode:"detail",coe:"100000"});
assert.equal(number(d.base.layers[0].cost_per_ha),5000);
assert.equal(number(d.base.layers[2].margin_total),250000);
const q=calculate({...example,mode:"quick",groups:["invalid"]});
assert.equal(number(q.base.layers[0].cost_per_ha),5000);
assert.equal(number(parse("12,50")),12.5);
const failed=calculate({...example,yieldShock:"-100",priceShock:"0",costShock:"0"});
assert.equal(failed.stress.layers[2].cost_per_sold_unit,null);
assert.equal(number(failed.stress.layers[2].margin_total),-650000);
const eq=calculate({...example,area:"1",yield:"0,1",price:"0,2",coe:"0,02",cot:"0",ct:"0"});
assert.equal(eq.base.coverage,"covers_ct");assert.equal(number(eq.base.layers[2].margin_total),0);
for(const bad of ["-1","1e2","1.000,00","NaN","","0.0000001","1000000001"])assert.throws(()=>calculate({...example,area:bad}));
assert.throws(()=>calculate({...example,area:"0"}));assert.throws(()=>calculate({...example,yieldShock:"-101"}));
assert.ok(html.includes("script-src 'sha256-"+crypto.createHash("sha256").update(script,"utf8").digest("base64")+"'"));
assert.ok(html.includes("connect-src 'none'"));assert.ok(html.includes("form-action 'none'"));
assert.ok(!/\b(?:innerHTML|fetch|XMLHttpRequest|localStorage|sessionStorage|sendBeacon)\b/.test(script));
console.log("Crop season: quick and detailed inputs, no double counting, downside, zero yield, exact coverage and CSP passed.");
console.log("Crop reference:",JSON.stringify(r,(_,v)=>v&&typeof v==="object"&&"n" in v&&"d" in v?number(v):v));

const {cropCash,scheduledCropCash,cropCashCsv,referenceCents,formatShareTotal}=ctx.module.exports;
const component=cropCash("1000,01","100.01",6,1,3);
assert.deepEqual(Array.from(component.slice(0,3),x=>x.operating),[3334n,3334n,3333n]);
assert.equal(component[5].receipts,100001n);
assert.match(cropCashCsv(component),/6;1000,01;0,00;0,00;0,00;0,00;0,00/);
assert.equal(referenceCents(r.base.total_revenue),"900000.00");
assert.throws(()=>cropCash("1.001","10",6,1,5));
assert.throws(()=>cropCash("1","10",6,5,1));

const zeroShares=()=>Array(12).fill("0");
const rSched=zeroShares();rSched[5]="33,33";rSched[7]="33,33";rSched[9]="33,34";
const cSched=zeroShares();cSched[0]="35";cSched[1]="25";cSched[3]="20";cSched[4]="20";
const scheduled=scheduledCropCash("100.01","1000,01",rSched,cSched);
assert.deepEqual([scheduled[5].receipts,scheduled[7].receipts,scheduled[9].receipts],[3333n,3333n,3335n]);
assert.deepEqual([scheduled[0].operating,scheduled[1].operating,scheduled[3].operating,scheduled[4].operating],[35001n,25000n,20000n,20000n]);
const tieR=zeroShares();tieR[3]="50";tieR[8]="50";
const tieC=zeroShares();tieC[0]="100";
const tie=scheduledCropCash("0.01","0.00",tieR,tieC);
assert.equal(tie[3].receipts,1n);assert.equal(tie[8].receipts,0n);
assert.match(cropCashCsv(scheduled),/10;33,35;0,00;0,00;0,00;0,00;0,00/);
const fullMonth=Array.from({length:12},(_,i)=>i===0?"100":"0");
for(const badShare of ["-1","100.000001","0.0000001","abc"]){
 assert.throws(()=>scheduledCropCash("100","100",[badShare,...Array(11).fill("0")],fullMonth));
}
assert.throws(()=>scheduledCropCash("100","100",Array(12).fill("10"),fullMonth));
assert.throws(()=>scheduledCropCash("100","100",["100"],fullMonth));
console.log("Scheduled cash reference:",JSON.stringify(scheduled.map(x=>[x.receipts.toString(),x.operating.toString()])));

// Six-decimal schedule totals are not rounded to a misleading 100%.
assert.equal(formatShareTotal(99999999n),"99,999999% (ajuste para 100%)");
assert.equal(formatShareTotal(100000000n),"100% (OK)");
assert.equal(formatShareTotal(100000001n),"100,000001% (ajuste para 100%)");
const edgeR=zeroShares();edgeR[0]="0.000001";edgeR[11]="99.999999";
const edgeC=zeroShares();edgeC[1]="33.333333";edgeC[2]="33.333333";edgeC[3]="33.333334";
const edge=scheduledCropCash("999999999999.99","123456789.12",edgeR,edgeC);
assert.equal(edge.reduce((a,x)=>a+x.receipts,0n),99999999999999n);
assert.equal(edge.reduce((a,x)=>a+x.operating,0n),12345678912n);
console.log("Scheduled cash boundary reference:",JSON.stringify(edge.map(x=>[x.receipts.toString(),x.operating.toString()])));

// A single harvest, first with no debt, then a twelve-month bullet loan.
// Independent arithmetic in BRL: 3000 - 500000 + 350000 = -147000 at month 5.
// Add 900000 and repay 350000 * 1.12. The project must preserve every month.
{
 const {seasonBudget,cropCash}=ctx.module.exports;
 const rows=cropCash("900000","500000",6,1,5);
 const plain=seasonBudget(rows,"3000","1000","");
 assert.equal(plain.project,null);
 assert.equal(plain.result.gap,497000000000n);
 assert.equal(plain.result.reserveGap,498000000000n);
 assert.equal(plain.result.closing,403000000000n);
 const loan={value:"350000",rate:"12",month:12};
 const plan=seasonBudget(rows,"3000","1000","2026-07",loan);
 assert.equal(plan.base.gap,plain.result.gap);
 assert.equal(plan.result.minMonth,5);
 assert.equal(plan.result.gap,147000000000n);
 assert.equal(plan.result.totals[4],392000000000n);
 assert.equal(plan.result.closing,361000000000n);
 const projectCtx={module:{exports:{}}};
 const projectHtml=fs.readFileSync(path.join(__dirname,"../docs/projeto.html"),"utf8");
 vm.runInNewContext(projectHtml.match(/<script>([\s\S]*?)<\/script>/)[1],projectCtx);
 const {parseProject,analyze}=projectCtx.module.exports;
 const reopened=analyze(parseProject(JSON.stringify(plan.project)))[0].base;
 for(let i=0;i<12;i++)assert.equal(reopened.months[i].close,plan.result.months[i].close);
 const small=seasonBudget(rows,"0","0","2026-07",{value:"0,01",rate:"0",month:1});
 assert.equal(small.result.closing,small.base.closing);
 assert.throws(()=>seasonBudget(rows,"3000","",""));
 assert.throws(()=>seasonBudget(rows,"0","0","2026-13"));
 for(const change of [{value:"0"},{month:13},{rate:"-1"},{rate:"101"},{rate:""}])
  assert.throws(()=>seasonBudget(rows,"0","0","",{...loan,...change}));
 console.log("Harvest, seasonal credit and project balances agree for all 12 months.");
}
