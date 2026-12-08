// Keep the embedded, self-contained study models identical to existing pages.
// Run with --write only after reviewing model changes; default verifies drift.
const fs=require("node:fs"),path=require("node:path"),crypto=require("node:crypto");
const root=path.resolve(__dirname,"../docs"),target=path.join(root,"comparar.html");
function core(name){const source=fs.readFileSync(path.join(root,name),"utf8").match(/<script>([\s\S]*?)<\/script>/)[1];const i=source.indexOf('if(typeof document!=="undefined")');if(i<0)throw new Error("Missing model boundary");return source.slice(0,i);}
const old=fs.readFileSync(target,"utf8");
let next=old.replace(/(\/\/ BEGIN CASH MODEL\nconst cashModel=\(\(\)=>\{\n)[\s\S]*?(\nreturn \{analyze,formatMicro,cents,validStart,validCode\};\n\}\)\(\);\n\/\/ END CASH MODEL)/,(_,a,b)=>a+core("projeto.html")+b).replace(/(\/\/ BEGIN MODULE MODEL\nconst moduleModel=\(\(\)=>\{\n)[\s\S]*?(\nreturn \{portfolio,succession\};\n\}\)\(\);\n\/\/ END MODULE MODEL)/,(_,a,b)=>a+core("continuidade.html")+b);
const script=next.match(/<script>([\s\S]*?)<\/script>/)[1],hash=crypto.createHash("sha256").update(script,"utf8").digest("base64");
next=next.replace(/script-src 'sha256-[^']+'/, "script-src 'sha256-"+hash+"'");
if(process.argv.includes("--write"))fs.writeFileSync(target,next,"utf8");
else if(old!==next)throw new Error("Study browser models or CSP out of sync. Run sync_study_browser.cjs --write.");
console.log("Study browser models and CSP synchronized.");
