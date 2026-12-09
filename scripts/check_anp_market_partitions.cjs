// Independent cross-file inventory and browser model validation. Local only.
const assert=require("node:assert/strict"),fs=require("node:fs"),path=require("node:path"),vm=require("node:vm"),crypto=require("node:crypto");
const directory=process.argv[2];
if(!directory)throw new Error("Provide a local ANP partition directory.");
const read=file=>{
 const p=path.join(directory,file),st=fs.lstatSync(p);
 assert.ok(st.isFile()&&!st.isSymbolicLink()&&st.size<=2*1024*1024,"Invalid local partition");
 return fs.readFileSync(p);
};
const manifest=JSON.parse(read("source-audit.json").toString("utf8"));
assert.equal(manifest.source,"ANP");
assert.match(manifest.as_of,/^\d{4}-\d{2}-\d{2}$/);
assert.equal(manifest.origins.length,12,"Incomplete aggregate source inventory");
assert.equal(new Set(manifest.origins.map(o=>o.url)).size,12);
for(const o of manifest.origins){
 assert.match(o.sha256,/^[a-f0-9]{64}$/);
 assert.ok(o.url.startsWith("https://www.gov.br/anp/"));
 assert.equal(o.counts.diesel_rows,o.counts.retained+(o.counts.missing_or_zero||0));
}
const actualFiles=fs.readdirSync(directory).sort();
assert.ok(Array.isArray(manifest.partitions));
assert.deepEqual(actualFiles,["source-audit.json",...manifest.partitions.map(p=>p.filename)].sort());
const html=fs.readFileSync(path.join(__dirname,"../docs/mercado.html"),"utf8");
const script=html.match(/<script>([\s\S]*?)<\/script>/)[1],ctx={module:{exports:{}},TextEncoder};
vm.runInNewContext(script,ctx);
const {parse}=ctx.module.exports;
let observations=0,series=0;
const identities=new Set(),places=new Set();
for(const p of manifest.partitions){
 assert.match(p.filename,/^anp-diesel-[a-z0-9-]+-(weekly|monthly)\.json$/);
 const bytes=read(p.filename);
 assert.equal(crypto.createHash("sha256").update(bytes).digest("hex"),p.sha256);
 const raw=JSON.parse(bytes.toString("utf8")),parsed=parse(bytes.toString("utf8"),manifest.as_of);
 assert.equal(parsed.length,p.series);
 assert.equal(raw[1].length,p.series);
 let count=0;
 for(const row of raw[1]){
  const [product,market,unit,kind,freq,source,points]=row;
  assert.deepEqual([product,unit,kind,source],["diesel","BRL/L","retail","anp"]);
  assert.ok(["weekly","monthly"].includes(freq));
  assert.ok(p.filename.endsWith("-"+freq+".json"));
  const [place,grade]=market.split(" / ");
  assert.ok(["oleo diesel (ANP)","diesel S10 (ANP)"].includes(grade));
  places.add(place);
  const id=JSON.stringify(row.slice(0,6));
  assert.ok(!identities.has(id),"Series spread across or duplicated in partitions");identities.add(id);
  const matching=parsed.find(s=>[s.product,s.market,s.unit,s.kind,s.frequency,s.source].every((v,i)=>v===row[i]));
  assert.ok(matching,"Browser identity differs");
  assert.equal(matching.observations,points.length);
  const days=new Set();
  for(let i=0;i<points.length;i++){
   const [day,price]=points[i];
   assert.ok(!days.has(day));days.add(day);
   if(i)assert.ok(day>points[i-1][0],"Nonascending original dates");
   if(freq==="monthly")assert.ok(day.endsWith("-01"));
   assert.equal(matching.points[i].date,day);
   assert.equal(matching.points[i].value,Number(price));
  }
  count+=points.length;
 }
 assert.equal(count,p.observations);
 observations+=count;series+=parsed.length;
}
assert.equal(series,manifest.series);
assert.equal(observations,manifest.observations);
assert.equal(observations,manifest.origins.reduce((a,o)=>a+o.counts.retained,0));
assert.equal(places.size,33,"Expected Brasil, five regions and 27 states");
console.log("ANP_PARTITION_BROWSER_VALIDATION",JSON.stringify({partitions:manifest.partitions.length,series,observations,geographies:places.size}));
