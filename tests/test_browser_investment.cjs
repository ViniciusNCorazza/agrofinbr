const assert=require("node:assert/strict"),fs=require("node:fs"),path=require("node:path"),vm=require("node:vm");
const html=fs.readFileSync(path.join(__dirname,"../docs/investimentos.html"),"utf8");
const script=html.match(/<script>([\s\S]*?)<\/script>/)[1];
const context={module:{exports:{}}};vm.runInNewContext(script,context);
const {parseFlows,investment,compare,financing,investmentCsv,financingCsv}=context.module.exports;
const {financedInvestment,financedCsv}=context.module.exports;
if(process.argv.includes("--seasonal-cases")){
 const {seasonalCredit,creditCash,datedSchedule}=context.module.exports;
 const cases=JSON.parse(fs.readFileSync(0,"utf8"));
 const results=cases.map(([p,rate,first,step,n,mode,flows])=>{
  const loan=seasonalCredit(p,rate,first,step,n,mode);
  const dated=datedSchedule(loan,"2026-07","include");
  const cash=creditCash(loan,1,"include");
  const funded=flows?financedInvestment(flows,1,2,loan,"2026-07"):null;
  return [dated,cash.rows.map(x=>Number(x.debt)),Number(cash.later),
          funded?.rows.map(x=>x.afterInitial),funded?.additional];
 });
 process.stdout.write(JSON.stringify(results));
 return;
}
if(process.argv.includes("--funded-cases")){
 const cases=JSON.parse(fs.readFileSync(0,"utf8"));
 process.stdout.write(JSON.stringify(cases.map(([flows,p,rate,n,method])=>{
  const loan=financing(p,rate,n,method);
  const r=financedInvestment(flows,1,2,loan,"2026-12");
  return [r.rows,r.asset.npv,r.equity.npv,r.equity.total,r.equity.peakCashDeficit,
          context.module.exports.financingDatedSchedule(loan,"2026-12","include"),loan.total];
 })));
 return;
}
if(process.argv.includes("--recovery-cases")){
 const cases=JSON.parse(fs.readFileSync(0,"utf8"));
 const results=cases.map(([flows,rate])=>{
  const r=investment(flows,rate);
  return [r.total,r.npv,r.payback,r.discountedPayback,r.sustainedPayback,
          r.sustainedDiscountedPayback,r.peakCashDeficit,r.peakCashDeficitPeriod];
 });
 process.stdout.write(JSON.stringify(results));
 return;
}
const near=(a,b,tol=1e-8)=>assert.ok(Math.abs(a-b)<tol,a+" != "+b);
const x=investment([-1000,550,605],10);
near(x.npv,0);near(x.irr,10);near(x.payback,1+450/605);near(x.discountedPayback,2);
near(investment([-100,80],-30).irr,-20);
assert.equal(investment([-100,230,-132],10).irr,null);
assert.equal(investment([-100,0],10).payback,null);
assert.equal(investment([0,100],10).irr,null);
assert.equal(investment([-100,50,50],0).irr,0);
for(let rate=1;rate<=100;rate++){
 const exact=investment([-100,100+rate],rate);
 assert.equal(exact.npv,0);
 assert.equal(exact.discountedPayback,1);
}
for(const amount of [999999999999.5,999999999999.99]){
 const short=investment([-1e12,amount],0);
 assert.equal(short.payback,null);
 assert.equal(short.discountedPayback,null);
 assert.ok(short.total<0);
}
const reversal=investment([-100,120,-180,200],0);
near(reversal.payback,100/120);
near(reversal.sustainedPayback,2.8);
near(reversal.sustainedDiscountedPayback,2.8);
assert.equal(reversal.peakCashDeficit,160);
assert.equal(reversal.peakCashDeficitPeriod,2);
assert.equal(investment([0,10],0).peakCashDeficitPeriod,null);
assert.equal(investment([-100,110,-1],10).sustainedDiscountedPayback,null);
assert.equal(investment([-0.3,0.1,0.2],0).total,0);
assert.equal(investment([-0.3,0.1,0.2],0).irr,0);
assert.equal(investment([-100,1e-60],0).irr,null);
near(investment([-1e-60,1e12],0).irr/1e74,1);
assert.equal(investment([-1,...Array(119).fill(0),1],-99).npv,1e240);
assert.match(investmentCsv([investment([-1.005,1.005],0)]),/;-1,01;-1,01;-1,01;-1,01/);
assert.throws(()=>compare([-100,120],[-100,50,70],10));
assert.throws(()=>investment([-100,150],-100));
assert.throws(()=>parseFlows("100\n1.000,00"));
assert.throws(()=>parseFlows("100\n\n200"));
assert.deepEqual(Array.from(parseFlows("-1000\n550,25\n605.10")),[-1000,550.25,605.1]);
assert.throws(()=>parseFlows("-1000000000000\n999999999999.99999"),/Linha 2.*precisão/);
assert.throws(()=>parseFlows("0\n0."+"0".repeat(330)+"1"),/precisão/);
assert.throws(()=>parseFlows("-1\n"+"0".repeat(50000)),/longo/);
assert.deepEqual(Array.from(parseFlows("-000.10\n+,10\n0.00000001")),[-0.1,0.1,1e-8]);
const sac=financing(12000,1,12,"SAC"),price=financing(12000,1,12,"PRICE");
near(sac.interest,780);near(sac.rows[0].payment,1120);near(sac.rows.at(-1).payment,1010);
near(price.rows[0].payment,12000*.01/(1-1.01**-12));
near(price.rows[0].payment,price.rows.at(-1).payment);
assert.equal(price.rows.at(-1).closing,0);
near(financing(12000,0,12,"PRICE").total,12000);
assert.throws(()=>financing(1000,1,1.5,"SAC"));
assert.ok(!/<script[^>]+src=/i.test(html));
assert.ok(!/\b(?:fetch|XMLHttpRequest|localStorage)\s*\(/.test(script));
console.log("Investment browser demo: NPV, IRR restrictions, payback and SAC/PRICE reference checks passed.");

// Match the exact inline script to the CSP hash; disallow form submission and networking.
const cspHash = require("node:crypto").createHash("sha256").update(script,"utf8").digest("base64");
assert.ok(html.includes("script-src 'sha256-"+cspHash+"'"));
assert.ok(html.includes("connect-src 'none'"));
assert.ok(html.includes("form-action 'none'"));
assert.ok(html.includes("base-uri 'none'"));
assert.ok(!/script-src[^;]*unsafe-inline/.test(html));
assert.ok(html.includes('name="referrer" content="no-referrer"'));

assert.match(investmentCsv([x,x]),/Projeto A;0;-1000;-1000;-1000;-1000/);
assert.match(investmentCsv([x,x]),/Projeto B;2;605;500/);
assert.match(financingCsv([sac,price]),/SAC;1;12000;1000;120;1120;11000/);
assert.ok(financingCsv([sac,price]).includes("PRICE;12;"));

const {seasonalCredit,seasonalCsv}=context.module.exports;
const seasonal=seasonalCredit(120000,10,12,12,3),monthly=seasonalCredit(120000,10,12,12,3,"monthly");
near(seasonal.total_paid,144000);
assert.deepEqual(Array.from(seasonal.payments,x=>x.month),[12,24,36]);
for(const [j,p] of [52000,48000,44000].entries())near(seasonal.payments[j].payment,p);
assert.equal(monthly.payments.length,14);assert.ok(monthly.total_interest<seasonal.total_interest);
assert.equal(seasonalCredit(1000,0,6,6,3).total_paid,1000);
assert.throws(()=>seasonalCredit(100,10,1,2,1));
assert.throws(()=>seasonalCredit(100,10,1,12,120));
assert.match(seasonalCsv(seasonal),/12;12;120000;/);
console.log("Seasonal credit reference:",JSON.stringify({seasonal,monthly}));

const cash=context.module.exports.creditCash(seasonal,1,"include");
assert.equal(cash.rows[0].funding,12000000n);
assert.equal(cash.rows[11].debt,5200000n);
assert.equal(cash.count,2);assert.equal(cash.later,9200000n);
assert.equal(context.module.exports.creditCash(seasonal,1,"exclude").rows[0].funding,0n);
assert.throws(()=>context.module.exports.creditCash(seasonal,1,""));

const dated=context.module.exports.datedSchedule(seasonal,"2026-01","include");
assert.match(dated,/2026-01,0\.00,120000\.00/);
assert.match(dated,/2026-12,52000\.00,0\.00/);
assert.match(dated,/2027-12,48000\.00,0\.00/);
assert.match(dated,/2028-12,44000\.00,0\.00/);
assert.equal(dated.trim().split("\n").length,37);

// Positive small rates must not disappear through cancellation.
for(const tiny of [1e-12,1e-30,1e-45]){
 const result=seasonalCredit(120000,tiny,12,12,1);
 const expected=120000*tiny/100;
 assert.ok(result.total_interest>0);
 assert.ok(Math.abs(result.total_interest/expected-1)<1e-12);
}

const {paymentCents,creditCash,datedSchedule}=context.module.exports;
for(const [v,c] of [[1.005,101n],[1.015,102n],[2.675,268n],[0.0049,0n],[0.005,1n],[1e-8,0n],[1e12,100000000000000n]]){
 assert.equal(paymentCents(v),c);
 const mock={principal:v,payments:[{month:1,payment:v}]};
 assert.equal(creditCash(mock,1,"include").rows[0].debt,c);
 assert.equal(creditCash(mock,1,"include").rows[0].funding,c);
 const repr=(c/100n)+"."+(c%100n).toString().padStart(2,"0");
 assert.ok(datedSchedule(mock,"2026-01","include").includes("2026-01,"+repr+","+repr+"\n"));
}
for(const v of [-1,Infinity,NaN,1e13])assert.throws(()=>paymentCents(v));
console.log("Core investment reference:", JSON.stringify({inv: x, sac, price}));

const {financingDatedSchedule}=context.module.exports;
const fixedSac=financingDatedSchedule(financing(24000,1,24,"SAC"),"2026-07","include");
const fixedPrice=financingDatedSchedule(financing(12000,1,12,"PRICE"),"2026-12","exclude");
assert.match(fixedSac,/2026-07,1240\.00,24000\.00/);
assert.match(fixedSac,/2028-06,1010\.00,0\.00/);
assert.equal(fixedSac.trim().split("\n").length,25);
assert.match(fixedPrice,/2027-11,[0-9]+\.[0-9]{2},0\.00/);
assert.ok(fixedPrice.trim().split("\n").slice(1).every(x=>x.endsWith(",0.00")));
assert.throws(()=>financingDatedSchedule(sac,"2199-12","include"));
assert.throws(()=>financingDatedSchedule(sac,"2026-01",""));
assert.throws(()=>financingDatedSchedule({...sac,rows:[]},"2026-01","include"));
assert.throws(()=>financingDatedSchedule(financing(1e12,100,1,"SAC"),"2026-01","include"));
console.log("Dated fixed financing reference:",JSON.stringify({sac:fixedSac,price:fixedPrice}));

const tie=financing(102.60,2.5,1,"PRICE");
assert.equal(tie.rows[0].cashPayment,105.17);
for(const method of ["SAC","PRICE"]){
 const single=financing(102.60,2.5,1,method);
 assert.equal(single.total,105.165);
 assert.equal(single.rows[0].payment,single.total);
 assert.equal(single.interest,2.565);
}
assert.match(financingCsv([tie]),/;105,17;0/);
assert.match(financingDatedSchedule(tie,"2026-12","include"),/105\.17,102\.60/);
const thirds=financing(100,0,3,"SAC");
const after=financedInvestment([-120,0,50,60,70],0,0,thirds,"2026-12");
assert.equal(after.paid,99.99);
assert.equal(after.equity.total,60.01);
assert.equal(after.equity.peakCashDeficit,53.33);
assert.match(financedCsv(after),/SAC;4;2027-03;70;0;0;70;60,01/);
assert.throws(()=>financedInvestment([-120,0,50],1,1,thirds,"2026-12"),/todas as parcelas/);
assert.throws(()=>financedInvestment([-99,50,50,50],0,0,thirds,"2026-12"),/principal/);
assert.throws(()=>financedInvestment([-120,1.005,0,0],0,0,thirds,"2026-12"),/duas casas/);
assert.throws(()=>financedInvestment([-120,1,0,0,4],0,0,thirds,"2199-10"),/2199/);
assert.throws(()=>financedInvestment([-120,1,0,0],0,0,thirds,""),/liberação/);
assert.throws(()=>financedInvestment([-120,1,0,0],0,0,financing(.01,0,3,"PRICE"),"2026-01"),/meio centavo/);

const seasonalTie=seasonalCredit(100.04,10,12,12,12);
assert.equal(seasonalTie.payments[7].cashPayment,12.51);
assert.match(seasonalCsv(seasonalTie),/96;12;[^\r\n]*;12,51;/);
assert.match(datedSchedule(seasonalTie,"2026-07","include"),/2034-06,12\.51,0\.00/);
assert.equal(creditCash(seasonalCredit(100.05,10,12,12,1),1,"include").rows[11].debt,11006n);
const cropFlows=[-30000,-3000,-2000,0,0,0,10000,0,0,0,0,0,30000];
const graceLoan=seasonalCredit(24000,10.25,6,6,2);
const cropResult=financedInvestment(cropFlows,1,2,graceLoan,"2026-07");
assert.equal(cropResult.additional,8200);
assert.equal(cropResult.firstGap,"2026-07");
assert.equal(cropResult.peakMonth,"2026-12");
assert.equal(cropResult.rows[5].debt,0);
assert.equal(cropResult.rows[6].debt,13200);
assert.equal(cropResult.equity.total,3200);
assert.equal(cropResult.rows.at(-1).afterInitial,9200);
assert.throws(()=>financedInvestment(cropFlows.slice(0,-1),1,2,graceLoan,"2026-07"),/todas as parcelas/);
const freeGrace=seasonalCredit(24000,0,6,6,2,"monthly");
assert.equal(financedInvestment(cropFlows,1,2,freeGrace,"2026-07").payments,2);
assert.throws(()=>financedInvestment([-1,...Array(100).fill(1e12),.01],0,0,
 financing(1,0,1,"SAC"),"2026-07"),/preservar centavos/);
