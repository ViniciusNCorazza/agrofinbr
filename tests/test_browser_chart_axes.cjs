// Shared tick algorithm must stay identical in self-contained offline pages.
const assert=require("node:assert/strict"),fs=require("node:fs"),path=require("node:path"),vm=require("node:vm");
const pages=["mercado","hedge","custos"].map(n=>fs.readFileSync(path.join(__dirname,"../docs/"+n+".html"),"utf8"));
const blocks=pages.map(s=>s.match(/\/\/ BEGIN CHART AXES v1\n([\s\S]*?)\/\/ END CHART AXES v1/)[1]);
for(const b of blocks)assert.equal(b,blocks[0],"chart helpers must match");
const {niceAxis,formatAxisTick}=vm.runInNewContext(blocks[0]+"\n({niceAxis,formatAxisTick})");
const cases=[[0,435.449],[94.288128,109.36415],[-155,45],[0,0],[3.456,3.456],[0.000001,0.000003],[0.01,0.11],[-0.001,-0.0001],[0,1e12],[-1e15,1e15],[100,100.000001]];
for(let i=0;i<10000;i++){const m=10**((i%18)-6),lo=Math.sin(i)*m*200;cases.push([lo,lo+Math.abs(Math.cos(i))*m*100]);}
for(const [min,max] of cases){
 const a=niceAxis(min,max),labels=Array.from(a.ticks,formatAxisTick);
 assert.ok(a.min<=min&&a.max>=max&&a.min<a.max&&a.ticks.length>=2&&a.ticks.length<=8);
 assert.equal(new Set(labels).size,labels.length);
 assert.ok(labels.every(s=>/^-?\d{1,3}(?:\.\d{3})*(?:,\d{1,2})?$/.test(s)&&s!=="-0"));
 const values=labels.map(s=>Number(s.replace(/\./g,"").replace(",",".")));
 const step=values[1]-values[0];
 for(let i=1;i<values.length;i++){assert.ok(values[i]>values[i-1]);assert.ok(Math.abs(values[i]-values[i-1]-step)<=Math.max(1e-9,Math.abs(step)*1e-10));}
}
assert.deepEqual(Array.from(niceAxis(0,435.449).ticks),[0,100,200,300,400,500]);
assert.deepEqual(Array.from(niceAxis(94.288128,109.36415).ticks),[90,95,100,105,110]);
console.log("Chart axes: "+cases.length+" adaptive ranges, unique labels, even intervals, coverage, pt-BR formatting.");
const dashboard=fs.readFileSync(path.join(__dirname,"../docs/painel.html"),"utf8");
assert.equal(dashboard.match(/\/\/ BEGIN CHART AXES v1\n([\s\S]*?)\/\/ END CHART AXES v1/)[1],blocks[0]);
