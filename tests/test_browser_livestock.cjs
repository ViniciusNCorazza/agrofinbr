const assert=require("node:assert/strict"),fs=require("node:fs"),path=require("node:path"),vm=require("node:vm");
const html=fs.readFileSync(path.join(__dirname,"../docs/pecuaria.html"),"utf8");
const script=html.match(/<script>([\s\S]*?)<\/script>/)[1];
const context={module:{exports:{}}};vm.runInNewContext(script,context);
const {beefCalc,milkCalc}=context.module.exports;
const near=(a,b)=>assert.ok(Math.abs(a-b)<1e-7,a+" != "+b);
const b={placed:100,sold:99,days:100,initial:360,gain:1.5,yieldPct:55,buy:3000,feed:12,other:2,fixed:10000,price:280,deduction:1,exposure:9950};
const r=beefCalc(b);
near(r.weight,510);near(r.carcass,280.5);near(r.arrobas,1851.3);near(r.cost,449300);near(r.result,63880.36);
near(r.breakEven,449300/(1851.3*.99));near(beefCalc({...b,exposure:null}).result,63180.36);
assert.equal(beefCalc({...b,sold:0,exposure:0}).breakEven,null);
assert.equal(beefCalc({...b,deduction:100}).margin,null);
assert.throws(()=>beefCalc({...b,sold:101}));
assert.throws(()=>beefCalc({...b,exposure:9899}));
assert.throws(()=>beefCalc({...b,yieldPct:0}));
const m={days:30,cows:50,produced:30000,sold:29000,price:2.5,feed:30000,other:12000,fixed:15000,otherRevenue:2000};
const d=milkCalc(m);near(d.perCow,20);near(d.result,17500);near(d.costLiter,57000/29000);near(d.breakEven,55000/29000);
assert.equal(milkCalc({...m,sold:0}).costLiter,null);
assert.equal(milkCalc({...m,otherRevenue:60000}).breakEven,0);
assert.throws(()=>milkCalc({...m,sold:30001}));
assert.throws(()=>milkCalc({...m,cows:0}));
assert.throws(()=>milkCalc({...m,feed:NaN}));
assert.ok(!/<script[^>]+src=/i.test(html));
assert.ok(!/\b(?:fetch|XMLHttpRequest|localStorage)\s*\(/.test(script));
console.log("Livestock browser formulas match Python reference examples, with zero-denominator and invalid-input checks.");

// Match the exact inline script to the CSP hash; disallow form submission and networking.
const cspHash = require("node:crypto").createHash("sha256").update(script,"utf8").digest("base64");
assert.ok(html.includes("script-src 'sha256-"+cspHash+"'"));
assert.ok(html.includes("connect-src 'none'"));
assert.ok(html.includes("form-action 'none'"));
assert.ok(html.includes("base-uri 'none'"));
assert.ok(!/script-src[^;]*unsafe-inline/.test(html));
assert.ok(html.includes('name="referrer" content="no-referrer"'));

const gain=beefCalc({...b,initialYield:50});
near(gain.nonpurchase,149300);near(gain.liveGain,14850);near(gain.carcassGain,663.3);near(gain.costCarcassGain,149300/663.3);
assert.equal(beefCalc(b).costCarcassGain,null);
assert.equal(beefCalc({...b,gain:0,initialYield:55}).costLiveGain,null);
const detail=context.module.exports.dairyDetail({days:30,cows:50,produced:30000,sold:29000,price:2.5,otherRevenue:2000,feed:30000,labor:6000,health:2000,reproduction:1000,energy:2000,other:4000,dep:7000,management:5000,opportunity:4000});
near(detail.coe,45000);near(detail.cot,57000);near(detail.ct,61000);near(detail.economicProfit,13500);near(detail.costProduced,61000/30000);near(detail.costSold,61000/29000);near(detail.ctBreakEven,59000/29000);
console.log("Practical livestock reference:",JSON.stringify({gain,detail}));
console.log("Core livestock reference:", JSON.stringify({beef: r, dairy: d}));

const {herdSchedule,cropCashCsv}=context.module.exports;
const project={module:{exports:{}}};
vm.runInNewContext(fs.readFileSync(path.join(__dirname,"../docs/projeto.html"),"utf8").match(/<script>([\s\S]*?)<\/script>/)[1],project);
const budget=herdSchedule([["receipts","300.02",1,3],["operating","10",1,1],["operating","100,01",1,3]]);
const imported=project.module.exports.readBudget(cropCashCsv(budget));
assert.equal(imported[0][0],"100.01");
assert.equal(imported[0][1],"43.34");
assert.equal(imported[1][1],"33.34");
assert.equal(imported[2][0],"100.00");
assert.equal(imported[2][1],"33.33");
assert.equal(imported[11][4],"0.00");
assert.throws(()=>herdSchedule([["operating","1.00",5,4]]));
assert.throws(()=>herdSchedule([["operating","1000000000000",1,1],["operating","0.01",1,1]]));
const {feedStress}=context.module.exports;
const beefStress=feedStress("beef",b,r,10);
near(beefStress.result,51940.36);near(beefStress.perUnit,(63880.36+119400)/9950);
near(feedStress("milk",m,d,20).result,11500);
near(feedStress("milk",m,d,20).perUnit,47500/29000);
assert.equal(feedStress("milk",m,{result:-35000},10).perUnit,null);
assert.equal(feedStress("milk",{...m,feed:0},d,10).change,null);
assert.throws(()=>feedStress("milk",m,d,101));

const {cashLimits}=context.module.exports;
const limits=(id,x,pct=0)=>cashLimits(id,x,id==="beef"?beefCalc(x):id==="milk"?milkCalc(x):context.module.exports.dairyDetail(x),pct);
const detailInputs={...m,labor:6000,health:2000,reproduction:1000,energy:2000,other:4000,dep:7000,management:5000,opportunity:4000};
const thresholds=limits("milkdetail",detailInputs,10);
assert.equal(thresholds.prices.ctBreakEven,204n);
assert.equal(thresholds.prices.coeBreakEven,149n);
assert.equal(thresholds.prices.cotBreakEven,190n);
assert.equal(thresholds.simulated,214n);
assert.equal(thresholds.perUnit,150n);
assert.equal(limits("milk",m).perUnit,163n);
assert.equal(limits("milk",{...m,sold:0}).simulated,null);
assert.equal(limits("milk",{...m,otherRevenue:60000}).simulated,0n);
assert.equal(limits("milk",{...m,otherRevenue:0,feed:0.1,other:0.2,fixed:0,sold:1}).simulated,30n);
assert.equal(limits("milk",{...m,otherRevenue:0,feed:1e-7,other:0,fixed:0,sold:1}).simulated,1n);
assert.equal(limits("beef",{...b,deduction:100}).simulated,null);
assert.equal(limits("beef",{...b,sold:0,exposure:0}).perUnit,null);
for(const pct of [-20,-10,0,10,20,30,50]){
 const value=limits("beef",b,pct);
 const cost=449300+119400*pct/100;
 assert.ok(Number(value.simulated)*1851.3*.99/100>=cost);
 assert.ok(Number(value.simulated-1n)*1851.3*.99/100<cost);
}

if(process.argv.includes("--limits")){
 const cases=JSON.parse(fs.readFileSync(0,"utf8"));
 console.log("Limits:",JSON.stringify(cases.map(([id,x,pct])=>limits(id,x,pct)),(_,v)=>typeof v==="bigint"?String(v):v));
}
