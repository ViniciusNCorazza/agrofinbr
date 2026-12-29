const assert=require("node:assert/strict"),fs=require("node:fs"),path=require("node:path"),vm=require("node:vm"),crypto=require("node:crypto");
const html=fs.readFileSync(path.join(__dirname,"../docs/mercado.html"),"utf8"),script=html.match(/<script>([\s\S]*?)<\/script>/)[1],ctx={module:{exports:{}},TextEncoder};vm.runInNewContext(script,ctx);
const {summarize,parse,freshness,windowed,SNAPSHOT,REPORTS,SUPPLEMENTAL,SUPPLEMENTAL_META,SLAUGHTER,cattleIndicators,ratioPoints,CATALOG}=ctx.module.exports;
// Fictitious quotations, never shipped as a trusted Prohort edition.
{
 const header="municipio_ceasa;cod_ibge_municipio;uf_ceasa;dsc_ceasa;dsc_produto;sig_unidade_medida;data_preco;preco_diario";
 const row="EXEMPLO-PR;9999999;PR;CENTRAL TESTE;CHUCHU;KG;2026/10/20 00:00:00.000;1,50";
 const load=(...rows)=>ctx.module.exports.parseProhort("\uFEFF"+[header,...rows,""].join("\r\n"),"2026-12-14");
 const groups=load(row,row.replace("/20 ","/19 ").replace("1,50","1"),row.replace("TESTE","SUL"),
  row.replace("CHUCHU;KG","COUVE-FLOR;UND"),row.replace("CHUCHU;KG","OVO;DZ"),
  ...["BATATA","MILHO VERDE","LARANJA PERA","MANDIOCA / AIPIM"].map(p=>row.replace("CHUCHU",p)));
 const [s,single]=groups.get("chuchu");
 assert.equal(s.observations,2);assert.equal(s.latest,1.5);assert.equal(single.change_pct,null);
 assert.equal(s.prohort.ibge,"9999999");assert.equal(s.prohort.city,"EXEMPLO-PR");
 assert.equal(s.kind,"wholesale");assert.equal(s.frequency,"daily");assert.equal(s.unit,"BRL/kg");
 assert.equal(groups.get("ceasa:OVO")[0].unit,"BRL/dz");
 assert.equal(groups.get("couve_flor")[0].unit,"BRL/un");
 for(const p of ["BATATA","OVO","MILHO VERDE"])assert.equal(groups.get("ceasa:"+p)[0].product,"outro");
 assert.ok(groups.has("laranja_generica")&&groups.has("mandioca")&&!groups.has("laranja_in_natura"));
 const [again]=ctx.module.exports.parseCSV(ctx.module.exports.nominalSeriesCSV(s),"2026-12-14");
 assert.equal(again.market,s.market);assert.equal(again.latest,s.latest);
 assert.equal(again.prohort,undefined);assert.notEqual(again.key,s.key);
 for(const bad of [row,row.replace("9999999","9999998"),row.replace("KG","DZ").replace("/20 ","/19 "),"invalid"])
  assert.throws(()=>load(row,bad));
 for(const [from,to] of [["KG","CX"],["-PR","-SC"],["1,50","0"],["1,50","1,504"],["10/20","02/30"],["10/20","12/15"]])
  assert.throws(()=>load(row.replace(from,to)));
 assert.ok(html.includes("309.733 observações em 417 séries"));
}
const data=summarize(SNAPSHOT,"2026-12-29"),boi=data.find(x=>x.product==="boi");
assert.equal(boi.latest,329.33);assert.equal(boi.age_days,88);assert.equal(boi.observations,30);assert.equal(freshness(boi),"Histórico desatualizado");assert.equal(windowed(boi,30).observations,5);assert.equal(data.length,19);
assert.equal(data.reduce((sum,s)=>sum+s.observations,0),550);
assert.equal(REPORTS.length,30);assert.equal(REPORTS.reduce((sum,r)=>sum+r[3],0),550);
assert.equal(new Set(REPORTS.map(r=>r[0])).size,30);
for(const s of data)for(const point of s.points)assert.ok(REPORTS.some(r=>r[0]===point.date));
assert.equal(boi.first_date,"2026-02-06");assert.equal(boi.points[0].value,294.81);
assert.equal(data.find(x=>x.product==="trigo"&&x.market==="PR").observations,30);
assert.equal(data.find(x=>x.product==="leite").observations,27);
assert.ok(Object.keys(CATALOG).length>=25);
assert.throws(()=>parse('{"foo":1}',"2026-12-08"));
const invalid=JSON.parse(JSON.stringify(SNAPSHOT));invalid[1][0][6].push(["2026-12-09","1"]);assert.throws(()=>summarize(invalid,"2026-12-08"));
assert.ok(html.includes("script-src 'sha256-"+crypto.createHash("sha256").update(script,"utf8").digest("base64")+"'"));
assert.ok(!/\b(?:innerHTML|outerHTML|insertAdjacentHTML|eval|XMLHttpRequest|localStorage|sessionStorage|sendBeacon)\b/.test(script));
const keys=["product","market","unit","kind","frequency","source","observations","first_date","latest_date","latest","previous","change_pct","minimum","maximum","mean","age_days"];
console.log("Market parity: "+JSON.stringify([SNAPSHOT,data.map(s=>Object.fromEntries(keys.map(k=>[k,s[k]])))]));

const {parseCSV,mergeSeries,seasonality,parseIPCA,futuresCurve}=ctx.module.exports;
const header="product;market;unit;kind;frequency;source;date;price\n",row="boi;BGIF27;BRL/@;future_settlement;daily;b3;2026-12-04;320,25\n";
const f1=parseCSV(header+row,"2026-12-08");
const f2=parseCSV(header+row.replace("BGIF27","BGIG27").replace("320,25","325"),"2026-12-08");
const merged=mergeSeries(f1,f2,"2026-12-08");
assert.equal(futuresCurve(merged,"boi","2026-12-04").length,2);
assert.equal(futuresCurve(merged,"boi","2026-12-04")[0].expiry,"2027-01");
assert.equal(futuresCurve(merged,"boi","2026-12-03").length,0);
assert.throws(()=>parseCSV(header+row.replace("BRL/@","USD/t"),"2026-12-08"));
for(const [from,to] of [["future_settlement","producer"],[";b3;",";local;"],[";b3;",";cepea;"],[";daily;",";weekly;"],["BGIF27","BGI"]]){
 const bad=row.replace(from,to),fields=bad.trim().split(";"),bundle=["agrofinbr-market-v1",[[...fields.slice(0,6),[[fields[6],fields[7].replace(",",".")]]]]];
 assert.throws(()=>parseCSV(header+bad,"2026-12-08"));
 assert.throws(()=>parse(JSON.stringify(bundle),"2026-12-08"));
}
assert.equal(parseCSV(header+"boi;MT;BRL/@;producer;daily;local;2026-12-04;320.25\n","2026-12-08")[0].kind,"producer");
assert.throws(()=>mergeSeries(f1,parseCSV(header+row.replace("320,25","321"),"2026-12-08"),"2026-12-08"));
const pts=[2020,2021].flatMap(y=>Array.from({length:12},(_,i)=>({date:y+"-"+String(i+1).padStart(2,"0")+"-01",value:(i+1)*(y===2020?1:3)})));
assert.equal(seasonality(pts)[0].years,2);
assert.ok(Math.abs(seasonality(pts)[0].index-100/6.5)<1e-10);
assert.equal(parseIPCA('["agrofinbr-ipca-v1",[["2026-10","7000"]]]',"2026-12-08").size,1);
assert.throws(()=>parseIPCA('["agrofinbr-ipca-v1",[["2026-12","7000"]]]',"2026-12-08"));
console.log("History: B3 maturity separation, CSV import, merge conflicts, seasonal index and IPCA validation passed.");

const extra=summarize(SUPPLEMENTAL,"2026-12-29");
assert.equal(extra.length,203);assert.equal(extra.reduce((n,s)=>n+s.observations,0),10223);
// A correction of the same week must not create a second observation.
{
 const mg=extra.find(s=>s.product==="milho"&&s.market==="MG");
 assert.equal(mg.unit,"BRL/sc60kg");
 assert.equal(mg.observations,56);
 const quote=s=>Array.from(s.points.filter(p=>p.date==="2026-12-07"),p=>p.value);
 assert.deepEqual(quote(mg),[58.8]);
 assert.deepEqual(quote(parseCSV(ctx.module.exports.nominalSeriesCSV(mg),"2026-12-29")[0]),[58.8]);
 assert.equal(SUPPLEMENTAL_META.find(r=>r[0]==="milho")[2],"d9374a88cdb44bca73f9c66c8c7c94b1761ffab7a30c2e23aa8d9632dbba8157");
}
assert.equal(SUPPLEMENTAL_META.reduce((n,r)=>n+r[3],0),10335);
assert.deepEqual(Array.from(SUPPLEMENTAL_META.filter(r=>r[5].length),r=>[r[0],...r[5][0]]),[["arroz","RS",56],["milho","MT",56]]);
const lastWeeks=["2026-12-07","2026-12-14","2026-12-21"];
assert.deepEqual(lastWeeks.map(day=>extra.filter(s=>s.points.some(p=>p.date===day)).length),[170,171,160]);
const rootRJ=extra.find(s=>s.product==="mandioca"&&s.market==="RJ");
assert.equal(rootRJ.unit,"BRL/kg");
assert.equal(rootRJ.points.find(p=>p.date==="2026-11-30").value,1.365);
assert.equal(SUPPLEMENTAL_META.length,15);assert.ok(!extra.some(s=>s.product==="milho"&&s.market==="MT"));assert.ok(!extra.some(s=>s.product==="arroz"&&s.market==="RS"));
assert.ok(extra.every(s=>s.source==="conab_painel"&&s.points.every(p=>new Date(p.time).getUTCDay()===1)));
for(const [product,url,hash,raw,accepted,held] of SUPPLEMENTAL_META){
 const rows=SUPPLEMENTAL[1].filter(x=>x[0]===product);
 assert.equal(accepted,rows.reduce((n,x)=>n+x[6].length,0));
 assert.equal(raw,accepted+held.reduce((n,x)=>n+x[1],0));
 for(const [state] of held)assert.ok(!rows.some(x=>x[1]===state));
 assert.match(hash,/^[0-9a-f]{64}$/);
 assert.ok(markupForSource(url,hash));
}
function markupForSource(url,hash){
 const piece=html.split('href="'+url+'"')[1];
 return piece?.split("</li>")[0].includes(hash);
}
const corn=data.find(s=>s.product==="milho"&&s.market==="MT");
const ratio=ratioPoints(boi,corn);assert.equal(ratio.length,30);assert.ok(Math.abs(ratio.at(-1).value-329.33/49.87)<1e-12);
assert.throws(()=>ratioPoints(boi,extra.find(s=>s.product==="milho"&&s.market==="PR")));
const cattle=cattleIndicators(SLAUGHTER,"2026-12-08");assert.equal(cattle.length,118);assert.equal(cattle.at(-1).quarter,"2026-Q2");assert.equal(cattle.at(-1).total,10721343);assert.ok(Math.abs(cattle.at(-1).share_pct-49.044583313862825)<1e-10);assert.ok(Math.abs(cattle.at(-1).rolling_yoy_share_pp-1.463647441540409)<1e-10);
const badCattle=JSON.parse(JSON.stringify(SLAUGHTER));badCattle[1].push(badCattle[1][0]);assert.throws(()=>cattleIndicators(badCattle,"2026-12-08"));
console.log("Expanded source data, exact-date ratio and IBGE historical indicators passed.");
console.log("Supplemental parity: "+JSON.stringify([SUPPLEMENTAL,extra.map(s=>Object.fromEntries(keys.map(k=>[k,s[k]])))]));

const {cropProgress}=ctx.module.exports;
assert.equal(cropProgress("soja")[2],92);assert.equal(cropProgress("milho")[2],72.8);assert.equal(cropProgress("arroz")[2],84.1);assert.equal(cropProgress("trigo")[2],98.4);assert.equal(cropProgress("feijao_preto")[2],63.4);assert.equal(cropProgress("feijao_cores")[0],"Feijão 1ª safra");assert.equal(cropProgress("cafe"),null);
assert.equal(parseCSV(header+"batata_lisa;PR;BRL/25kg;producer;monthly;deral;2023-07-31;45\n","2026-12-08")[0].unit,"BRL/25kg");
{
 // Synthetic BIFF records. Production can reach the decoder only after
 // the entire file has matched a reviewed SHA-256.
 const {deralCells,combineDeral}=ctx.module.exports;
 const record=(type,bytes)=>{
  const out=Buffer.alloc(bytes+4);out.writeUInt16LE(type);out.writeUInt16LE(bytes,2);return out;
 };
 const bof=record(0x809,16),eof=record(10,0);
 const num=record(0x203,14);num.writeDoubleLE(12.3456,10);
 const single=record(0x27e,10);single.writeUInt16LE(1,6);single.writeUInt32LE(1234*4+3,10);
 const multi=record(0xbd,18);multi.writeUInt16LE(2,6);multi.writeUInt16LE(3,20);
 const dbl=Buffer.alloc(8);dbl.writeDoubleLE(625);
 multi.writeUInt32LE(dbl.readUInt32LE(4),10);
 multi.writeUInt32LE(dbl.readUInt32LE(4)+1,16);
 const dash=record(0xfd,10);dash.writeUInt16LE(4,6);dash.writeUInt32LE(10,10);
 const data=Uint8Array.from(Buffer.concat([bof,num,single,multi,dash,eof]));
 const cells=deralCells(data.buffer,[[0,data.length]]);
 assert.deepEqual([...cells.values()],[12.3456,12.34,625,6.25,null]);
 const split=Uint8Array.from([...data.slice(0,32),0,0,...data.slice(32)]);
 assert.deepEqual([...deralCells(split.buffer,[[0,32],[34,split.length]])],[...cells]);
 assert.throws(()=>deralCells(data.buffer,[[0,data.length-1]]));
 assert.throws(()=>deralCells(data.buffer,[[0,38],[20,data.length]]));
 const sample=(price,file)=>{
  const [s]=parseCSV(header+"laranja_industria;PR;BRL/40.8kg;producer;monthly;deral;2026-11-30;"+price+"\n","2026-12-15");
  return {...s,deralFiles:[file]};
 };
 const original=[sample("100.1234","first")];
 const [joined]=combineDeral(original,[sample("100,1234","second")],"2026-12-15");
 assert.equal(joined.observations,1);assert.equal(joined.latest,100.1234);
 assert.deepEqual([...joined.deralFiles],["first","second"]);
 assert.throws(()=>combineDeral(original,[sample("100.1235","second")],"2026-12-15"));
}

const {PUBLIC_IPCA,realWindow}=ctx.module.exports;
const officialIndex=parseIPCA(JSON.stringify(PUBLIC_IPCA),"2026-12-08");assert.equal(officialIndex.size,389);assert.equal([...officialIndex.keys()][0],"1994-07");assert.equal([...officialIndex.keys()].at(-1),"2026-11");
const deflated=realWindow(boi,officialIndex);assert.equal(deflated.missing,0);assert.equal(deflated.reference,"2026-11");assert.ok(Math.abs(deflated.series.latest-329.33*773433/770659)<1e-9);assert.equal(deflated.series.age_days,boi.age_days);

const {CEPEA_HISTORY,CEPEA_HISTORY_META}=ctx.module.exports;
const coffee=summarize(CEPEA_HISTORY,"2026-12-29");
assert.equal(coffee.length,4);
assert.deepEqual(Array.from(coffee,x=>x.observations),[7537,7537,6203,6203]);
assert.deepEqual(Array.from(coffee,x=>x.latest),[1641.64,286.98,846.21,147.93]);
assert.equal(coffee[0].first_date,"1996-09-02");
assert.ok(coffee.every(s=>s.latest_date==="2026-12-08"&&s.points.every(p=>p.value>0)));
assert.ok(coffee.every(s=>seasonality(s.points).every(m=>m.years>=20&&m.index!==null)));
assert.equal(CEPEA_HISTORY_META[1][4],106);
assert.equal(mergeSeries([...data,...extra],coffee,"2026-12-29").reduce((n,s)=>n+s.observations,0),38253);
assert.equal(coffee[0].points.find(p=>p.date==="2026-09-04").value,1659.93);
assert.equal(coffee[2].points.find(p=>p.date==="2026-09-04").value,976.71);
console.log("CEPEA historical source: 4 series, 27480 original positive prices, seasonal coverage and aggregate validation passed.");
console.log("CEPEA parity: "+JSON.stringify([CEPEA_HISTORY,coffee.map(s=>Object.fromEntries(keys.map(k=>[k,s[k]])))]));

const {ARCHIVE_FILES,validateArchive}=ctx.module.exports;
const index=JSON.parse(fs.readFileSync(path.join(__dirname,"../docs/market-data/index.json"),"utf8"));
assert.deepEqual(JSON.parse(JSON.stringify(ARCHIVE_FILES)),index.files);
assert.equal((script.match(/\bfetch\(/g)||[]).length,1);
assert.ok(script.includes('credentials:"omit",redirect:"error",referrerPolicy:"no-referrer"'));
assert.ok(html.includes("connect-src 'self'"));
const archiveKeys=new Set(),archiveSummaries=[];
let archiveCount=0;
for(const entry of ARCHIVE_FILES){
 const raw=fs.readFileSync(path.join(__dirname,"../docs",entry.file));
 assert.match(entry.data_sha256,/^[a-f0-9]{64}$/);
 assert.equal(crypto.createHash("sha256").update(raw).digest("hex"),entry.data_sha256,entry.file+" normalized content integrity");
 const parsed=validateArchive(raw.toString("utf8"),entry,"2026-12-29");
 for(const s of parsed){assert.ok(!archiveKeys.has(s.key));archiveKeys.add(s.key);archiveCount+=s.observations;}
 archiveSummaries.push([entry.file,parsed.map(s=>Object.fromEntries(keys.map(k=>[k,s[k]])))]);
}
assert.equal(archiveCount,271480);assert.equal(archiveKeys.size,191);
assert.equal(archiveSummaries.length,31);
console.log("Archive validated: "+archiveCount+" prices in "+archiveKeys.size+" independent series.");
console.log("Archive parity: "+JSON.stringify(archiveSummaries));

// Public coverage includes every catalog entry, without inventing prices.
const completeCatalog=Object.keys(CATALOG),archiveProducts=new Set(ARCHIVE_FILES.map(x=>x.product));
const markup=html.slice(0,html.indexOf('<script>'));
for(const key of completeCatalog)assert.ok(markup.includes('id="'+key+'"'),key+' missing static navigation anchor');
const allPublic=[...data,...extra,...coffee,...ARCHIVE_FILES.flatMap(entry=>validateArchive(fs.readFileSync(path.join(__dirname,"../docs",entry.file),"utf8"),entry,"2026-12-29"))];
const totalPublic=mergeSeries([],allPublic,"2026-12-29",400000,600);
assert.equal(totalPublic.length,417);assert.equal(totalPublic.reduce((a,s)=>a+s.observations,0),309733);
for(const s of totalPublic){assert.ok(completeCatalog.includes(s.product));assert.ok(s.points.length>0);assert.ok(s.points.every(p=>p.value>0));}
const {matchesMarket,nominalSeriesCSV}=ctx.module.exports;
for(const series of totalPublic){
 const csv=nominalSeriesCSV(series);
 const lines=csv.split("\r\n");
 assert.equal(lines.shift(),"\uFEFF"+header.trimEnd());
 assert.equal(lines.pop(),"");
 assert.equal(lines.length,series.points.length);
 const metadata=JSON.parse(series.key).join(";")+";";
 series.points.forEach((point,i)=>assert.equal(lines[i],metadata+point.date+";"+point.value));
}
for(const kind of ["producer","physical_indicator","wholesale","retail","local","future_settlement"]){
 const source=kind==="future_settlement"?"b3":"local";
 for(const level of ["all","producer","physical_indicator","wholesale","retail","local","future_settlement"]){
  const expected=level==="all"||level===kind;
  assert.equal(matchesMarket(kind,source,"all",level),expected);
  assert.equal(matchesMarket(kind,source,"physical",level),expected&&source!=="b3");
  assert.equal(matchesMarket(kind,source,"future",level),expected&&source==="b3");
 }
}
const precisionRows=header+"milho;São Paulo;BRL/kg;producer;weekly;local;2026-01-02;0.000001\n"+
 "milho;São Paulo;BRL/kg;producer;weekly;local;2026-01-09;99999999.999999\n";
const precisionSeries=parseCSV(precisionRows,"2026-12-08")[0];
assert.deepEqual(parseCSV(nominalSeriesCSV(precisionSeries),"2026-12-08")[0],precisionSeries);
console.log("Nominal CSV verified for all 417 series, including all 309733 dates and prices. Commercial levels and precision passed.");
console.log("Catalog coverage: "+completeCatalog.length+" products; "+new Set(totalPublic.map(s=>s.product)).size+" with verified public prices. No synthetic observations.");

// Independent reference implementations for the optimized chart inputs.
// Compare all published series and five cutoffs, not only the defaults.
const {newestPage}=ctx.module.exports;
function referenceSeason(points){
 const years=new Map(),months=Array.from({length:12},()=>[]);
 for(const p of points){
  const y=p.date.slice(0,4),m=Number(p.date.slice(5,7))-1;
  if(!years.has(y))years.set(y,Array.from({length:12},()=>[]));
  years.get(y)[m].push(p.value);
 }
 const mean=a=>a.reduce((x,y)=>x+y,0)/a.length;
 for(const a of years.values()){
  if(a.some(x=>!x.length))continue;
  const v=a.map(mean),avg=mean(v);v.forEach((x,i)=>months[i].push(100*x/avg));
 }
 return months.map((a,i)=>({month:i+1,years:a.length,index:a.length?mean(a):null}));
}
let recuts=0;
for(const s of totalPublic){
 for(const days of [0,30,90,365,1825]){
  const actual=windowed(s,days);
  const points=days?s.points.filter(p=>p.time>=s.points.at(-1).time-days*86400000):s.points;
  const values=Array.from(points,p=>p.value);
  assert.equal(actual.observations,points.length,s.key);
  assert.equal(actual.minimum,Math.min(...values),s.key);
  assert.equal(actual.maximum,Math.max(...values),s.key);
  assert.equal(actual.mean,values.reduce((a,b)=>a+b,0)/values.length,s.key);
  assert.equal(JSON.stringify(seasonality(actual.points)),JSON.stringify(referenceSeason(points)),s.key);
  const lastPage=Math.floor((points.length-1)/100);
  for(const page of new Set([0,Math.floor(lastPage/2),lastPage,lastPage+1])){
   assert.equal(JSON.stringify(newestPage(points,page)),JSON.stringify(points.slice().reverse().slice(page*100,(page+1)*100)),s.key);
  }
  recuts++;
 }
}
console.log("Chart regression: "+recuts+" complete-series/cutoff combinations match the reference seasonality, pagination and statistics.");

const {priceProfile}=ctx.module.exports;
const profiles=[];
for(const s of totalPublic){
 for(const days of [0,30,90,365,1825]){
  const p=priceProfile(windowed(s,days));
  assert.ok(p.observations>0&&p.observations<=s.observations);
  assert.equal(p.latest_date,s.latest_date);
  if(p.observations===1){
   assert.equal(p.rank_pct,null);assert.equal(p.maximum_drawdown_pct,null);
   assert.equal(p.observed_return_sd_pct,null);
  }else{
   assert.ok(p.rank_pct>0&&p.rank_pct<100);
   assert.ok(p.p10<=p.median&&p.median<=p.p90);
   assert.ok(p.maximum_drawdown_pct>=p.current_drawdown_pct&&p.maximum_drawdown_pct<100);
  }
  assert.equal(p.mean_last_12===null,p.observations<12);
  assert.equal(p.observed_return_sd_pct===null,p.observed_return_count<2);
  profiles.push([days,p]);
 }
}
assert.equal(profiles.length,2085);
const flat=priceProfile(parseCSV(header+["2026-01-01","2026-01-02","2026-01-03"].map(d=>"milho;MG;BRL/sc60kg;producer;daily;local;"+d+";100").join("\n")+"\n","2026-12-08")[0]);
assert.equal(flat.rank_pct,50);assert.equal(flat.current_drawdown_pct,0);assert.equal(flat.maximum_drawdown_pct,0);assert.equal(flat.observed_return_sd_pct,0);
console.log("Historical price profiles: "+profiles.length+" series/window combinations validated, including constant and singleton series.");
if(process.env.AGROFINBR_PROFILE_PARITY==="1")console.log("Profile parity: "+JSON.stringify(profiles));

const {returnCorrelation,compatibleRatio}=ctx.module.exports;
const correlations=[];
for(let i=0;i<totalPublic.length;i++)for(let j=i+1;j<totalPublic.length;j++){
 const a=totalPublic[i],b=totalPublic[j];
 if(!compatibleRatio(a,b))continue;
 for(const days of [0,90,365]){
  const p=returnCorrelation(a,b,days);
  assert.ok(p.matched_returns<=Math.min(a.observations,b.observations)-1);
  assert.ok(p.coefficient===null||p.coefficient>=-1&&p.coefficient<=1);
  if(p.matched_returns<12)assert.equal(p.coefficient,null);
  const reverse=returnCorrelation(b,a,days);
  assert.equal(reverse.matched_returns,p.matched_returns);
  assert.equal(reverse.first_date,p.first_date);
  assert.equal(reverse.last_date,p.last_date);
  assert.equal(reverse.anchor_date,p.anchor_date);
  if(p.coefficient===null)assert.equal(reverse.coefficient,null);
  else assert.ok(Math.abs(reverse.coefficient-p.coefficient)<1e-12);
  correlations.push([days,a.key,b.key,p]);
 }
}
assert.ok(correlations.length>0);
const synthetic=(x,y,skip=[])=>summarize(["agrofinbr-market-v1",["milho","soja"].map((p,j)=>[p,"MG","BRL/sc60kg","producer","daily","local",(j?y:x).map((v,i)=>["2026-01-"+String(i+1).padStart(2,"0"),String(v)]).filter((_,i)=>!j||!skip.includes(i))])],"2026-12-08");
const xx=[100,200,400,200,100,200,400,200,100,200,400,200,100],yy=[100,200,100,200,100,200,100,200,100,200,100,200,100];
for(const [y,want] of [[xx.map(v=>2*v),1],[xx.map(v=>40000/v),-1],[yy,0]]){
 const result=returnCorrelation(...synthetic(xx,y));assert.equal(result.matched_returns,12);assert.ok(Math.abs(result.coefficient-want)<1e-12);
}
assert.equal(returnCorrelation(...synthetic(xx,yy,[5])).matched_returns,10);
assert.equal(returnCorrelation(...synthetic(xx,yy),11).coefficient,null);
assert.equal(returnCorrelation(...synthetic(xx,xx.map(()=>100))).coefficient,null);
console.log("Market return correlation: "+correlations.length+" comparable pair/window combinations and synthetic exact endpoint checks passed.");
if(process.env.AGROFINBR_PROFILE_PARITY==="1")console.log("Correlation parity: "+JSON.stringify(correlations));
