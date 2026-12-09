const assert=require("node:assert/strict"),fs=require("node:fs"),path=require("node:path"),vm=require("node:vm"),crypto=require("node:crypto");
const html=fs.readFileSync(path.join(__dirname,"../docs/liquidez.html"),"utf8");
const script=html.match(/<script>([\s\S]*?)<\/script>/)[1];
const context={module:{exports:{}},TextEncoder};vm.runInNewContext(script,context);
const {calc,stress,toCsv,parseBudgetCsv,budgetCsv,budgetTemplate}=context.module.exports;
const months=Array.from({length:12},(_,i)=>({receipts:i===5?24000:0,operating:1000,taxes:0,capital:0,debt:500,funding:0}));
const [b,s]=stress(months,3000,1000,-20,15);
const near=(a,b)=>assert.ok(Math.abs(a-b)<1e-8,a+" != "+b);
near(b.coverage,2);near(b.closing,9000);near(b.min,-4500);near(b.required,8500);near(b.shortfall,5500);
assert.equal(b.minMonth,5);assert.deepEqual(Array.from(b.monthsBelow),[2,3,4,5]);
near(s.coverage,.9);near(s.closing,2400);near(s.min,-5250);near(s.required,9250);
assert.equal(calc(months.map(m=>({...m,debt:0})),0,0).coverage,null);
near(calc(months.map(m=>({...m,funding:1000})),3000,1000).coverage,2);
assert.throws(()=>stress(months.slice(1),3000,1000,-20,15));
assert.throws(()=>stress(months,3000,1000,-101,15));
assert.throws(()=>stress(months.map(m=>({...m,debt:-1})),3000,1000,-20,15));
assert.match(toCsv([b,s]),/Base;5;[-\d,]+;0,00;1000,00/);
assert.equal(toCsv([b,s]).trim().split(/\r?\n/).length,25);
const hash=crypto.createHash("sha256").update(script,"utf8").digest("base64");
assert.ok(html.includes("script-src 'sha256-"+hash+"'"));
assert.ok(html.includes("connect-src 'none'"));
assert.ok(html.includes("form-action 'none'"));
assert.ok(html.includes('name="referrer" content="no-referrer"'));
assert.ok(!/<script[^>]+src=/i.test(html));
assert.ok(!/\b(?:fetch|XMLHttpRequest|localStorage|sessionStorage|sendBeacon)\b/.test(script));
console.log("Seasonal cash liquidity: reference cases, validation, CSV and CSP checks passed.");

const template=budgetTemplate(),parsed=parseBudgetCsv(template);
assert.equal(budgetCsv(parsed),template);
assert.equal(JSON.stringify(parsed),JSON.stringify(months));
assert.equal(JSON.stringify(parseBudgetCsv(budgetCsv(parsed,","))),JSON.stringify(months));
const decimal=template.replace("1;0,00;1000,00","1;12,34;0,01");
near(parseBudgetCsv(decimal)[0].receipts,12.34);
near(parseBudgetCsv(decimal)[0].operating,.01);
near(parseBudgetCsv(decimal.replace("12,34","12.34"))[0].receipts,12.34);
const quoted=template.replace(/^\uFEFF/,"").trim().split(/\r?\n/).map(line=>line.split(";").map(x=>'"'+x+'"').join(";")).join("\n");
assert.equal(JSON.stringify(parseBudgetCsv(quoted)),JSON.stringify(months));
for(const invalid of ["=1+1","-1","1e3","NaN","1.000,00","1000000000001","0,001","", "R$ 100", "nome privado"]){
 assert.throws(()=>parseBudgetCsv(template.replace("1;0,00;","1;"+invalid+";")),/Mês 1/);
}
assert.throws(()=>parseBudgetCsv(template.replace("recebimentos","nome_cliente")),/Cabeçalho/);
assert.throws(()=>parseBudgetCsv(template.replace("\r\n2;","\r\n1;")),/Mês 2/);
assert.throws(()=>parseBudgetCsv(template+"13;0;0;0;0;0;0"));
assert.throws(()=>parseBudgetCsv("x".repeat(32769)));
assert.throws(()=>budgetCsv(months.map(m=>({...m,receipts:.001}))));
near(stress(parsed,3000,1000,-20,15)[0].closing,9000);
console.log("Local budget CSV: two dialects, roundtrip, invalid cells, strict schema and no formula evaluation passed.");

const merge=context.module.exports.replaceColumns;
const component=parsed.map((m,i)=>({receipts:i===5?900000:0,operating:i<5?100000:0,taxes:0,capital:0,debt:0,funding:0}));
const replaced=merge(parsed,component,"crop");
assert.equal(JSON.stringify(merge(replaced,component,"crop")),JSON.stringify(replaced));
assert.equal(replaced[5].receipts,900000);assert.equal(replaced[0].debt,500);
assert.throws(()=>merge(parsed,parsed,"crop"));

const {cashText}=context.module.exports;
const zero={receipts:0,operating:0,taxes:0,capital:0,debt:0,funding:0};
const cancellation=[{...zero,receipts:.3,operating:.1,debt:.2},...Array.from({length:11},()=>({...zero}))];
const exactZero=calc(cancellation,0,0);
assert.equal(exactZero.closing,0);
assert.equal(exactZero.min,0);
assert.equal(exactZero.minMonth,0);
assert.equal(exactZero.monthsBelow.length,0);
assert.equal(cashText(exactZero,"closing"),"0.00");
const half=stress([{...zero,receipts:.01,operating:.01},...cancellation.slice(1)],0,0,-50,0)[1];
assert.equal(cashText(half.rows[0],"net"),"-0.01");
assert.equal(cashText(half,"closing"),"-0.01");
assert.equal(half.minMonth,1);
const large=calc(Array.from({length:12},()=>({...zero,receipts:999999999999.99})),0,0);
assert.equal(cashText(large,"closing"),"11999999999999.88");
assert.ok(toCsv([exactZero,half]).includes("Estresse;1;0,00;0,01;0,01;0,00;0,00;0,00;0,00;-0,01;-0,01;-0,01;0,01"));
if(process.argv.includes("--parity")){
 const cases=JSON.parse(fs.readFileSync(0,"utf8"));
 const output=cases.map(c=>{
  const reports=stress(c.months,c.opening,c.reserve,c.receiptShock,c.costShock);
  return {csv:toCsv(reports),reports:reports.map(r=>({minMonth:r.minMonth,monthsBelow:r.monthsBelow,
    coverage:r.coverage,values:Object.fromEntries(["opening","reserve",...["receipts","operating","taxes","capital","debt","funding"],"available","afterDebt","closing","min","shortfall","required","gap"].map(k=>[k,cashText(r,k)]))}))};
 });
 console.log("Cashflow parity: "+JSON.stringify(output));
}
