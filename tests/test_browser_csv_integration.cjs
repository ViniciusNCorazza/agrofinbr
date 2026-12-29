// Exercise real local file selection, import, validation and download in a
// separate headless Chromium profile with synthetic budgets only.
const assert = require("node:assert/strict");
const { spawn, spawnSync } = require("node:child_process");
const fs = require("node:fs/promises");
const os = require("node:os");
const path = require("node:path");
const { pathToFileURL } = require("node:url");

const pause = ms => new Promise(resolve => setTimeout(resolve, ms));

async function waitFor(test, label, timeout = 20000) {
  const until = Date.now() + timeout;
  while (Date.now() < until) {
    const result = await test();
    if (result) return result;
    await pause(100);
  }
  throw new Error("Timed out: " + label);
}

function findBrowser() {
  for (const name of ["google-chrome", "chromium", "chromium-browser"]) {
    const result = spawnSync(name, ["--version"], {stdio: "ignore", timeout: 5000});
    if (result.status === 0) return name;
  }
  throw new Error("Chromium unavailable.");
}

async function connect(url) {
  const socket = new WebSocket(url);
  await new Promise((resolve, reject) => {
    const timer = setTimeout(() => reject(new Error("Debugger connection timeout")), 5000);
    socket.addEventListener("open", () => {clearTimeout(timer); resolve();}, {once: true});
    socket.addEventListener("error", () => {clearTimeout(timer); reject(new Error("Debugger connection error"));}, {once: true});
  });
  let id = 0;
  const pending = new Map();
  socket.addEventListener("message", event => {
    const message = JSON.parse(event.data);
    const entry = pending.get(message.id);
    if (!entry) return;
    pending.delete(message.id);
    clearTimeout(entry.timer);
    if (message.error) entry.reject(new Error("Debugger command failed: " + entry.method + ": " + message.error.message));
    else entry.resolve(message.result);
  });
  return {
    close: () => socket.close(),
    send: (method, params = {}) => new Promise((resolve, reject) => {
      const request = ++id;
      const timer = setTimeout(() => {
        pending.delete(request);
        reject(new Error("Debugger command timeout: " + method));
      }, 10000);
      pending.set(request, {resolve, reject, timer, method});
      socket.send(JSON.stringify({id: request, method, params}));
    })
  };
}


// Check actual rendered axis labels, independently of the scale helper.
const visibleAxisLabels=()=>Array.from(document.querySelectorAll("svg")).filter(svg=>svg.getClientRects().length).flatMap(svg=>["x","y"].map(axis=>({chart:svg.id||svg.getAttribute("aria-label"),axis,labels:Array.from(svg.querySelectorAll('[data-axis-tick="'+axis+'"]'),n=>n.textContent)})).filter(a=>a.labels.length));
function assertAxisLabels(axes,context){
  assert.ok(axes.length,context+" missing axis labels");
  for(const {chart,axis,labels} of axes){
    const desc=context+" "+chart+" "+axis;
    assert.ok(labels.length>=2&&labels.length<=8,desc+" tick count");
    assert.equal(new Set(labels).size,labels.length,desc+" duplicated labels");
    assert.ok(labels.every(s=>/^-?\d{1,3}(?:\.\d{3})*(?:,\d{1,2})?$/.test(s)&&s!=="-0"),desc+" format");
    const nums=labels.map(s=>Number(s.replace(/\./g,"").replace(",","."))),step=nums[1]-nums[0];
    assert.ok(step>0,desc+" nonascending ticks");
    for(let i=2;i<nums.length;i++)assert.ok(Math.abs(nums[i]-nums[i-1]-step)<=Math.max(1e-9,Math.abs(step)*1e-10),desc+" unequal ticks");
  }
}

async function main() {
  const dir = await fs.mkdtemp(path.join(os.tmpdir(), "agrofinbr-csv-test-"));
  let browser, cdp;
  try {
    const profile = path.join(dir, "profile");
    const downloads = path.join(dir, "downloads");
    await fs.mkdir(downloads);
    const header = "mes;recebimentos;despesas_operacionais;impostos_retiradas;investimentos;servico_divida;financiamentos_aportes";
    const valid = "\uFEFF" + [header, ...Array.from({length: 12}, (_, i) =>
      [i + 1, i === 5 ? "30000,00" : "0,00", "1000,00", "0,00", "0,00", "500,00", "0,00"].join(";")
    )].join("\r\n") + "\r\n";
    const invalid = valid.replace("1;0,00;", "1;=1+1;");
    const validPath = path.join(dir, "synthetic-valid.csv");
    const invalidPath = path.join(dir, "synthetic-invalid.csv");
    await fs.writeFile(validPath, valid);
    await fs.writeFile(invalidPath, invalid);
    browser = spawn(findBrowser(), [
      "--headless=new", "--disable-gpu", "--disable-dev-shm-usage",
      "--disable-background-networking", "--disable-component-update",
      "--no-first-run", "--no-default-browser-check", "--disable-extensions",
      "--remote-debugging-address=127.0.0.1", "--remote-debugging-port=0",
      "--user-data-dir=" + profile, "about:blank"
    ], {stdio: "ignore"});
    browser.on("error", () => {});
    const port = await waitFor(async () => {
      if (browser.exitCode !== null) throw new Error("Chromium exited during startup.");
      try {
        const text = await fs.readFile(path.join(profile, "DevToolsActivePort"), "utf8");
        return Number(text.split("\n")[0]) || null;
      } catch (e) { return null; }
    }, "local debugger");
    const pages = await (await fetch("http://127.0.0.1:" + port + "/json/list",
      {signal: AbortSignal.timeout(5000)})).json();
    const page = pages.find(x => x.type === "page");
    assert.ok(page, "missing debugger page");
    cdp = await connect(page.webSocketDebuggerUrl);
    const evalJS = async expression => {
      const r = await cdp.send("Runtime.evaluate", {expression, returnByValue: true, awaitPromise: true});
      if (r.exceptionDetails) {
        const details = r.exceptionDetails.exception?.description || r.exceptionDetails.text;
        throw new Error("Page script evaluation failed: " + details + "\nExpression: " + expression.slice(0, 300));
      }
      return r.result.value;
    };
    const chooseTask = async label => {
      const active = await evalJS(`(()=>{
        const task=${JSON.stringify(label)};
        const more=document.getElementById('g-more');
        if(more?.getClientRects().length&&more.getAttribute('aria-expanded')==='false')more.click();
        const button=[...document.querySelectorAll('.task-choices button')].find(b=>b.value===task);
        if(!button?.getClientRects().length)return false;
        button.click();
        return button.getAttribute('aria-pressed')==='true'&&
          [...document.querySelectorAll('main > [data-task]')].some(p=>p.dataset.task===task&&p.getClientRects().length);
      })()`);
      assert.ok(active,"Task panel not visible: "+label);
    };
    // Page.navigate can resolve before the new document has been committed.
    // Check the loader (when changed) and URL/readiness before inspecting DOM.
    // Retry only transient execution-context loss during navigation, never
    // arbitrary JavaScript errors or failed application assertions.
    const navigate = async target => {
      const expected = new URL(target).href;
      const result = await cdp.send("Page.navigate", {url: expected});
      if (result.errorText || result.isDownload)
        throw new Error("Navigation failed: " + expected + " " + (result.errorText || "download"));
      await waitFor(async () => {
        const {frameTree} = await cdp.send("Page.getFrameTree");
        if (result.loaderId && frameTree.frame.loaderId !== result.loaderId) return false;
        try {
          return await evalJS("location.href===" + JSON.stringify(expected) + " && document.readyState==='complete'");
        } catch (error) {
          if (/context was destroyed|cannot find context|cannot find default execution context|inspected target navigated/i.test(error.message)) return false;
          throw error;
        }
      }, "navigation to " + expected);
    };
    await cdp.send("Page.enable");
    await cdp.send("DOM.enable");
    await cdp.send("Page.setDownloadBehavior", {behavior: "allow", downloadPath: downloads});
    const url = pathToFileURL(path.join(__dirname, "../docs/liquidez.html")).href;
    await navigate(url);
    await waitFor(() => evalJS("document.querySelectorAll('#month-inputs tr').length === 12 && document.querySelectorAll('#summary tr').length > 0"), "initial calculator");
    const selectFile = async filename => {
      const root = await cdp.send("DOM.getDocument");
      const node = await cdp.send("DOM.querySelector", {nodeId: root.root.nodeId, selector: "#budget-file"});
      assert.ok(node.nodeId, "file input not found");
      await cdp.send("DOM.setFileInputFiles", {nodeId: node.nodeId, files: [filename]});
      await evalJS("document.getElementById('import-budget').click(); true");
      await waitFor(() => evalJS("!document.getElementById('import-budget').disabled"), "file import");
    };
    const opening = await evalJS("document.getElementById('opening').value");
    const reserve = await evalJS("document.getElementById('reserve').value");
    await selectFile(validPath);
    assert.match(await evalJS("document.getElementById('import-status').textContent"), /12 meses importado/);
    assert.equal(await evalJS("document.querySelectorAll('#month-inputs tr')[5].querySelector('input').value"), "30000");
    assert.equal(await evalJS("document.getElementById('opening').value"), opening);
    assert.equal(await evalJS("document.getElementById('reserve').value"), reserve);
    assert.match(await evalJS("document.getElementById('summary').textContent"), /15\.000,00/);
    await selectFile(invalidPath);
    assert.match(await evalJS("document.getElementById('import-status').textContent"), /Mês 1/);
    assert.equal(await evalJS("document.querySelectorAll('#month-inputs tr')[5].querySelector('input').value"), "30000");
    assert.equal(await evalJS("document.querySelectorAll('#month-inputs tr')[0].querySelector('input').value"), "0");
    assert.match(await evalJS("document.getElementById('summary').textContent"), /15\.000,00/);
    assert.equal(await evalJS("document.getElementById('budget-file').value"), "");
    await evalJS("document.getElementById('save-budget').click(); true");
    const saved = await waitFor(async () => {
      try {return await fs.readFile(path.join(downloads, "agrofinbr-orcamento.csv"), "utf8");}
      catch (e) {return null;}
    }, "CSV download");
    assert.equal(saved, valid);
    console.log("Chromium CSV integration: valid import, invalid import preserves data, parameters unchanged, local download matches input.");

    // Generate a synthetic report using the actual Python CLI and serializer.
    // Only a mocked SIDRA response is used; this test does not call public APIs.
    const python = spawnSync("python", ["-c", [
      "from unittest.mock import patch",
      "from decimal import Decimal",
      "from agrofinbr import SidraRow",
      "from agrofinbr.cli import main",
      "rows = [SidraRow(Decimal(n), str(n), 'Cabeças', {'D1C':'31','D1N':'Exemplo <img src=x>','D2C':'105','D3C':str(y),'D4C':'2670'}, {}) for y,n in [(2023,100),(2024,120)]]",
      "with patch('agrofinbr.regional.sidra', return_value=rows):",
      "    raise SystemExit(main(['regional','cattle','31','2024']))"
    ].join("\n")], {encoding:"utf8",env:{...process.env,PYTHONPATH:path.resolve(__dirname,"../src")},timeout:15000});
    assert.equal(python.status,0,"Python regional export failed");
    const reportPath=path.join(dir,"synthetic-regional.json"),badReportPath=path.join(dir,"synthetic-inconsistent.json");
    await fs.writeFile(reportPath,python.stdout);
    const badReport=JSON.parse(python.stdout);badReport.indicators[0].current_value="999";
    await fs.writeFile(badReportPath,JSON.stringify(badReport));
    await navigate(pathToFileURL(path.join(__dirname,"../docs/painel.html")).href);
    await evalJS("document.querySelector('#regional-tools summary').click();true");
    await waitFor(()=>evalJS("!!document.getElementById('regional-values') && document.querySelectorAll('#regional-values tr').length===6"),"dashboard initialization");
    assert.match(await evalJS("document.getElementById('region-title').textContent"),/Soja/);
    await evalJS("document.getElementById('production').value='350000';document.getElementById('area').value='100';document.getElementById('yield-form').requestSubmit();true");
    assert.match(await evalJS("document.getElementById('yield-result').textContent"),/3\.500 kg\/ha/);
    const importReport=async filename=>{
      const root=await cdp.send("DOM.getDocument");
      const node=await cdp.send("DOM.querySelector",{nodeId:root.root.nodeId,selector:"#report-file"});
      assert.ok(node.nodeId);
      await cdp.send("DOM.setFileInputFiles",{nodeId:node.nodeId,files:[filename]});
      await evalJS("document.getElementById('load-report').click();true");
      await waitFor(()=>evalJS("!document.getElementById('load-report').disabled"),"regional import");
    };
    await evalJS("window.confirm=()=>false;true");
    await importReport(reportPath);
    assert.match(await evalJS("document.querySelector('#import-status').textContent"),/cancelada/);
    assert.equal(await evalJS("document.querySelector('#production').value"),"350000");
    assert.match(await evalJS("document.querySelector('#yield-result').textContent"),/3[.]500/);
    await evalJS("window.confirm=()=>true;true");
    await importReport(reportPath);
    assert.equal(await evalJS("document.querySelector('#production').value"),"");
    assert.match(await evalJS("document.getElementById('import-status').textContent"),/importado/);
    assert.match(await evalJS("document.getElementById('region-title').textContent"),/Exemplo <img src=x>/);
    assert.equal(await evalJS("document.getElementById('region-title').querySelectorAll('img').length"),0);
    assert.ok(await evalJS("document.querySelector('#region-actions').hidden&&document.querySelector('#region-plans').hidden"));
    assert.match(await evalJS("document.getElementById('regional-values').textContent"),/120/);
    assert.equal(await evalJS("document.getElementById('yield-section').hidden"),true);
    await importReport(badReportPath);
    assert.match(await evalJS("document.getElementById('import-status').textContent"),/inconsistente/);
    assert.match(await evalJS("document.getElementById('region-title').textContent"),/Exemplo/);
    await evalJS("window.confirm=()=>false;document.querySelector('#h-pair').click();true");
    assert.match(await evalJS("document.querySelector('#region-title').textContent"),/Exemplo/);
    await evalJS("window.confirm=()=>true;document.getElementById('restore').click();true");
    assert.match(await evalJS("document.getElementById('region-title').textContent"),/Soja/);
    assert.equal(await evalJS("document.getElementById('yield-section').hidden"),false);
    // Hold a valid import until after a different selection or a manual edit.
    const delayedImport=async()=>{
      await evalJS("window.originalRead=File.prototype.arrayBuffer;File.prototype.arrayBuffer=function(){return new Promise(resolve=>{window.finishRead=()=>resolve(window.originalRead.call(this))})};true");
      const root=await cdp.send("DOM.getDocument");
      const node=await cdp.send("DOM.querySelector",{nodeId:root.root.nodeId,selector:"#report-file"});
      await cdp.send("DOM.setFileInputFiles",{nodeId:node.nodeId,files:[reportPath]});
      await evalJS("document.querySelector('#load-report').click();File.prototype.arrayBuffer=window.originalRead;true");
      assert.ok(await evalJS("document.querySelector('#load-report').disabled"));
    };
    const finishImport=async()=>{
      await evalJS("window.finishRead();true");
      await waitFor(()=>evalJS("!document.querySelector('#load-report').disabled"),"deferred report read");
    };
    await delayedImport();
    await evalJS("document.querySelector('#h-pair').click();true");
    await finishImport();
    assert.match(await evalJS("document.querySelector('#region-origin').textContent"),/Histórico/);
    await delayedImport();
    await evalJS("window.confirm=()=>false;document.querySelector('#area').value='77';true");
    await finishImport();
    assert.equal(await evalJS("document.querySelector('#area').value"),"77");
    assert.match(await evalJS("document.querySelector('#region-origin').textContent"),/Histórico/);
    console.log("Chromium dashboard integration: Python JSON import, inconsistent report rejected, text escaped, manual edits, deferred reading, yield comparison and restore passed.");

    await navigate(pathToFileURL(path.join(__dirname,"../docs/custos.html")).href);
    await waitFor(()=>evalJS("!!document.getElementById('economic-result') && document.querySelectorAll('#economic-result .metric').length===10"),"economic cost initialization");
    assert.match(await evalJS("document.getElementById('economic-result').textContent"),/128\.000,00/);
    assert.match(await evalJS("document.getElementById('economic-result').textContent"),/-R\$\s*28\.000,00/);
    await evalJS("document.getElementById('revenue').value='150000';document.getElementById('revenue').dispatchEvent(new Event('input',{bubbles:true}));true");
    assert.match(await evalJS("document.getElementById('economic-result').textContent"),/22\.000,00/);
    await evalJS("document.getElementById('revenue').value='-1';document.getElementById('revenue').dispatchEvent(new Event('input',{bubbles:true}));true");
    assert.equal(await evalJS("document.querySelectorAll('#economic-result .metric').length"),0);
    assert.match(await evalJS("document.getElementById('economic-status').textContent"),/não negativos/);
    await evalJS("document.getElementById('economic-form').reset();true");
    await waitFor(()=>evalJS("document.querySelectorAll('#economic-result .metric').length===10"),"economic cost reset");
    assert.match(await evalJS("document.getElementById('economic-result').textContent"),/-R\$\s*28\.000,00/);
    await evalJS("document.getElementById('quantity').value='0';document.getElementById('quantity').dispatchEvent(new Event('input',{bubbles:true}));true");
    assert.equal(await evalJS("document.querySelectorAll('#economic-result .metric').length"),7);
    assert.match(await evalJS("document.getElementById('economic-status').textContent"),/Custos por unidade indisponíveis/);
    await evalJS("document.getElementById('revenue').value='0';document.getElementById('revenue').dispatchEvent(new Event('input',{bubbles:true}));true");
    assert.equal(await evalJS("document.querySelectorAll('#economic-result .metric').length"),6);
    assert.match(await evalJS("document.getElementById('economic-status').textContent"),/Margem percentual indisponível/);
    await evalJS("document.getElementById('economic-form').reset();true");
    await waitFor(()=>evalJS("document.querySelectorAll('#economic-result .metric').length===10"),"economic optional metrics restored");
    await chooseTask("Depreciação e capital");
    await evalJS("document.getElementById('dep-period').value='0.5';document.getElementById('dep-period').dispatchEvent(new Event('input',{bubbles:true}));true");
    assert.match(await evalJS("document.getElementById('dep-result').textContent"),/9\.000,00/);
    assert.equal(await evalJS("document.getElementById('depreciation').value"),"18000");
    await chooseTask("Mudança de manejo");
    assert.match(await evalJS("document.getElementById('partial-result').textContent"),/7\.000,00/);
    console.log("Chromium economics interaction: updated results, invalid inputs, reset, depreciation and separate budget values passed.");
    {
    await chooseTask("Custos da Conab");
    assert.ok(await evalJS("document.getElementById('ref-files').getClientRects().length>0"));
    // Synthetic references: never included in the source-data archive.
    const refSha="a".repeat(64),refUrl="https://www.gov.br/conab/pt-br/atuacao/informacoes-agropecuarias/custos-de-producao/arquivos-custo-de-producao/agricolas/example.xls/@@download/file";
    const refRow=(year,ha)=>({sheet:"test-"+year,status:"accepted_local",source_group:"milho1",source_url:refUrl,source_sha256:refSha,municipality:"Carira",uf:"SE",harvest:"3ª SAFRA - "+year+"/"+year.slice(2),reference_month:year+"-03",productivity_kg_ha:"6000",technical_description:["Plantio direto"],crop_description:["MILHO"],calculation_basis:["Ex-Ant"],report_type:["Estimado"],cultivation_stage:null,productivity_basis:"explicit_per_hectare",costs:Object.fromEntries(["variavel","operacional","total"].map((l,i)=>[l,{brl_ha:String(ha-1000*(2-i)),brl_sc60kg:String((ha-1000*(2-i))/100),cells:{brl_ha:"B10",brl_sc60kg:"C10"}}]))});
    const refLocalPath=path.join(dir,"synthetic-cost-references.json"),refPricePath=path.join(dir,"synthetic-cost-prices.json"),badRefPath=path.join(dir,"synthetic-bad-costs.json");
    const refData={audit:{source:"milho1",url:refUrl,sha256:refSha,worksheets:2,counts:{accepted_local:2}},sheets:[refRow("2024",5000),refRow("2025",6000)]};
    await fs.writeFile(refLocalPath,JSON.stringify(refData));
    await fs.writeFile(refPricePath,JSON.stringify(["agrofinbr-market-v1",[["milho","Carira - SE","BRL/sc60kg","producer","monthly","local",[["2025-03-01","90"]]],["milho","SE","BRL/sc60kg","producer","monthly","local",[["2025-03-01","120"]]]]]));
    await fs.writeFile(badRefPath,JSON.stringify({...refData,audit:{...refData.audit,worksheets:3}}));
    const putReferenceFile=async(id,filename)=>{
      const root=await cdp.send("DOM.getDocument"),node=await cdp.send("DOM.querySelector",{nodeId:root.root.nodeId,selector:"#"+id});
      assert.ok(node.nodeId);
      await cdp.send("DOM.setFileInputFiles",{nodeId:node.nodeId,files:[filename]});
    };
    assert.equal(await evalJS("document.getElementById('ref-explorer').hidden"),true);
    await putReferenceFile("ref-files",refLocalPath);
    await waitFor(()=>evalJS("document.querySelectorAll('#ref-table tbody tr').length===2"),"local references loaded");
    await evalJS("document.querySelector('#ref-table tbody button').click();true");
    assert.equal(await evalJS("document.querySelectorAll('#ref-chart [data-cost-layer]').length"),6);
    const costMarks=await evalJS(`(()=>{
      const key=e=>[e.getAttribute("data-cost-layer"),e.localName,e.getAttribute("fill")];
      return {legend:[...document.querySelectorAll("#ref-legend [data-cost-layer]")].map(key),points:[...document.querySelectorAll("#ref-chart [data-cost-layer]")].map(key)};
    })()`);
    assert.equal(new Set(costMarks.legend.map(x=>x[1])).size,3,"Cost layers require distinct shapes");
    for(const mark of costMarks.legend)assert.equal(costMarks.points.filter(x=>JSON.stringify(x)===JSON.stringify(mark)).length,2,"Legend shape/color matches plotted observations");
    assert.equal(await evalJS("document.querySelectorAll('#ref-chart-table tbody tr').length"),2);
    assert.match(await evalJS("document.getElementById('ref-chart-table').textContent"),/5000 · cél\. B10/);
    assert.match(await evalJS("document.getElementById('ref-chart-note').textContent"),/R\$\/ha/);
    assert.ok(await evalJS("document.getElementById('ref-chart-prev').disabled&&document.getElementById('ref-chart-next').disabled"));
    assert.equal(await evalJS("document.getElementById('ref-chart').getAttribute('aria-describedby')"),"ref-legend ref-chart-note");
    assertAxisLabels(await evalJS("("+visibleAxisLabels.toString()+")()"),"costs per hectare");
    await evalJS("document.getElementById('ref-unit').value='brl_sc60kg';document.getElementById('ref-unit').dispatchEvent(new Event('change'));true");
    assertAxisLabels(await evalJS("("+visibleAxisLabels.toString()+")()"),"costs per bag");
    assert.match(await evalJS("document.getElementById('ref-chart-table').textContent"),/50 · cél\. C10/);
    assert.match(await evalJS("document.getElementById('ref-chart-table').textContent"),/R\$\/saca de 60 kg/);
    await evalJS("document.getElementById('ref-unit').value='brl_ha';document.getElementById('ref-unit').dispatchEvent(new Event('change'));true");
    assert.equal(await evalJS("document.querySelectorAll('#ref-metrics .metric').length"),7);
    assert.equal(await evalJS("document.querySelectorAll('#ref-scenario .metric').length"),0);
    await putReferenceFile("ref-price-file",refPricePath);
    await waitFor(()=>evalJS("!document.getElementById('ref-price-match').hidden"),"compatible reference quote");
    assert.equal(await evalJS("document.getElementById('ref-price-select').options.length"),1);
    assert.equal(await evalJS("document.getElementById('ref-use-price').disabled"),true);
    await evalJS("document.getElementById('ref-price-confirm').click();document.getElementById('ref-use-price').click();true");
    assert.equal(await evalJS("document.getElementById('ref-price').value"),"90");
    await evalJS("document.getElementById('ref-area').value='10';document.getElementById('ref-area').dispatchEvent(new Event('input'));true");
    assert.match(await evalJS("document.getElementById('ref-scenario').textContent"),/30\.000,00/);
    await evalJS("document.getElementById('ref-cfads').value='20000';document.getElementById('ref-debt').value='10000';document.getElementById('ref-debt').dispatchEvent(new Event('input'));true");
    assert.match(await evalJS("document.getElementById('ref-credit').textContent"),/2x/);
    await putReferenceFile("ref-files",badRefPath);
    await waitFor(()=>evalJS("document.getElementById('ref-status').textContent.includes('rejeitada')"),"invalid cost report rejected");
    assert.equal(await evalJS("document.querySelectorAll('#ref-table tbody tr').length"),2);
    await evalJS("document.getElementById('ref-tech').value='inexistente';document.getElementById('ref-tech').dispatchEvent(new Event('input'));true");
    assert.equal(await evalJS("document.getElementById('ref-detail').hidden"),true);
    assert.equal(await evalJS("document.querySelectorAll('#ref-table tbody tr').length"),0);
    assert.equal(await evalJS("document.getElementById('ref-history').hidden"),true);
    assert.equal(await evalJS("document.querySelectorAll('#ref-chart-table tbody tr').length"),0);

    // A larger synthetic comparable group exercises table pagination, not source data.
    await evalJS("document.getElementById('ref-tech').value='';document.getElementById('ref-tech').dispatchEvent(new Event('input'));true");
    const largePath=path.join(dir,"synthetic-cost-chart-paging.json");
    const many=Array.from({length:51},(_,i)=>{const year=2000+Math.floor(i/12),month=String(i%12+1).padStart(2,"0"),row=refRow(String(year),5000+i*100);return {...row,sheet:"fixture-"+i,reference_month:year+"-"+month};});
    await fs.writeFile(largePath,JSON.stringify({audit:{source:"milho1",url:refUrl,sha256:refSha,worksheets:many.length,counts:{accepted_local:many.length}},sheets:many}));
    await putReferenceFile("ref-files",largePath);
    await waitFor(()=>evalJS("document.getElementById('ref-count').textContent.includes('51 referências')"),"large cost group imported");
    await evalJS("document.querySelector('#ref-table tbody button').click();true");
    assert.equal(await evalJS("document.querySelectorAll('#ref-chart [data-cost-layer]').length"),153);
    assert.equal(await evalJS("document.querySelectorAll('#ref-chart-table tbody tr').length"),50);
    await evalJS("document.getElementById('ref-chart-next').click();true");
    assert.equal(await evalJS("document.querySelectorAll('#ref-chart-table tbody tr').length"),1);
    assert.match(await evalJS("document.getElementById('ref-chart-table').textContent"),/fixture-50/);
    assert.ok(await evalJS("document.getElementById('ref-chart-next').disabled"));
    await evalJS("document.getElementById('ref-chart-prev').click();true");
    assert.equal(await evalJS("document.querySelectorAll('#ref-chart-table tbody tr').length"),50);
    console.log("Cost chart: distinct markers, exact values, missing-state clearing and 51-row pagination passed.");

    // Restore the previous nonmatching filter before reimporting the original
    // fixture; the pagination test intentionally used a different filter.
    await evalJS("document.getElementById('ref-tech').value='inexistente';document.getElementById('ref-tech').dispatchEvent(new Event('input'));document.getElementById('ref-files').value='';true");
    assert.equal(await evalJS("document.querySelectorAll('#ref-table tbody tr').length"),0);
    await putReferenceFile("ref-files",refLocalPath);
    await waitFor(()=>evalJS("document.querySelectorAll('#ref-table tbody tr').length===0&&document.getElementById('ref-status').textContent.startsWith('2 referências aceitas')&&document.getElementById('ref-tech').value==='inexistente'"),"reference import with previous filter");
    await evalJS("document.getElementById('ref-tech').value='';document.getElementById('ref-tech').dispatchEvent(new Event('input'));true");
    await waitFor(()=>evalJS("document.querySelectorAll('#ref-table tbody tr').length===2"),"reset technology filter");
    await evalJS("document.querySelector('#ref-table tbody button').click();document.getElementById('ref-export-selected').click();true");
    const selectedPath=path.join(downloads,"agrofinbr-referencia-custo.json");
    const saved=await waitFor(async()=>{try{return JSON.parse(await fs.readFile(selectedPath,"utf8"));}catch(e){return null;}},"selected local reference download");
    assert.equal(saved.audit.worksheets,1);assert.equal(saved.sheets[0].sheet,"test-2025");
    assert.equal(saved.sheets[0].costs.total.brl_ha,"6000");
    assert.ok(!Object.hasOwn(saved.sheets[0],"area"));
    await evalJS("document.getElementById('ref-clear').click();true");
    assert.equal(await evalJS("document.getElementById('ref-explorer').hidden"),true);
    assert.equal(await evalJS("document.getElementById('ref-price').value"),"");
    console.log("Chromium Conab reference integration: local file validation, filters, chart, strict quote matching, explicit confirmation, scenarios and clearing passed.");
    await navigate(pathToFileURL(path.join(__dirname,"../docs/safra.html")).href);
    await waitFor(()=>evalJS("!!document.getElementById('conab-transfer-file')"),"crop reference recipient");
    const beforeCrop=await evalJS("JSON.stringify(['area','price','coe','cot','ct','yield'].map(id=>document.getElementById(id).value))");
    await putReferenceFile("conab-transfer-file",selectedPath);
    await waitFor(()=>evalJS("!document.getElementById('conab-transfer-data').hidden"),"crop selected reference imported");
    assert.equal(await evalJS("document.querySelectorAll('#conab-transfer-metrics .metric').length"),7);
    assert.equal(await evalJS("document.getElementById('conab-transfer-yield').disabled"),true);
    assert.equal(await evalJS("JSON.stringify(['area','price','coe','cot','ct','yield'].map(id=>document.getElementById(id).value))"),beforeCrop);
    await evalJS("document.getElementById('conab-transfer-confirm').click();document.getElementById('conab-transfer-yield').click();true");
    assert.equal(await evalJS("document.getElementById('yield').value"),"100");
    assert.deepEqual(JSON.parse(await evalJS("JSON.stringify(['area','price','coe','cot','ct'].map(id=>document.getElementById(id).value))")),JSON.parse(beforeCrop).slice(0,5));
    await evalJS("document.getElementById('conab-transfer-clear').click();true");
    assert.equal(await evalJS("document.getElementById('conab-transfer-data').hidden"),true);
    await navigate(pathToFileURL(path.join(__dirname,"../docs/liquidez.html")).href);
    await waitFor(()=>evalJS("!!document.getElementById('conab-transfer-file')&&document.querySelectorAll('#summary tr').length>0"),"liquidity reference recipient");
    const beforeCash=await evalJS("JSON.stringify([document.getElementById('opening').value,document.getElementById('reserve').value,document.getElementById('summary').textContent])");
    await putReferenceFile("conab-transfer-file",selectedPath);
    await waitFor(()=>evalJS("!document.getElementById('conab-transfer-data').hidden"),"liquidity selected reference imported");
    assert.equal(await evalJS("document.querySelectorAll('#conab-transfer-metrics .metric').length"),7);
    assert.equal(await evalJS("JSON.stringify([document.getElementById('opening').value,document.getElementById('reserve').value,document.getElementById('summary').textContent])"),beforeCash);
    await putReferenceFile("conab-transfer-file",badRefPath);
    await waitFor(()=>evalJS("document.getElementById('conab-transfer-status').textContent.includes('rejeitada')"),"invalid selected reference rejected");
    assert.equal(await evalJS("document.getElementById('conab-transfer-data').hidden"),true);
    assert.equal(await evalJS("JSON.stringify([document.getElementById('opening').value,document.getElementById('reserve').value,document.getElementById('summary').textContent])"),beforeCash);
    console.log("Chromium portable reference: exported exact original data, transferred confirmed productivity only, preserved cash assumptions and rejected invalid file.");

    await navigate(pathToFileURL(path.join(__dirname,"../docs/projeto.html")).href);
    await evalJS(`(()=>{
     const g=k=>document.getElementById("g-"+k);
     g("pick-milho").click();
     const set=(k,v)=>{const x=g("milho-"+k);x.value=v;x.dispatchEvent(new Event("input",{bubbles:true}));};
     set("size","10");set("yield","100");set("price","80");set("basis","unit");
     Array.from(g("milho").querySelectorAll("button")).find(x=>x.textContent==="Somar meus gastos").click();
     set("expense0","1500,55");set("expense1","2499,45");return true;
    })()`);
    assert.equal(await evalJS("document.getElementById('g-milho-cost').value"),"4000,00");
    await putReferenceFile("g-milho-report",refLocalPath);
    await waitFor(()=>evalJS("document.getElementById('g-milho-ref').length===2"),"compatible cost references");
    await evalJS("document.querySelector('#g-milho-compare-cost button').click();document.getElementById('g-run').click();true");
    assert.match(await evalJS("document.getElementById('g-each').textContent"),/test-2025.*Total .*6[.]000,00.*2[.]000,00/);
    assert.match(await evalJS("document.getElementById('g-summary').textContent"),/40[.]000,00/);
    const setCostYear=year=>evalJS(`(()=>{
      const choice=document.querySelector("#g-milho-cost-year");
      choice.value="${year}";
      for(const event of ["input","change"])choice.dispatchEvent(new Event(event,{bubbles:true}));
      return [...document.querySelector("#g-milho-ref").options].map(x=>x.textContent.split(" · ").at(-1));
    })()`);
    assert.deepEqual(await setCostYear("2024"),["test-2024"]);
    await evalJS("window.confirm=()=>false;document.querySelector('#g-milho-compare-cost button').click();true");
    assert.ok(await evalJS("!document.querySelector('#g-result').hidden&&document.querySelector('#g-each').textContent.includes('test-2025')"));
    await evalJS(`(()=>{
      window.confirm=()=>true;
      const place=document.querySelector("#g-milho-place");
      place.value="28";place.dispatchEvent(new Event("change"));
      place.closest("details").querySelector("button").click();
      return true;
    })()`);
    const previewText=()=>evalJS("document.querySelector('#g-milho-compare-cost').textContent");
    assert.match(await previewText(),/Anos diferentes .*03\/2024, PAM de 2025/);
    assert.deepEqual(await setCostYear("2025"),["test-2025"]);
    assert.doesNotMatch(await previewText(),/Anos diferentes/);
    await setCostYear("2024");
    await evalJS("document.querySelector('#g-milho-compare-cost button').click();document.querySelector('#g-run').click();true");
    assert.match(await evalJS("document.querySelector('#g-each').textContent"),/Anos diferentes .*03\/2024, PAM de 2025/);
    await evalJS("document.querySelector('#g-milho-yield').dispatchEvent(new Event('input',{bubbles:true}));document.querySelector('#g-run').click();true");
    assert.doesNotMatch(await previewText(),/Anos diferentes/);
    assert.doesNotMatch(await evalJS("document.querySelector('#g-each').textContent"),/Anos diferentes/);
    const costCsv=await evalJS(`(()=>{
      const reader=costReader(),row=reader.parseCostReport(${JSON.stringify(JSON.stringify(refData))},reader.costRefToday()).rows[0];
      const plan=["agrofinbr-guide-v1","own",[
       ["milho","10.00","100.00","80.00","4000.00","unit",null,null,[null,reader.portableCostReport(row)]],
       ["soja","1.00","50.00","100.00","2000.00","unit"]],["5.00","0.00"],[],[]];
      return marginsCsv(plan);
    })()`);
    const costLines=costCsv.trim().split("\r\n").map(line=>line.split(";"));
    assert.deepEqual(costLines.map(line=>line.slice(-2)),[["custo_uf","custo_mes_referencia"],["SE","2024-03"],["SE","2024-03"],["",""],["",""]]);
    assert.ok(costLines.every(line=>line.length===costLines[0].length));
    assert.doesNotMatch(costCsv,/Carira|test-2024|Plantio direto/);
    await putReferenceFile("g-milho-report",badRefPath);
    await waitFor(()=>evalJS("document.getElementById('g-milho-compare-cost').textContent.includes('preservado')"),"invalid cost ignored");
    assert.ok(await evalJS("!document.getElementById('g-result').hidden"));
    assert.ok(await evalJS("document.querySelector('#g-milho-cost-year').parentElement.hidden&&document.querySelector('#g-milho-cost-year').length===0"));
    const ambiguous=structuredClone(refData);
    const [first,second]=ambiguous.sheets;
    ambiguous.sheets[1]={...first,sheet:second.sheet,costs:second.costs};
    await fs.writeFile(refLocalPath,JSON.stringify(ambiguous));
    await putReferenceFile("g-milho-report",refLocalPath);
    await waitFor(()=>evalJS("document.querySelector('#g-milho-ref').length===2"),"both matching identities kept");
    assert.match(await previewText(),/2 abas com a mesma identificação/);
    assert.ok(await evalJS("document.querySelector('#g-milho-cost-year').parentElement.hidden&&!document.querySelector('#g-result').hidden"));
    console.log("Farm itemization, local cost period, matching identities, CSV and invalid reference preservation passed.");

    for(const code of ["canola","girassol","mamona"]){
      const fixture=structuredClone(refData);
      fixture.audit.source=code;
      for(const row of fixture.sheets){row.source_group=code;row.crop_description=[code.toUpperCase()];}
      const source=path.join(dir,code+"-synthetic.json");
      await fs.writeFile(source,JSON.stringify(fixture));
      await evalJS("document.querySelector('#g-pick-"+code+"').click();true");
      const prefix="g-"+code+"-";
      assert.equal(await evalJS("document.getElementById('"+prefix+"week')===null"),true);
      await putReferenceFile(prefix+"report",source);
      await waitFor(()=>evalJS("document.getElementById('"+prefix+"ref').length===2"),"crop match "+code);
      await putReferenceFile(prefix+"report",refLocalPath);
      await waitFor(()=>evalJS("document.getElementById('"+prefix+"compare-cost').textContent.includes('preservado')"),"wrong crop ignored "+code);
      assert.equal(await evalJS("document.getElementById('"+prefix+"ref').length"),0);
    }
    }


    await navigate(pathToFileURL(path.join(__dirname,"../docs/propriedade.html")).href);
    await waitFor(()=>evalJS("!!document.getElementById('farm-summary') && document.querySelectorAll('#farm-summary .metric').length===6"),"whole farm initialization");
    assert.match(await evalJS("document.getElementById('farm-summary').textContent"),/110\.000,00/);
    assert.match(await evalJS("document.getElementById('balance-results').textContent"),/700\.000,00/);
    const editField=async(selector,value)=>evalJS("(()=>{const x=document.querySelector("+JSON.stringify(selector)+");x.value="+JSON.stringify(value)+";x.dispatchEvent(new Event('input',{bubbles:true}));return true})()");
    await editField("#transfers tr td:nth-child(3) input","50000");
    assert.match(await evalJS("document.getElementById('farm-summary').textContent"),/110\.000,00/);
    await editField("#transfers tr td:nth-child(2) input","unknown");
    assert.equal(await evalJS("document.querySelectorAll('#farm-summary .metric').length"),0);
    assert.equal(await evalJS("document.getElementById('farm-export').disabled"),true);
    await evalJS("document.getElementById('farm-reset').click();true");
    assert.match(await evalJS("document.getElementById('farm-summary').textContent"),/110\.000,00/);
    await evalJS("document.getElementById('farm-export').click();true");
    const farmPath=path.join(downloads,"agrofinbr-propriedade.json");
    await waitFor(async()=>{try{return await fs.readFile(farmPath,"utf8");}catch(e){return null;}},"whole farm JSON download");
    const farmPython=spawnSync("python",["-m","agrofinbr","whole-farm",farmPath],{encoding:"utf8",env:{...process.env,PYTHONPATH:path.resolve(__dirname,"../src")},timeout:15000});
    assert.equal(farmPython.status,0,"whole farm JSON rejected by Python");
    assert.equal(Number(JSON.parse(farmPython.stdout).economic_profit),110000);
    await editField("#closing-current_liabilities","0");
    assert.match(await evalJS("document.getElementById('balance-results').textContent"),/Liquidez corrente2x—/);
    await evalJS("document.getElementById('diag-reset').click();true");
    await evalJS("document.getElementById('diag-export').click();true");
    const diagPath=path.join(downloads,"agrofinbr-balanco.json");
    await waitFor(async()=>{try{return await fs.readFile(diagPath,"utf8");}catch(e){return null;}},"diagnosis JSON download");
    const diagPython=spawnSync("python",["-m","agrofinbr","financial-diagnosis",diagPath],{encoding:"utf8",env:{...process.env,PYTHONPATH:path.resolve(__dirname,"../src")},timeout:15000});
    assert.equal(diagPython.status,0,"financial JSON rejected by Python");
    assert.equal(Number(JSON.parse(diagPython.stdout).return_on_assets_pct),10);
    console.log("Chromium whole-farm interaction: transfer invariance, invalid inputs, reset and Python roundtrip of both local exports passed.");

    await navigate(pathToFileURL(path.join(__dirname,"../docs/maquinas.html")).href);
    await waitFor(()=>evalJS("!!document.getElementById('machine-summary') && document.querySelectorAll('#machine-summary .metric').length===4"),"machinery initialization");
    assert.match(await evalJS("document.getElementById('machine-summary').textContent"),/123\.400,00/);
    await editField("#annual_hours","800");
    assert.match(await evalJS("document.getElementById('machine-status').textContent"),/superior à capacidade/);
    await editField("#annual_hours","464");
    assert.match(await evalJS("document.querySelectorAll('#machine-summary .metric')[2].textContent"),/R\$\s*0,00/);
    await editField("#residual_value","400000");
    assert.equal(await evalJS("document.querySelectorAll('#machine-summary .metric').length"),0);
    await evalJS("document.getElementById('machine-form').reset();true");
    await waitFor(()=>evalJS("document.querySelectorAll('#machine-summary .metric').length===4"),"machinery reset");
    await editField("#efficiency","0");
    assert.equal(await evalJS("document.querySelectorAll('#capacity-summary .metric').length"),0);
    await evalJS("document.getElementById('capacity-form').reset();true");
    await waitFor(()=>evalJS("document.querySelectorAll('#capacity-summary .metric').length===3"),"capacity reset");
    console.log("Chromium machinery interaction: capacity warning, equal cost, invalid residual, and resets passed.");

    await navigate(pathToFileURL(path.join(__dirname,"../docs/planejamento.html")).href);
    await waitFor(()=>evalJS("!!document.getElementById('plan-summary') && document.querySelectorAll('#plan-summary .metric').length===3"),"planning initialization");
    assert.match(await evalJS("document.getElementById('plan-status').textContent"),/612000\/7/);
    await editField("#a-min","100");
    assert.match(await evalJS("document.getElementById('plan-status').textContent"),/Mínimos inviáveis/);
    assert.equal(await evalJS("document.getElementById('save-plan').disabled"),true);
    await evalJS("document.getElementById('plan-form').reset();true");
    await waitFor(()=>evalJS("document.querySelectorAll('#plan-summary .metric').length===3"),"planning reset");
    await evalJS("document.getElementById('save-plan').click();true");
    const planPath=path.join(downloads,"agrofinbr-plano.json");
    await waitFor(async()=>{try{return await fs.readFile(planPath,"utf8");}catch(e){return null;}},"plan JSON download");
    const planPython=spawnSync("python",["-m","agrofinbr","optimize-plan",planPath],{encoding:"utf8",env:{...process.env,PYTHONPATH:path.resolve(__dirname,"../src")},timeout:15000});
    assert.equal(planPython.status,0,"planning JSON rejected by Python");
    assert.equal(JSON.parse(planPython.stdout).objective_value,"612000/7");
    assert.match(await evalJS("document.getElementById('land-summary').textContent"),/2\.500,00/);
    assert.match(await evalJS("document.getElementById('land-results').textContent"),/-R\$\s*2\.400,00/);
    await editField("#rent-share","101");
    assert.equal(await evalJS("document.querySelectorAll('#land-results tr').length"),0);
    assert.match(await evalJS("document.getElementById('land-status').textContent"),/100%/);
    await evalJS("document.getElementById('land-form').reset();true");
    await waitFor(()=>evalJS("document.querySelectorAll('#land-results tr').length===3"),"land reset");
    console.log("Chromium planning interaction: exact solution, infeasible minimum, Python export roundtrip, land stress and validation passed.");
    await navigate(pathToFileURL(path.join(__dirname,"../docs/safra.html")).href);
    await waitFor(()=>evalJS("!!document.getElementById('crop-summary') && document.querySelectorAll('#crop-summary .metric').length===6"),"crop initialization");
    assert.match(await evalJS("document.getElementById('crop-summary').textContent"),/250\.000,00/);
    await editField("#mode","detail");
    assert.equal(await evalJS("document.getElementById('detail-cost').hidden"),false);
    assert.match(await evalJS("document.getElementById('used-coe').textContent"),/5\.000,00/);
    await editField("#fertilizers","2000");
    assert.match(await evalJS("document.getElementById('crop-summary').textContent"),/230\.000,00/);
    await editField("#mode","quick");
    assert.match(await evalJS("document.getElementById('crop-summary').textContent"),/250\.000,00/);
    await editField("#yield","60,5");
    assert.match(await evalJS("document.getElementById('crop-summary').textContent"),/257\.500,00/);
    await editField("#area","0");
    assert.equal(await evalJS("document.querySelectorAll('#crop-summary .metric').length"),0);
    assert.equal(await evalJS("document.getElementById('download-crop').disabled"),true);
    await evalJS("document.getElementById('crop-form').reset();true");
    await waitFor(()=>evalJS("document.querySelectorAll('#crop-summary .metric').length===6"),"crop reset");
    await evalJS("document.getElementById('download-crop').click();true");
    const cropPath=path.join(downloads,"agrofinbr-safra.csv");
    const cropCsv=await waitFor(async()=>{try{return await fs.readFile(cropPath,"utf8");}catch(e){return null;}},"crop CSV download");
    assert.match(cropCsv,/base;sc;100;60;150;CT;6500;650000;/);
    assert.match(cropCsv,/estresse;sc;100;48;135;CT;7000;700000;/);
    console.log("Chromium crop interaction: independent cost modes, comma decimal, invalid input, reset and local CSV export passed.");
    await navigate(pathToFileURL(path.join(__dirname,"../docs/liquidez.html")).href);
    await waitFor(()=>evalJS("!!document.getElementById('cash-answer') && document.querySelectorAll('#cash-answer p').length===3"),"plain-language cash answer");
    assert.match(await evalJS("document.getElementById('cash-answer').textContent"),/primeiro saldo negativo no mês 3/);
    assert.match(await evalJS("document.getElementById('cash-answer').textContent"),/4\.500,00/);
    await editField("#opening","50000");
    assert.equal(await evalJS("document.querySelectorAll('#summary tr').length"),0);
    assert.equal(await evalJS("document.getElementById('download').disabled"),true);
    assert.equal(await evalJS("document.getElementById('cash-answer').textContent"),"");
    await evalJS("document.getElementById('budget').requestSubmit();true");
    assert.match(await evalJS("document.getElementById('cash-answer').textContent"),/nenhum saldo negativo/);
    await navigate(pathToFileURL(path.join(__dirname,"../docs/risco.html")).href);
    await waitFor(()=>evalJS("!!document.getElementById('risk-answer') && document.querySelectorAll('#risk-answer p').length===3"),"plain-language risk answer");
    assert.match(await evalJS("document.getElementById('risk-answer').textContent"),/simulações tiveram resultado operacional negativo/);
    assert.ok(await evalJS("!document.getElementById('risk-chart-panel').hidden&&!document.getElementById('risk-result-panel').hidden"));
    assert.match(await evalJS("document.getElementById('risk-scale').textContent"),/Escala comum \(R\$\)/);
    await evalJS("document.querySelector('#risk-advanced summary').click();true");
    await editField("#samples","100");
    assert.equal(await evalJS("document.getElementById('risk-answer').textContent"),"");
    assert.equal(await evalJS("document.getElementById('download').disabled"),true);
    assert.ok(await evalJS("document.getElementById('risk-chart-panel').hidden&&document.getElementById('risk-result-panel').hidden&&!document.getElementById('risk-scale').textContent"));
    await evalJS("document.getElementById('model').requestSubmit();true");
    assert.match(await evalJS("document.getElementById('status').textContent"),/100 simulações/);
    assert.ok(await evalJS("!document.getElementById('risk-chart-panel').hidden&&!document.getElementById('risk-result-panel').hidden&&document.querySelectorAll('#chart .chartrow').length===2"));
    await evalJS("window.confirm=()=>true;true");
    for(const [k,v] of Object.entries({volume:"100",cost:"10",min:"0,05",mid:"0,10",max:"0,15"}))await editField("#quick-"+k,v);
    await evalJS("document.getElementById('price-only').requestSubmit();true");
    assert.match(await evalJS("document.getElementById('risk-answer').textContent"),/Sistema A: 0%.*Sistema B: 50,17%/);
    await editField("#quick-mid","0,50");
    await evalJS("document.getElementById('price-only').requestSubmit();true");
    assert.ok(await evalJS("document.getElementById('download').disabled&&document.getElementById('risk-chart-panel').hidden"));
    assert.match(await evalJS("document.getElementById('quick-message').textContent"),/entre o mínimo/);
    console.log("Price-only comparison, decimal tie and invalid interval passed.");
    await navigate(pathToFileURL(path.join(__dirname,"../docs/investimentos.html")).href);
    await waitFor(()=>evalJS("!!document.getElementById('financing-result') && document.getElementById('financing-result').querySelectorAll('button').length===1"),"financing initial export");
    await editField("#principal","200000");
    assert.equal(await evalJS("document.getElementById('financing-result').querySelectorAll('button').length"),0);
    assert.match(await evalJS("document.getElementById('financing-error').textContent"),/Premissas alteradas/);
    await evalJS("document.getElementById('financing').requestSubmit();true");
    assert.equal(await evalJS("document.getElementById('financing-result').querySelectorAll('button').length"),1);
    console.log("Chromium decision workflows: plain-language cash and risk summaries, stale result removal and recalculation passed.");
    // Seasonal repayment uses annual effective rates and configurable timing.
    assert.match(await evalJS("document.getElementById('seasonal-result').textContent"),/144\.000,00/);
    await editField("#seasonal-grace","monthly");
    assert.equal(await evalJS("document.getElementById('seasonal-result').textContent"),"");
    await evalJS("document.getElementById('seasonal').requestSubmit();true");
    assert.equal(await evalJS("document.querySelectorAll('#seasonal-result table').length"),2);
    assert.equal(await evalJS("document.querySelectorAll('#seasonal-result table')[1].querySelectorAll('tbody tr').length"),14);
    await evalJS("document.getElementById('seasonal').reset();true");
    await waitFor(()=>evalJS("document.getElementById('seasonal-result').textContent.includes('144.000,00')"),"seasonal reset");
    await navigate(pathToFileURL(path.join(__dirname,"../docs/pecuaria.html")).href);
    await waitFor(()=>evalJS("!!document.getElementById('milkdetail-results') && document.querySelectorAll('#milkdetail-results .metric').length===14"),"detailed dairy initialization");
    assert.match(await evalJS("document.getElementById('milkdetail-results').textContent"),/13\.500,00/);
    assert.match(await evalJS("document.getElementById('milkdetail-results').textContent"),/Preço mínimo CT.*?2,04/);
    assert.match(await evalJS("document.getElementById('milkdetail-feed-change').closest('details').textContent"),/2,14 por litro/);
    assert.match(await evalJS("document.getElementById('milk-feed-change').closest('details').textContent"),/1,63 por litro/);
    await editField("#beef-initialYield","50");
    assert.match(await evalJS("document.getElementById('beef-results').textContent"),/663,30/);
    await editField("#milkdetail-feed","31000");
    assert.match(await evalJS("document.getElementById('milkdetail-results').textContent"),/12\.500,00/);
    assert.match(await evalJS("document.getElementById('milk-results').textContent"),/17\.500,00/);
    await editField("#milkdetail-sold","31000");
    assert.equal(await evalJS("document.getElementById('milkdetail-results').textContent"),"");
    await navigate(pathToFileURL(path.join(__dirname,"../docs/maquinas.html")).href);
    await waitFor(()=>evalJS("!!document.getElementById('machine-summary') && document.querySelectorAll('#machine-summary .metric').length===4"),"machine quote initialization");
    await editField("#quote-basis","ha");
    assert.match(await evalJS("document.getElementById('machine-status').textContent"),/252,00/);
    assert.match(await evalJS("document.getElementById('machine-summary').textContent"),/128\.000,00/);
    await editField("#efficiency","50");
    assert.match(await evalJS("document.getElementById('machine-status').textContent"),/168,00/);
    console.log("Chromium practical workflows: seasonal grace, detailed dairy independence, gain denominator and hectare quote conversion passed.");

    // End-to-end local workflow: crop -> credit -> cash, preview and repeat.
    await navigate(pathToFileURL(path.join(__dirname,"../docs/safra.html")).href);
    await waitFor(()=>evalJS("!!document.getElementById('suggest-cash') && !document.getElementById('suggest-cash').disabled"),"crop cash reference");
    await evalJS("document.getElementById('suggest-cash').click();true");
    assert.equal(await evalJS("document.getElementById('cash-receipts').value"),"900000.00");
    assert.equal(await evalJS("document.getElementById('cash-costs').value"),"500000.00");
    await evalJS("document.getElementById('crop-cash-form').requestSubmit();document.getElementById('download-cash').click();true");
    const cropCashPath=path.join(downloads,"agrofinbr-safra-caixa.csv");
    const cropCash=await waitFor(async()=>{try{return await fs.readFile(cropCashPath,"utf8");}catch(e){return null;}},"crop cash export");
    assert.match(cropCash,/6;900000,00;0,00;0,00;0,00;0,00;0,00/);
    await evalJS("(()=>{const m=document.getElementById('cash-schedule-mode');m.value='custom';m.dispatchEvent(new Event('change',{bubbles:true}));const rows=document.querySelectorAll('#cash-custom-rows tr');rows.forEach((tr,i)=>{const [r,c]=tr.querySelectorAll('input');r.value=i===5?'40':i===7?'60':'0';c.value=i<2?'50':'0';});rows[0].querySelector('input').dispatchEvent(new Event('input',{bubbles:true}));document.getElementById('crop-cash-form').requestSubmit();return true;})()");
    await waitFor(()=>evalJS("document.querySelectorAll('#crop-cash-rows tr').length===12 && !document.getElementById('download-cash').disabled"),"custom crop cash schedule");
    const customRowsText=await evalJS("document.getElementById('crop-cash-rows').textContent");
    assert.match(customRowsText,/360\.000,00/);
    assert.match(customRowsText,/540\.000,00/);
    assert.match(customRowsText,/250\.000,00/);
    // A six-decimal shortfall must not look like a completed 100% column.
    await evalJS("(()=>{const r=document.querySelectorAll('#cash-custom-rows tr')[7].querySelector('input');r.value='59.999999';r.dispatchEvent(new Event('input',{bubbles:true}));return true;})()");
    assert.match(await evalJS("document.getElementById('cash-custom-totals').textContent"),/99,999999% \(ajuste para 100%\)/);
    assert.equal(await evalJS("document.getElementById('download-cash').disabled"),true);
    await evalJS("document.getElementById('crop-cash-form').requestSubmit();true");
    assert.equal(await evalJS("document.getElementById('download-cash').disabled"),true);
    await evalJS("(()=>{const r=document.querySelectorAll('#cash-custom-rows tr')[7].querySelector('input');r.value='60';r.dispatchEvent(new Event('input',{bubbles:true}));document.getElementById('crop-cash-form').requestSubmit();return true;})()");
    await waitFor(()=>evalJS("!document.getElementById('download-cash').disabled"),"corrected exact crop schedule");
    assert.match(await evalJS("document.getElementById('cash-custom-totals').textContent"),/100% \(OK\)/);
    await navigate(pathToFileURL(path.join(__dirname,"../docs/investimentos.html")).href);
    await waitFor(()=>evalJS("!!document.getElementById('disbursement') && document.getElementById('seasonal-result').textContent.includes('144.000,00')"),"credit cash initialization");
    await editField("#disbursement","include");
    await evalJS("document.getElementById('seasonal').requestSubmit();true");
    assert.match(await evalJS("document.getElementById('seasonal-result').textContent"),/92\.000,00/);
    await evalJS("[...document.querySelectorAll('#seasonal-result button')].find(x=>x.textContent.includes('crédito para o caixa')).click();true");
    const creditCashPath=path.join(downloads,"agrofinbr-credito-caixa.csv");
    const creditCash=await waitFor(async()=>{try{return await fs.readFile(creditCashPath,"utf8");}catch(e){return null;}},"credit cash export");
    assert.match(creditCash,/12;0,00;0,00;0,00;0,00;52000,00;0,00/);
    await navigate(pathToFileURL(path.join(__dirname,"../docs/liquidez.html")).href);
    await waitFor(()=>evalJS("!!document.getElementById('import-scope') && document.querySelectorAll('#month-inputs tr').length===12"),"integrated cash initialization");
    await editField("#opening","100000");
    await selectFile(cropCashPath);
    assert.equal(await evalJS("document.querySelectorAll('#month-inputs tr')[5].querySelector('input').value"),"900000");
    await editField("#import-scope","credit");
    // editField emits input; dispatch the native select change as well.
    await evalJS("document.getElementById('import-scope').dispatchEvent(new Event('change',{bubbles:true}));true");
    await selectFile(creditCashPath);
    assert.equal(await evalJS("document.getElementById('merge-preview').hidden"),false);
    assert.equal(await evalJS("document.querySelectorAll('#month-inputs tr')[11].querySelectorAll('input')[4].value"),"0");
    await evalJS("document.getElementById('apply-component').click();true");
    assert.equal(await evalJS("document.querySelectorAll('#month-inputs tr')[11].querySelectorAll('input')[4].value"),"52000");
    assert.match(await evalJS("document.getElementById('cash-answer').textContent"),/280\.000,00/);
    assert.match(await evalJS("document.getElementById('summary').textContent"),/568\.000,00/);
    await selectFile(creditCashPath);await evalJS("document.getElementById('apply-component').click();true");
    assert.match(await evalJS("document.getElementById('summary').textContent"),/568\.000,00/);
    await selectFile(cropCashPath);
    assert.match(await evalJS("document.getElementById('import-status').textContent"),/fora das colunas/);
    assert.equal(await evalJS("document.getElementById('apply-component').disabled"),true);
    const mergedPython=spawnSync("python",["-m","agrofinbr","merge-budget",cropCashPath,creditCashPath,"credit"],{encoding:"utf8",env:{...process.env,PYTHONPATH:path.resolve(__dirname,"../src")},timeout:15000});
    assert.equal(mergedPython.status,0);
    const mergedPath=path.join(dir,"synthetic-integrated.csv");await fs.writeFile(mergedPath,mergedPython.stdout);
    const expectedPython=spawnSync("python",["-c","from agrofinbr import cash_liquidity,read_budget_csv; import sys; r=cash_liquidity(read_budget_csv(sys.argv[1]),100000); print(r.closing_cash,r.minimum_cash)",mergedPath],{encoding:"utf8",env:{...process.env,PYTHONPATH:path.resolve(__dirname,"../src")},timeout:15000});
    assert.equal(expectedPython.status,0);assert.match(expectedPython.stdout,/568000(?:\.00)? -280000(?:\.00)?/);
    console.log("Chromium integrated cash: crop and seasonal credit exports, preview, idempotent replacement, wrong-scope rejection and Python reconciliation passed.");

    await navigate(pathToFileURL(path.join(__dirname,"../docs/projeto.html")).href);
    await waitFor(()=>evalJS("!!document.getElementById('report-cards') && document.querySelectorAll('#report-cards .metric').length===4"),"project initial report");
    assert.match(await evalJS("document.getElementById('report-cards').textContent"),/614\.000,00/);
    assert.equal(await evalJS("document.querySelectorAll('#components tr').length"),4);
    assert.match(await evalJS("document.getElementById('future-summary').textContent"),/92\.000,00/);
    assert.match(await evalJS("document.getElementById('future-summary').textContent"),/credito_2/);
    await editField("#opening","999999");
    assert.equal(await evalJS("document.getElementById('save-project').disabled"),true);
    assert.equal(await evalJS("document.getElementById('component-code').disabled"),true);
    assert.equal(await evalJS("document.getElementById('draft-warning').hidden"),false);
    await evalJS("document.getElementById('discard-drafts').click();true");
    assert.equal(await evalJS("document.getElementById('opening').value"),"100000.00");
    assert.equal(await evalJS("document.getElementById('save-project').disabled"),false);
    // Import the crop file into its existing code and confirm replacement.
    await editField("#component-code","safra_1");
    const projectFile=async (selector,filename,button)=>{
      const root=await cdp.send("DOM.getDocument");
      const node=await cdp.send("DOM.querySelector",{nodeId:root.root.nodeId,selector});
      assert.ok(node.nodeId);
      await cdp.send("DOM.setFileInputFiles",{nodeId:node.nodeId,files:[filename]});
      await evalJS("document.getElementById("+JSON.stringify(button)+").click();true");
      await waitFor(()=>evalJS("!document.getElementById("+JSON.stringify(button)+").disabled"),"project local file read");
    };
    await projectFile("#component-file",cropCashPath,"read-component");
    assert.match(await evalJS("document.getElementById('editor-warning').textContent"),/substituído/);
    await evalJS("document.getElementById('component-form').requestSubmit();true");
    assert.equal(await evalJS("document.querySelectorAll('#components tr').length"),4);
    assert.match(await evalJS("document.getElementById('report-cards').textContent"),/614\.000,00/);
    const refPath=path.join(dir,"synthetic-conab.csv");
    await fs.writeFile(refPath,"fonte,produto,safra,uf,produtividade,levantamento,data_publicacao\nconab,soja,2025/26,MG,3600.5,12,2026-09-01\n");
    await projectFile("#reference-file",refPath,"open-reference");
    assert.match(await evalJS("document.getElementById('reference-rows').textContent"),/3\.600,5/);
    await evalJS("document.getElementById('save-project').click();true");
    const projectPath=path.join(downloads,"agrofinbr-projeto.json");
    const savedProject=await waitFor(async()=>{try{return await fs.readFile(projectPath,"utf8");}catch(e){return null;}},"project JSON download");
    assert.equal(JSON.parse(savedProject)[2].length,1);
    assert.equal(JSON.parse(savedProject)[0],"agrofinbr-project-v2");
    assert.equal(JSON.parse(savedProject)[1][0][5].find(x=>x[0]==="credito_1")[3],"92000.00");
    const projectPython=spawnSync("python",["-m","agrofinbr","project-report",projectPath],{encoding:"utf8",env:{...process.env,PYTHONPATH:path.resolve(__dirname,"../src")},timeout:15000});
    assert.equal(projectPython.status,0);
    assert.equal(Number(JSON.parse(projectPython.stdout).periods[0].base.closing_cash),614000);
    await editField("#opening","200000");
    await evalJS("document.getElementById('params').requestSubmit();true");
    assert.match(await evalJS("document.getElementById('report-cards').textContent"),/714\.000,00/);
    await projectFile("#project-file",projectPath,"open-project");
    assert.match(await evalJS("document.getElementById('report-cards').textContent"),/614\.000,00/);
    await editField("#period-select","2027-01");
    await evalJS("document.getElementById('period-select').dispatchEvent(new Event('change',{bubbles:true}));true");
    assert.match(await evalJS("document.getElementById('report-cards').textContent"),/200\.000,00/);
    assert.equal(await evalJS("document.querySelectorAll('#compare-periods tr').length"),2);
    const badProjectPath=path.join(dir,"synthetic-invalid-project.json");
    await fs.writeFile(badProjectPath,"[null,null,null]");
    await projectFile("#project-file",badProjectPath,"open-project");
    assert.match(await evalJS("document.getElementById('report-cards').textContent"),/200\.000,00/);

    await editField("#period-select","2026-01");
    await evalJS("document.getElementById('period-select').dispatchEvent(new Event('change',{bubbles:true}));true");
    assert.equal(await evalJS("document.querySelectorAll('#report-components tr').length"),4);
    await cdp.send("Emulation.setEmulatedMedia",{media:"print"});
    assert.equal(await evalJS("getComputedStyle(document.querySelector('.controls')).display"),"none");
    assert.notEqual(await evalJS("getComputedStyle(document.getElementById('report-components')).display"),"none");
    const printed=await cdp.send("Page.printToPDF",{printBackground:false,preferCSSPageSize:false});
    assert.ok(printed.data.startsWith("JVBERi0"),"printable report is not PDF");
    await cdp.send("Emulation.setEmulatedMedia",{media:"screen"});
    console.log("Chromium project workflow: confirmed idempotent import, public-reference contract, JSON save/reopen, Python report and independent periods passed.");
    // Use the actual date export from the browser loan calculator.
    await navigate(pathToFileURL(path.join(__dirname,"../docs/investimentos.html")).href);
    await waitFor(()=>evalJS("!!document.getElementById('release-date') && document.getElementById('seasonal-result').textContent.includes('144.000,00')"),"dated schedule initialization");
    await editField("#disbursement","include");
    await evalJS("document.getElementById('seasonal').requestSubmit();true");
    await evalJS("[...document.querySelectorAll('#seasonal-result button')].find(x=>x.textContent.includes('cronograma completo datado')).click();true");
    const datedPath=path.join(downloads,"agrofinbr-cronograma-datado.csv");
    const datedText=await waitFor(async()=>{try{return await fs.readFile(datedPath,"utf8");}catch(e){return null;}},"dated schedule download");
    assert.match(datedText,/2028-12,44000\.00,0\.00/);
    await navigate(pathToFileURL(path.join(__dirname,"../docs/projeto.html")).href);
    await waitFor(()=>evalJS("!!document.getElementById('debt-code') && document.querySelectorAll('#report-cards .metric').length===4"),"dated project");
    await projectFile("#debt-file",datedPath,"read-debt");
    assert.match(await evalJS("document.getElementById('debt-preview').textContent"),/44\.000,00/);
    assert.equal(await evalJS("document.getElementById('apply-debt').disabled"),false);
    await evalJS("document.getElementById('apply-debt').click();true");
    assert.match(await evalJS("document.getElementById('report-cards').textContent"),/614\.000,00/);
    await editField("#period-select","2027-01");
    await evalJS("document.getElementById('period-select').dispatchEvent(new Event('change',{bubbles:true}));true");
    assert.match(await evalJS("document.getElementById('report-cards').textContent"),/152\.000,00/);
    assert.match(await evalJS("document.getElementById('future-summary').textContent"),/44\.000,00/);
    // Fixed-rate financing can now be transferred directly to a fresh project.
    await navigate(pathToFileURL(path.join(__dirname,"../docs/investimentos.html")).href);
    await waitFor(()=>evalJS("!!document.getElementById('fixed-dated-method')"),"fixed dated financing initialization");
    await editField("#principal","24000");
    await editField("#months","24");
    await editField("#rate","1");
    await evalJS("(()=>{for(const [id,value] of [['fixed-dated-method','SAC'],['fixed-release-date','2026-07'],['fixed-disbursement','include']]){const x=document.getElementById(id);x.value=value;x.dispatchEvent(new Event('input',{bubbles:true}));}document.getElementById('financing').requestSubmit();return true;})()");
    assert.match(await evalJS("document.getElementById('financing-result').textContent"),/2028-06/);
    await evalJS("[...document.querySelectorAll('#financing-result button')].find(x=>x.textContent.includes('cronograma SAC para o projeto')).click();true");
    const fixedDatedPath=path.join(downloads,"agrofinbr-cronograma-sac.csv");
    const fixedDatedText=await waitFor(async()=>{try{return await fs.readFile(fixedDatedPath,"utf8");}catch(e){return null;}},"fixed dated financing download");
    assert.match(fixedDatedText,/2026-07,1240\.00,24000\.00/);
    assert.match(fixedDatedText,/2028-06,1010\.00,0\.00/);
    await editField("#flowsA","-30000"+"\n1500".repeat(24));
    await editField("#discount","1");
    await editField("#equity-rate","2");
    await chooseTask("Capital próprio");
    const submitFunded=()=>evalJS("document.getElementById('funded').requestSubmit();true");
    await submitFunded();
    assert.match(await evalJS("document.getElementById('funded-error').textContent"),/Mensal/);
    await editField("#period","meses");
    await submitFunded();
    assert.match(await evalJS("document.getElementById('funded-result').innerText"),/913,93/);
    await evalJS("document.querySelector('#funded-result button').click();true");
    const fundedPath=path.join(downloads,"agrofinbr-capital-proprio.csv");
    const fundedText=await waitFor(async()=>{try{return await fs.readFile(fundedPath,"utf8");}catch(e){return null;}},"equity comparison download");
    assert.match(fundedText,/SAC;0;2026-07;-30000;24000;0;-6000;-6000/);
    assert.match(fundedText,/SAC;24;2028-06;1500;0;1010;490;3000/);
    await editField("#fixed-disbursement","exclude");
    assert.equal(await evalJS("document.querySelector('#funded-result').childElementCount"),0);
    await submitFunded();
    assert.match(await evalJS("document.getElementById('funded-error').textContent"),/nova entrada/);
    await editField("#fixed-disbursement","include");
    await submitFunded();
    await evalJS("document.getElementById('investment').reset();true");
    assert.equal(await evalJS("document.querySelector('#funded-result').childElementCount"),0);
    await editField("#period","meses");
    await editField("#flowsA","-30000\n-3000\n-2000\n0\n0\n0\n10000\n0\n0\n0\n0\n0\n30000");
    await editField("#funding-source","seasonal");
    await editField("#seasonal-principal","24000");
    await editField("#seasonal-rate","10.25");
    await editField("#seasonal-first","6");
    await editField("#seasonal-interval","6");
    await editField("#seasonal-count","2");
    await editField("#release-date","2026-07");
    await editField("#disbursement","include");
    await submitFunded();
    assert.match(await evalJS("document.querySelector('#funded-result').innerText"),/8\.200,00 em 12\/2026/);
    await editField("#seasonal-grace","monthly");
    assert.equal(await evalJS("document.querySelector('#funded-result').childElementCount"),0);
    await submitFunded();
    assert.match(await evalJS("document.querySelector('#funded-result').innerText"),/mensais na carência/);
    await editField("#seasonal-count","3");
    await submitFunded();
    assert.match(await evalJS("document.querySelector('#funded-error').innerText"),/todas as parcelas/);
    assert.equal(await evalJS("document.querySelectorAll('#funded-result button').length"),0);
    await editField("#principal","25000");
    assert.equal(await evalJS("document.getElementById('financing-result').querySelectorAll('button').length"),0);
    await navigate(pathToFileURL(path.join(__dirname,"../docs/projeto.html")).href);
    await waitFor(()=>evalJS("!!document.getElementById('debt-code') && document.querySelectorAll('#report-cards .metric').length===4"),"fixed dated project");
    await projectFile("#debt-file",fixedDatedPath,"read-debt");
    assert.match(await evalJS("document.getElementById('debt-preview').textContent"),/6\.210,00/);
    assert.equal(await evalJS("document.getElementById('apply-debt').disabled"),false);
    await evalJS("document.getElementById('apply-debt').click();true");
    await editField("#period-select","2027-01");
    await evalJS("document.getElementById('period-select').dispatchEvent(new Event('change',{bubbles:true}));true");
    assert.match(await evalJS("document.getElementById('report-cards').textContent"),/186\.500,00/);
    assert.match(await evalJS("document.getElementById('future-summary').textContent"),/6\.210,00/);
    console.log("Chromium fixed financing -> dated project: explicit method, export, stale result removal and future debt passed.");
    await navigate(pathToFileURL(path.join(__dirname,"../docs/decisoes.html")).href);
    await waitFor(()=>evalJS("!!document.getElementById('feed-results') && document.querySelectorAll('#feed-results .metric').length===8"),"decision initial results");
    assert.match(await evalJS("document.getElementById('feed-results').textContent"),/48\.750,00/);
    await editField("#ins-covered","no");
    await evalJS("document.getElementById('ins-form').requestSubmit();true");
    assert.match(await evalJS("document.getElementById('ins-results').textContent"),/220\.000,00/);
    await editField("#animal-days","6000");
    assert.equal(await evalJS("document.getElementById('feed-results').textContent"),"");
    await evalJS("document.getElementById('feed-form').requestSubmit();true");
    assert.match(await evalJS("document.getElementById('feed-results').textContent"),/97\.500,00/);
    console.log("Chromium dated schedule and decision workflows passed.");
    await navigate(pathToFileURL(path.join(__dirname,"../docs/painel.html")).href);
    await evalJS("document.querySelector('#regional-tools summary').click();true");
    await waitFor(()=>evalJS("!!document.getElementById('value-section') && !document.getElementById('value-section').hidden"),"regional economic comparator");
    await editField("#farm-production-value","900000");
    await editField("#farm-denominator","600");
    await evalJS("document.getElementById('value-form').requestSubmit();true");
    assert.equal(await evalJS("document.querySelectorAll('#value-results .metric').length"),4);
    assert.match(await evalJS("document.getElementById('value-results').textContent"),/1\.500,00/);
    const switchValueUnit=answer=>evalJS("(()=>{window.confirm=()=>"+answer+";const s=document.querySelector('#value-metric');s.selectedIndex=1;s.dispatchEvent(new Event('input',{bubbles:true}));s.dispatchEvent(new Event('change'));return s.selectedIndex})()");
    assert.equal(await switchValueUnit(false),0);
    assert.equal(await evalJS("document.querySelector('#farm-denominator').value"),"600");
    assert.equal(await evalJS("document.querySelectorAll('#value-results .metric').length"),4);
    assert.equal(await switchValueUnit(true),1);
    assert.equal(await evalJS("document.querySelector('#farm-denominator').value"),"");
    assert.equal(await evalJS("document.querySelector('#farm-production-value').value"),"900000");
    await editField("#farm-denominator","500");
    assert.equal(await evalJS("document.getElementById('value-results').textContent"),"");
    await evalJS("window.confirm=()=>false;true");
    await editField("#product","milk");
    await evalJS("document.getElementById('product').dispatchEvent(new Event('change'));true");
    assert.equal(await evalJS("document.querySelector('#product').value"),"soybean");
    assert.equal(await evalJS("document.querySelector('#farm-denominator').value"),"500");
    await evalJS("window.confirm=()=>true;true");
    await editField("#product","milk");
    await evalJS("document.getElementById('product').dispatchEvent(new Event('change',{bubbles:true}));true");
    assert.match(await evalJS("document.getElementById('denominator-label').textContent"),/litros/);
    assert.equal(await evalJS("document.getElementById('farm-denominator').value"),"");
    await editField("#product","cattle");
    await evalJS("document.getElementById('product').dispatchEvent(new Event('change',{bubbles:true}));true");
    assert.equal(await evalJS("document.getElementById('value-section').hidden"),true);
    console.log("Chromium regional value comparison: selected source, units and stale-result invalidation passed.");
    // Continuity: interact with real controls and ensure stale results cannot print.
    await navigate(pathToFileURL(path.join(__dirname,"../docs/continuidade.html")).href);
    await waitFor(()=>evalJS("document.querySelectorAll('#succ-metrics .metric').length===6 && document.querySelectorAll('#port-metrics .metric').length===9"),"continuity initialization");
    assert.match(await evalJS("document.getElementById('succ-metrics').textContent"),/445\.000,00/);
    await editField("#liquid","200000,00");
    assert.equal(await evalJS("document.getElementById('succ-metrics').textContent"),"");
    assert.equal(await evalJS("document.getElementById('succ-print').disabled"),true);
    await evalJS("document.getElementById('succ-form').requestSubmit();true");
    // Equity rises 100,000, cash settlement rises 50,000, available cash rises 100,000.
    assert.match(await evalJS("document.getElementById('succ-metrics').textContent"),/395\.000,00/);
    await editField("#due","300000");
    await evalJS("document.getElementById('succ-form').requestSubmit();true");
    assert.match(await evalJS("document.getElementById('succ-status').textContent"),/passivo total/);
    assert.equal(await evalJS("document.getElementById('succ-print').disabled"),true);
    await editField("#due","100000");
    await evalJS("document.getElementById('add-share').click();true");
    assert.equal(await evalJS("document.getElementById('shares').children.length"),3);
    await evalJS("document.getElementById('remove-share').click();document.getElementById('succ-form').requestSubmit();true");
    assert.equal(await evalJS("document.querySelectorAll('#succ-table tbody tr').length"),2);
    await chooseTask("Risco conjunto");
    await evalJS("document.getElementById('add-activity').click();true");
    assert.equal(await evalJS("document.getElementById('activities').children.length"),3);
    assert.equal(await evalJS("document.getElementById('port-print').disabled"),true);
    await evalJS("document.getElementById('port-form').requestSubmit();true");
    assert.equal(await evalJS("document.querySelectorAll('#port-table tbody tr').length"),3);
    await evalJS("document.getElementById('remove-activity').click();true");
    await editField("#samples","99");
    await evalJS("document.getElementById('port-form').requestSubmit();true");
    assert.equal(await evalJS("document.getElementById('port-print').disabled"),true);
    await editField("#samples","1000");
    await evalJS("document.getElementById('port-form').requestSubmit();true");
    assert.equal(await evalJS("document.querySelectorAll('#port-table tbody tr').length"),2);
    // The browser exports only confirmed module inputs and rejects stale results.
    assert.equal(await evalJS("document.getElementById('save-modules').disabled"),false);
    await chooseTask("Sucessão");
    await editField("#liquid","200001");
    assert.equal(await evalJS("document.getElementById('save-modules').disabled"),true);
    await evalJS("document.getElementById('succ-form').requestSubmit();true");
    await evalJS("document.getElementById('save-modules').click();true");
    const modulesPath=path.join(downloads,"agrofinbr-modulos.json");
    const exportedModules=await waitFor(async()=>{try{return JSON.parse(await fs.readFile(modulesPath,"utf8"));}catch(e){return null;}},"confirmed module download");
    assert.equal(exportedModules[0],"agrofinbr-modules-v1");
    assert.equal(exportedModules[2][0],"1000");
    assert.equal(exportedModules[3][0][0],"200001");
    const moduleValidation=spawnSync("python",["-c","from agrofinbr import read_modules; import sys; read_modules(sys.argv[1])",modulesPath],{cwd:path.join(__dirname,".."),env:{...process.env,PYTHONPATH:path.join(__dirname,"../src")},encoding:"utf8"});
    assert.equal(moduleValidation.status,0,moduleValidation.stderr);
    // Verify the selected print section includes premises and results, and can produce a PDF.
    await cdp.send("Emulation.setEmulatedMedia",{media:"print"});
    await evalJS("document.body.dataset.print='succ';true");
    assert.equal(await evalJS("getComputedStyle(document.getElementById('portfolio')).display"),"none");
    assert.notEqual(await evalJS("getComputedStyle(document.getElementById('patrimony')).display"),"none");
    assert.notEqual(await evalJS("getComputedStyle(document.getElementById('succ-metrics')).display"),"none");
    const continuityPrinted=await cdp.send("Page.printToPDF",{printBackground:false});
    assert.ok(continuityPrinted.data.startsWith("JVBERi0"),"continuity printable report is not PDF");
    await evalJS("delete document.body.dataset.print;true");
    await cdp.send("Emulation.setEmulatedMedia",{media:"screen"});
    console.log("Chromium continuity and portfolio: comma-decimal input, invalidation, limits, activity editing, reconciliation and print passed.");
    // Compare the two fictional projects and save a compatible study without Python.
    await navigate(pathToFileURL(path.join(__dirname,"../docs/comparar.html")).href);
    await waitFor(()=>evalJS("!document.getElementById('save-study').disabled"),"study initial comparison");
    assert.match(await evalJS("document.getElementById('results').textContent"),/6\.000,00/);
    await editField("#baseline","1");
    await evalJS("document.getElementById('baseline').dispatchEvent(new Event('change',{bubbles:true}));true");
    assert.equal(await evalJS("document.getElementById('save-study').disabled"),true);
    await evalJS("document.getElementById('compare').click();true");
    assert.match(await evalJS("document.getElementById('results').textContent"),/referência: alternativa/);
    await evalJS("document.getElementById('save-study').click();true");
    const savedStudy=path.join(downloads,"agrofinbr-estudo.json");
    const studyData=await waitFor(async()=>{try{return JSON.parse(await fs.readFile(savedStudy,"utf8"));}catch(e){return null;}},"study download");
    assert.equal(studyData[1],"alternativa");
    const studyValidation=spawnSync("python",["-c","from agrofinbr import read_study,analyze_study; import sys; analyze_study(read_study(sys.argv[1]))",savedStudy],{cwd:path.join(__dirname,".."),env:{...process.env,PYTHONPATH:path.join(__dirname,"../src")},encoding:"utf8"});
    assert.equal(studyValidation.status,0,studyValidation.stderr);
    await evalJS("document.getElementById('add-case').click();true");
    assert.equal(await evalJS("document.getElementById('save-study').disabled"),true);
    await evalJS("document.getElementById('compare').click();true");
    assert.equal(await evalJS("document.getElementById('save-study').disabled"),true);
    await evalJS("document.getElementById('remove-case').click();document.getElementById('compare').click();true");
    assert.equal(await evalJS("document.getElementById('save-study').disabled"),false);
    await cdp.send("Emulation.setEmulatedMedia",{media:"print"});
    assert.equal(await evalJS("getComputedStyle(document.getElementById('editor')).display"),"none");
    assert.notEqual(await evalJS("getComputedStyle(document.getElementById('results')).display"),"none");
    const studyPDF=await cdp.send("Page.printToPDF",{printBackground:false});
    assert.ok(studyPDF.data.startsWith("JVBERi0"));
    await cdp.send("Emulation.setEmulatedMedia",{media:"screen"});
    await navigate(pathToFileURL(path.join(__dirname,"../docs/hedge.html")).href);
    await waitFor(()=>evalJS("!document.getElementById('results').hidden"),"hedge initial example");
    assert.match(await evalJS("document.getElementById('comparison').textContent"),/64\.400,00/);
    assert.equal(await evalJS("document.querySelectorAll('#chart polyline').length"),3);
    const hedgeAxes=await evalJS("("+visibleAxisLabels.toString()+")()");
    assert.equal(hedgeAxes.length,2,"hedge x and y axes");assertAxisLabels(hedgeAxes,"hedge");
    const legend=await evalJS("Array.from(document.querySelectorAll('#chart-legend li:not([data-reference])')).map(li=>[li.textContent.trim(),li.querySelector('line').getAttribute('stroke'),li.querySelector('line').getAttribute('stroke-dasharray')||''])");
    const curves=await evalJS("Array.from(document.querySelectorAll('#chart polyline')).map(li=>[li.getAttribute('stroke'),li.getAttribute('stroke-dasharray')||''])");
    assert.deepEqual(legend.map(x=>x[0]),["Sem hedge","Futuro","Opção"]);assert.equal(await evalJS("document.querySelector('#chart-legend [data-reference=zero] line').getAttribute('stroke-dasharray')"),"4 4");assert.deepEqual(legend.map(x=>x.slice(1)),curves);
    await editField("#actual","1000");
    assert.equal(await evalJS("document.getElementById('print').disabled"),true);
    await evalJS("document.getElementById('hedge-form').requestSubmit();true");
    assert.match(await evalJS("document.getElementById('warning').textContent"),/650/);
    await editField("#contract","CCM");
    await evalJS("document.getElementById('contract').dispatchEvent(new Event('change',{bubbles:true}));document.getElementById('hedge-form').requestSubmit();true");
    assert.match(await evalJS("document.getElementById('comparison').textContent"),/36\.960,00/);
    await navigate(pathToFileURL(path.join(__dirname,"../docs/mercado.html")).href);
    await waitFor(()=>evalJS("document.getElementById('coverage-total').textContent.includes('observações')"),"market initialized with expanded data");
    assert.match(await evalJS("document.getElementById('meta').textContent"),/Painel Commodities/);
    assert.match(await evalJS("document.getElementById('cattle-metrics').textContent"),/2026-Q2/);
    await evalJS("document.getElementById('market-type').value='conab_siagro';document.getElementById('market-type').dispatchEvent(new Event('change'));true");
    await waitFor(()=>evalJS("document.getElementById('quote').textContent.includes('329,33')"),"official market sample");
    assert.equal(await evalJS("document.getElementById('plan-price').getAttribute('href')"),"projeto.html#preco-corte-MT-conab_siagro-2026-10-02");
    assert.equal(await evalJS("document.getElementById('ratio-result').hidden"),false);
    assert.equal(await evalJS("document.getElementById('return-correlation-panel').hidden"),false);
    const initialMarketAxes=await evalJS("("+visibleAxisLabels.toString()+")()");
    assert.ok(initialMarketAxes.some(a=>a.chart==="chart")&&initialMarketAxes.some(a=>a.chart==="ratio-chart")&&initialMarketAxes.some(a=>a.chart==="cattle-chart"),"historical, ratio and cattle chart");
    assertAxisLabels(initialMarketAxes,"market initial");
    const marketLegends=await evalJS(`(()=>[["chart","price-legend"],["ratio-chart","ratio-legend"],["cattle-chart","cattle-legend"]].map(([chart,legend])=>{
      const svg=document.getElementById(chart),sample=document.querySelector("#"+legend+" line"),line=svg.querySelector("path[data-observations],polyline");
      return {description:svg.getAttribute("aria-describedby").split(" ").includes(legend),color:sample.getAttribute("stroke")===line.getAttribute("stroke"),width:sample.getAttribute("stroke-width")===line.getAttribute("stroke-width")};
    }))()`);
    assert.ok(marketLegends.every(x=>x.description&&x.color&&x.width),"Market legends must match actual plotted strokes");
    assert.equal(await evalJS("document.querySelectorAll('#return-correlation-metrics strong').length"),2);
    assert.match(await evalJS("document.getElementById('return-correlation-note').textContent"),/nominal/);
    await evalJS("document.getElementById('range').value='30';document.getElementById('range').dispatchEvent(new Event('change'));true");
    assert.equal(await evalJS("document.getElementById('return-correlation-panel').hidden"),true);
    assert.equal(await evalJS("document.querySelectorAll('#return-correlation-metrics strong').length"),0);
    await evalJS("document.getElementById('range').value='0';document.getElementById('range').dispatchEvent(new Event('change'));true");
    assert.equal(await evalJS("document.getElementById('return-correlation-panel').hidden"),false);
    assert.match(await evalJS("document.getElementById('meta').textContent"),/02\/10\/2026/);
    assert.match(await evalJS("document.getElementById('coverage').textContent"),/30 observações/);
    assert.equal(await evalJS("document.getElementById('recent-context').hidden"),false);
    assert.equal(await evalJS("document.getElementById('quote-source').hidden"),false);
    assert.match(await evalJS("document.getElementById('quote-source-link').href"),/desempenho_de_mercado40-2\.pdf$/);
    assert.equal(await evalJS("document.getElementById('offline-banner').hidden"),true);
    assert.equal(await evalJS("Number(document.querySelector('#chart path[data-observations]').getAttribute('data-observations'))"),30);
    assert.match(await evalJS("document.getElementById('ipca-status').textContent"),/389 meses/);
    await evalJS("document.getElementById('real-mode').value='real';document.getElementById('real-mode').dispatchEvent(new Event('change'));true");
    assert.match(await evalJS("document.getElementById('real-note').textContent"),/2026-11/);
    assert.match(await evalJS("document.getElementById('price-table').textContent"),/330,52/);
    assert.match(await evalJS("document.getElementById('quote').textContent"),/329,33/);
    await evalJS("document.getElementById('real-mode').value='nominal';document.getElementById('real-mode').dispatchEvent(new Event('change'));true");
    await evalJS("document.getElementById('product').value='bezerro';document.getElementById('product').dispatchEvent(new Event('change'));true");
    assert.equal(await evalJS("document.getElementById('missing').hidden"),false);
    assert.equal(await evalJS("document.getElementById('price-report').hidden"),true);
    await evalJS("document.getElementById('product').value='leite';document.getElementById('product').dispatchEvent(new Event('change'));true");
    assert.match(await evalJS("document.getElementById('quote').textContent"),/2,68/);
    assert.equal(await evalJS("Number(document.querySelector('#chart path[data-observations]').getAttribute('data-observations'))"),27);
    await evalJS("document.getElementById('market-type').value='all';document.getElementById('market-type').dispatchEvent(new Event('change'));true");
    await evalJS("document.getElementById('product').value='cafe';document.getElementById('product').dispatchEvent(new Event('change'));true");
    assert.ok(await evalJS("document.getElementById('plan-reference').hidden"));
    assert.match(await evalJS("document.getElementById('quote').textContent"),/1\.641,64/);
    assert.equal(await evalJS("Number(document.querySelector('#chart path[data-observations]').getAttribute('data-observations'))"),7537);
    assert.equal(await evalJS("document.querySelectorAll('#season-chart circle').length"),12);
    assert.match(await evalJS("document.getElementById('quote-source-link').href"),/cepea\.org\.br\/br\/indicador\/series\/cafe\.aspx\?id=23$/);
    await evalJS("document.getElementById('product').value='cafe_robusta';document.getElementById('product').dispatchEvent(new Event('change'));true");
    assert.equal(await evalJS("Number(document.querySelector('#chart path[data-observations]').getAttribute('data-observations'))"),6203);
    assert.equal(await evalJS("document.querySelectorAll('#season-chart circle').length"),12);
    assert.equal(await evalJS("document.getElementById('season-panel').hidden"),false);
    await evalJS("document.getElementById('range').value='30';document.getElementById('range').dispatchEvent(new Event('change'));true");
    assert.equal(await evalJS("document.getElementById('season-panel').hidden"),true);
    assert.equal(await evalJS("document.querySelectorAll('#season-chart circle').length"),0);
    await evalJS("document.getElementById('range').value='0';document.getElementById('range').dispatchEvent(new Event('change'));true");
    // Activity-specific entry and a selected farm structure.
    await navigate(pathToFileURL(path.join(__dirname,"../docs/mercado.html")).href+"#trigo");
    await waitFor(()=>evalJS("document.getElementById('product')?.value==='trigo'"),"market activity deep link");
    await evalJS("document.getElementById('market-type').value='conab_siagro';document.getElementById('market-type').dispatchEvent(new Event('change'));true");
    assert.match(await evalJS("document.getElementById('quote').textContent"),/82,01/);
    assert.equal(await evalJS("document.getElementById('crop-progress-link').hidden"),false);
    assert.match(await evalJS("document.getElementById('crop-progress-stage').textContent"),/98,40%/);
    assert.equal(await evalJS("document.getElementById('crop-progress-bar').value"),98.4);
    await navigate(pathToFileURL(path.join(__dirname,"../docs/projeto.html")).href+"#farm-builder");
    await waitFor(()=>evalJS("document.getElementById('farm-count')?.textContent.includes('3 componente')"),"farm builder initialized");
    await evalJS("window.confirm=()=>true;document.getElementById('farm-build').click();true");
    assert.match(await evalJS("document.getElementById('components').textContent"),/soja/);
    assert.match(await evalJS("document.getElementById('components').textContent"),/milho/);
    assert.match(await evalJS("document.getElementById('components').textContent"),/leite/);
    assert.doesNotMatch(await evalJS("document.getElementById('components').textContent"),/safra_1/);
    assert.match(await evalJS("document.getElementById('empty-components').textContent"),/sem valores informados/);
    // Market reference links carry only the nominal reference and do not apply
    // any input until the user confirms on the destination page.
    const refUrl=pathToFileURL(path.join(__dirname,"../docs/mercado.html")).href+"#boi";
    await navigate(refUrl);
    await waitFor(()=>evalJS("document.readyState==='complete' && document.getElementById('product')?.value==='boi' && !document.getElementById('reference-action')?.hidden"),"market reference link");
    const quoteLink=await evalJS("document.getElementById('reference-link').href");
    assert.match(quoteLink,/pecuaria\.html#ref=/);
    const quoted=JSON.parse(decodeURIComponent(quoteLink.split("#ref=")[1]));
    await navigate(quoteLink);
    await waitFor(()=>evalJS("document.readyState==='complete' && !document.getElementById('market-reference')?.hidden && !document.getElementById('market-reference-apply')?.disabled"),"reference confirmation");
    assert.equal(await evalJS("document.getElementById('beef-price').value"),"280");
    await evalJS("document.getElementById('market-reference-apply').click();true");
    assert.equal(Number(await evalJS("document.getElementById('beef-price').value")),Number(quoted[7]));
    assert.equal(await evalJS("document.getElementById('beef-placed').value"),"100");
    await evalJS("document.getElementById('herd-copy').click();true");
    const sale=await evalJS("document.getElementById('herd-sale-value').value");
    for(const [key,first,last] of [["sale",12,12],["buy",1,1],["cost",1,4]]){
      await editField("#herd-"+key+"-first",String(first));
      await editField("#herd-"+key+"-last",String(last));
    }
    await evalJS("document.getElementById('herd-plan').requestSubmit();true");
    const herdPath=path.join(downloads,"agrofinbr-beef.csv");
    await waitFor(async()=>{try{return (await fs.readFile(herdPath,"utf8")).includes("12;"+sale.replace(".",",")+";");}catch(e){return false;}},"cattle sale schedule");
    await editField("#beef-price","250");
    assert.equal(await evalJS("document.getElementById('herd-plan').hidden"),true);
    await navigate(pathToFileURL(path.join(__dirname,"../docs/projeto.html")).href);
    await waitFor(()=>evalJS("!!document.getElementById('trial-code')?.options.length"),"farm scenario");
    await editField("#component-code","terminacao");
    await projectFile("#component-file",herdPath,"read-component");
    await evalJS("document.getElementById('component-form').requestSubmit();true");
    await editField("#trial-code","terminacao");
    await editField("#trial-delay","1");
    await evalJS("document.getElementById('trial-form').requestSubmit();true");
    assert.match(await evalJS("document.getElementById('trial-tail').textContent"),/01\/2027/);
    const trialText=await evalJS("document.getElementById('trial-months').textContent");
    await evalJS("document.getElementById('trial-save').click();true");
    const comparisonPath=path.join(downloads,"agrofinbr-comparacao.json");
    await waitFor(async()=>{try{return JSON.parse(await fs.readFile(comparisonPath,"utf8"))[0]==="agrofinbr-comparison-v1";}catch(e){return false;}},"comparison download");
    await editField("#trial-cost","10");
    assert.equal(await evalJS("document.getElementById('trial-result').hidden"),true);
    await projectFile("#project-file",comparisonPath,"open-project");
    assert.equal(await evalJS("document.getElementById('trial-result').hidden"),false);
    assert.equal(await evalJS("document.getElementById('trial-months').textContent"),trialText);
    console.log("Chromium market to cattle to farm: dated delay, invalidation and scenario replay passed.");
    const cropLink=pathToFileURL(path.join(__dirname,"../docs/safra.html")).href+"#ref="+encodeURIComponent(JSON.stringify(["milho","MG","BRL/sc60kg","producer","weekly","conab_painel","2026-11-30","60"]));
    await navigate(cropLink);
    await waitFor(()=>evalJS("document.readyState==='complete' && !document.getElementById('market-reference-apply')?.disabled"),"crop reference confirmation");
    await evalJS("document.getElementById('unit').value='kg';document.getElementById('unit').dispatchEvent(new Event('change',{bubbles:true}));document.getElementById('market-reference-apply').click();true");
    assert.equal(Number(await evalJS("document.getElementById('price').value")),1);
    // Same-document navigation: never apply a stale or unreviewed reference.
    const fragment=(...row)=>"#ref="+encodeURIComponent(JSON.stringify(row));
    for(const [file,field,first,next,expected] of [
      ["safra","price",["milho","MG","BRL/sc60kg","producer","weekly","local","2026-11-30","60"],["milho","MG","BRL/sc60kg","producer","weekly","local","2026-11-30","90"],90],
      ["pecuaria","beef-price",["boi","MG","BRL/@","producer","weekly","local","2026-11-30","300"],["boi","MG","BRL/@","producer","weekly","local","2026-11-30","320"],320],
      ["hedge","future_entry",["boi","BGIF27","BRL/@","future_settlement","daily","b3","2026-12-04","310"],["boi","BGIF27","BRL/@","future_settlement","daily","b3","2026-12-04","340"],340]
    ]){
      await navigate(pathToFileURL(path.join(__dirname,"../docs/"+file+".html")).href);
      if(file==="safra")await evalJS("document.getElementById('unit').value='sc';document.getElementById('unit').dispatchEvent(new Event('change',{bubbles:true}));true");
      if(file==="hedge")await evalJS("document.getElementById('contract').value='BGI';document.getElementById('contract').dispatchEvent(new Event('change',{bubbles:true}));true");
      await waitFor(()=>evalJS("document.getElementById('market-reference').hidden"),file+" cleared reference");
      const before=await evalJS("document.getElementById("+JSON.stringify(field)+").value");
      await evalJS("location.hash="+JSON.stringify(fragment(...first))+";true");
      await waitFor(()=>evalJS("!document.getElementById('market-reference').hidden&&!document.getElementById('market-reference-apply').disabled"),file+" first reference");
      assert.equal(await evalJS("document.getElementById("+JSON.stringify(field)+").value"),before);
      // Change the fragment and click in the same task, including browsers
      // that dispatch popstate synchronously during the assignment.
      await evalJS("location.hash="+JSON.stringify(fragment(...next))+";document.getElementById('market-reference-apply').click();true");
      assert.equal(await evalJS("document.getElementById("+JSON.stringify(field)+").value"),before);
      await waitFor(()=>evalJS("!document.getElementById('market-reference-apply').disabled&&document.getElementById('market-reference-info').textContent.includes("+JSON.stringify(next[7]+" "+next[2])+")"),file+" updated reference");
      await evalJS("document.getElementById('market-reference-apply').click();true");
      assert.equal(Number(await evalJS("document.getElementById("+JSON.stringify(field)+").value")),expected,file+" confirmed updated price");
      await evalJS("location.hash='#ref=invalid';true");
      await waitFor(()=>evalJS("document.getElementById('market-reference-apply').disabled"),file+" invalid reference");
      await evalJS("location.hash='#other';true");
      await waitFor(()=>evalJS("document.getElementById('market-reference').hidden"),file+" removed reference");
      assert.equal(Number(await evalJS("document.getElementById("+JSON.stringify(field)+").value")),expected);
    }
    console.log("Chromium references: three calculators reject stale confirmation and refresh valid, invalid and removed fragments.");
    // Synthetic inputs only; hold a file read open deterministically.
    await navigate(pathToFileURL(path.join(__dirname,"../docs/mercado.html")).href);
    await waitFor(()=>evalJS("document.getElementById('coverage-total').textContent.includes('observações')"),"market import controls");
    const putMarketFile=async(id,name,body)=>evalJS(`(()=>{
      const input=document.getElementById(${JSON.stringify(id)}),dt=new DataTransfer();
      dt.items.add(new File([${JSON.stringify(body)}],${JSON.stringify(name)}));input.files=dt.files;input.dispatchEvent(new Event("change",{bubbles:true}));return true;
    })()`);
    const indexBefore=await evalJS("document.getElementById('ipca-status').textContent");
    await evalJS("window.originalFileText=File.prototype.text;File.prototype.text=function(){if(this.name==='held-ipca.json')return new Promise(resolve=>window.releaseHeld=resolve);return window.originalFileText.call(this);};true");
    await putMarketFile("ipca-file","held-ipca.json","ignored by controlled test reader");
    await waitFor(()=>evalJS("typeof window.releaseHeld==='function'"),"deferred IPCA read");
    assert.equal(await evalJS("['market-file','ipca-file','reset'].every(id=>document.getElementById(id).disabled)"),true);
    const heldCoverage=await evalJS("document.getElementById('coverage-total').textContent");
    await putMarketFile("market-file","blocked.csv","invalid concurrent input");
    await evalJS("document.getElementById('reset').dispatchEvent(new Event('click'));true");
    assert.equal(await evalJS("document.getElementById('coverage-total').textContent"),heldCoverage);
    assert.equal(await evalJS("document.getElementById('ipca-status').textContent"),indexBefore);
    await evalJS("window.releaseHeld(JSON.stringify(['agrofinbr-ipca-v1',[['2026-10','7000']]]));true");
    await waitFor(()=>evalJS("!document.getElementById('reset').disabled"),"IPCA import release");
    await evalJS("File.prototype.text=window.originalFileText;delete window.originalFileText;delete window.releaseHeld;true");
    const customIndex=await evalJS("document.getElementById('ipca-status').textContent");
    assert.match(customIndex,/1 meses.*2026-10/);
    await putMarketFile("ipca-file","bad-ipca.json","not JSON");
    await waitFor(()=>evalJS("!document.getElementById('reset').disabled&&document.getElementById('status').textContent.includes('índice anterior preservado')"),"reject bad IPCA");
    assert.equal(await evalJS("document.getElementById('ipca-status').textContent"),customIndex);
    const marketHeader="product;market;unit;kind;frequency;source;date;price\n";
    const badMarket=marketHeader+"boi;BGIF27;BRL/@;future_settlement;daily;local;2026-12-04;320\n";
    await putMarketFile("market-file","wrong-source.csv",badMarket);
    await waitFor(()=>evalJS("!document.getElementById('reset').disabled&&document.getElementById('status').textContent.includes('fonte B3')"),"reject mislabelled future");
    assert.equal(await evalJS("document.getElementById('coverage-total').textContent"),heldCoverage);
    const goodMarket=marketHeader+"boi;BGIF27;BRL/@;future_settlement;daily;b3;2026-12-04;320\n"+"boi;BGIG27;BRL/@;future_settlement;daily;b3;2026-12-04;325\n";
    await putMarketFile("market-file","valid-futures.csv",goodMarket);
    await waitFor(()=>evalJS("!document.getElementById('reset').disabled&&!document.getElementById('future-panel').hidden"),"valid synthetic B3 curve");
    assert.equal(await evalJS("document.querySelectorAll('#future-plots svg circle').length"),2);
    assertAxisLabels(await evalJS("("+visibleAxisLabels.toString()+")()"),"valid synthetic B3 curve");
    await evalJS("document.getElementById('reset').click();true");
    assert.equal(await evalJS("document.getElementById('ipca-status').textContent"),indexBefore);
    assert.equal(await evalJS("document.getElementById('future-panel').hidden"),true);
    const mixed=marketHeader+"chuchu;Simulado ES;BRL/kg;producer;monthly;local;2025-01-31;3\n"+
      "boi;Simulado ES;BRL/@;producer;monthly;local;2025-01-31;301\n";
    await putMarketFile("market-file","mixed.csv",mixed);
    await waitFor(()=>evalJS("!document.getElementById('reset').disabled&&document.getElementById('meta').textContent.includes('Simulado ES')"),"imported producer price selected");
    assert.equal(await evalJS("document.getElementById('product').value"),"boi");
    assert.match(await evalJS("document.getElementById('quote').textContent"),/301,00/);
    await putMarketFile("market-file","alterado.csv","municipio_ceasa;formato_incompleto");
    await waitFor(()=>evalJS("!document.getElementById('reset').disabled&&document.getElementById('status').textContent.includes('Prohort')"),"unrecognized Prohort edition");
    assert.match(await evalJS("document.getElementById('quote').textContent"),/301,00/);
    assert.equal(await evalJS("document.getElementById('ceasa-products')===null"),true);
    await putMarketFile("deral-files","pmrp.xls","0".repeat(115712));
    await waitFor(()=>evalJS("!document.getElementById('deral-files').disabled&&document.getElementById('deral-status').textContent.includes('difere')"),"reject matching XLS length with altered bytes");
    assert.match(await evalJS("document.getElementById('quote').textContent"),/301,00/);
    await evalJS("document.getElementById('reset').click();true");
    assert.equal(await evalJS("document.getElementById('deral-status').textContent"),"");
    console.log("Chromium market imports: deferred read, mutual exclusion, reset guard, rejected input preservation and valid synthetic B3 curve.");
    // Serve only the published market page and allowlisted static price archives.
    const archiveIndex=JSON.parse(await fs.readFile(path.join(__dirname,"../docs/market-data/index.json"),"utf8"));
    const allowed=new Set(["/mercado.html","/safra.html",...archiveIndex.files.map(f=>"/"+f.file)]);
    let archiveFault="tamper";
    const faultPath="/"+archiveIndex.files[0].file;
    const server=require("node:http").createServer(async(req,res)=>{
      if(req.method!=="GET"||!allowed.has(req.url)){res.writeHead(404);res.end();return;}
      try{
        let body=await fs.readFile(path.join(__dirname,"../docs",req.url.slice(1)));
        if(req.url===faultPath&&archiveFault==="tamper"){
          const bundle=JSON.parse(body.toString("utf8")),point=bundle[1][0][6][1];
          point[1]=point[1]==="0.01"?"0.02":"0.01"; // preserve count, dates and latest
          body=Buffer.from(JSON.stringify(bundle)+"\n");
        }else if(req.url===faultPath&&archiveFault==="oversize"){
          res.writeHead(200,{"Content-Type":"application/json","Cache-Control":"no-store","Connection":"close"});
          res.write(Buffer.alloc(2097152,32));res.end(" ");return;
        }
        res.writeHead(200,{"Content-Type":req.url.endsWith(".json")?"application/json":"text/html; charset=utf-8","Cache-Control":"no-store","Connection":"close"});res.end(body);
      }catch(e){if(!res.headersSent)res.writeHead(500);res.end();}
    });
    await new Promise(resolve=>server.listen(0,"127.0.0.1",resolve));
    try{
      const base="http://127.0.0.1:"+server.address().port+"/mercado.html";
      await navigate(base+"#boi");
      for(const fault of ["tamper","oversize"]){
        await waitFor(()=>evalJS("document.getElementById('archive-status').textContent.includes('conferir a integridade')"),"reject "+fault+" archive");
        assert.equal(await evalJS("Array.from(document.getElementById('series').options).some(o=>JSON.parse(o.value)[5]==='cepea')"),false,"failed archive must not partially publish");
        archiveFault=fault==="tamper"?"oversize":null;
        await evalJS("document.getElementById('reset').click();true");
      }
      await waitFor(()=>evalJS("document.getElementById('archive-status').textContent.includes('integral carregado')"),"verified archive recovery");
      console.log("Chromium archive integrity: modified interior observation and oversized streamed response rejected; verified data recovered.");
      const changeMarketSelect=(id,value)=>evalJS("(()=>{const e=document.getElementById("+JSON.stringify(id)+");e.value="+JSON.stringify(value)+";e.dispatchEvent(new Event('change',{bubbles:true}));return e.value;})()");
      await changeMarketSelect("market-type","cepea");
      await changeMarketSelect("market-level","wholesale");
      await changeMarketSelect("product","frango_resfriado");
      await waitFor(()=>evalJS("document.getElementById('archive-status').textContent.includes('integral carregado')"),"load wholesale CEPEA archive directly under level filter");
      const visibleKeys=await evalJS("Array.from(document.getElementById('series').options,o=>JSON.parse(o.value))");
      assert.ok(visibleKeys.length>0&&visibleKeys.every(key=>key[3]==="wholesale"&&key[5]==="cepea"));
      assert.match(await evalJS("document.getElementById('series').selectedOptions[0].text"),/Atacado/);
      const selectedKey=await evalJS("JSON.parse(document.getElementById('series').value)");
      const bundle=archiveIndex.files.find(f=>f.series.some(s=>JSON.stringify(s.key)===JSON.stringify(selectedKey)));
      const sourceJSON=JSON.parse(await fs.readFile(path.join(__dirname,"../docs",bundle.file),"utf8"));
      const sourcePoints=sourceJSON[1].find(row=>JSON.stringify(row.slice(0,6))===JSON.stringify(selectedKey))[6];
      await changeMarketSelect("range","90");
      await changeMarketSelect("real-mode","real");
      assert.equal(await evalJS("document.getElementById('real-mode').value"),"real");
      assert.ok(await evalJS("document.querySelectorAll('#price-table tbody tr').length")<sourcePoints.length);
      await evalJS("document.getElementById('export-history').click();true");
      const nominalPath=path.join(downloads,"agrofinbr-historico-nominal.csv");
      const csv=await waitFor(async()=>{try{return await fs.readFile(nominalPath,"utf8");}catch{return null;}},"nominal CSV download");
      const expectedRows=sourcePoints.map(([date,price])=>[...selectedKey,date,Number(price)].join(";"));
      assert.equal(csv,"\uFEFFproduct;market;unit;kind;frequency;source;date;price\r\n"+expectedRows.join("\r\n")+"\r\n");
      await changeMarketSelect("market-level","retail");
      assert.ok(await evalJS("document.getElementById('export-history').disabled&&document.getElementById('series').disabled&&!document.getElementById('missing').hidden"));
      await changeMarketSelect("market-level","all");
      await changeMarketSelect("market-type","all");
      await changeMarketSelect("real-mode","nominal");
      await changeMarketSelect("range","0");
      await changeMarketSelect("product","boi");
      console.log("Commercial level and origin filters, complete nominal download in real mode and empty selection passed.");
      for(const [product,n,quote] of [["boi",7309,"397,45"],["milho",5567,"66,36"],["bezerro",6676,"3.690,13"]]){
        await navigate(base+"#"+product);
        await waitFor(()=>evalJS("document.getElementById('archive-status').textContent.includes('integral carregado') && document.getElementById('product').value==="+JSON.stringify(product)),"full archive "+product);
        assert.ok((await evalJS("document.getElementById('quote').textContent")).includes(quote));
        assert.equal(await evalJS("Number(document.querySelector('#chart path[data-observations]').getAttribute('data-observations'))"),n);
        assert.equal(await evalJS("document.querySelectorAll('#season-chart circle').length"),12);
      }
      // Exercise every catalog option in the same session, including the
      // entire published archive and products without observed prices.
      const products=await evalJS("Array.from(document.getElementById('product').options,o=>o.value)");
      assert.equal(products.length,63);
      const indexed=new Set(archiveIndex.files.map(f=>f.product));
      // Build expected chart counts and last quotes from source rows and
      // the verified archive index, independent of the rendered DOM.
      const sourcePage=await fs.readFile(path.join(__dirname,"../docs/mercado.html"),"utf8");
      const model={module:{exports:{}},TextEncoder};
      require("node:vm").runInNewContext(sourcePage.match(/<script>([\s\S]*?)<\/script>/)[1],model);
      const expectedSeries=new Map();
      for(const bundle of ["SNAPSHOT","SUPPLEMENTAL","CEPEA_HISTORY"]){
        for(const row of model.module.exports[bundle][1]){
          const key=JSON.stringify(row.slice(0,6)),points=row[6];
          const latest=points.reduce((a,b)=>a[0]>b[0]?a:b);
          assert.ok(!expectedSeries.has(key),"duplicate embedded series "+key);
          expectedSeries.set(key,{product:row[0],unit:row[2],count:points.length,latest:Number(latest[1]),date:latest[0]});
        }
      }
      for(const file of archiveIndex.files)for(const s of file.series){
        const key=JSON.stringify(s.key);
        assert.ok(!expectedSeries.has(key),"duplicate archived series "+key);
        expectedSeries.set(key,{product:s.key[0],unit:s.key[2],count:s.count,latest:Number(s.latest),date:s.last});
      }
      assert.equal(expectedSeries.size,417);
      let auditedSeries=0;
      let available=0,missing=0,seasonal=0;
      for(const product of products){
        await evalJS("document.getElementById('market-type').value='all';document.getElementById('product').value="+JSON.stringify(product)+";document.getElementById('product').dispatchEvent(new Event('change'));true");
        if(indexed.has(product))await waitFor(()=>evalJS("document.getElementById('archive-status').textContent.includes('integral carregado')"),"all catalog archive "+product);
        const audit=await evalJS("(()=>{const g=id=>document.getElementById(id);return {missing:!g('missing').hidden,price:!g('price-report').hidden,season:!g('season-panel').hidden,dots:g('season-chart').querySelectorAll('circle').length,emptyCards:[...document.querySelectorAll('.metric strong')].filter(e=>e.getClientRects().length&&['','—','Não disponível'].includes(e.textContent.trim())).length,emptyOverview:g('overview').textContent.includes('Sem observação disponível'),future:g('future-panel').hidden,ratio:g('relacoes').hidden,ratioResult:g('ratio-result').hidden,cycle:g('cycle-panel').hidden,cycleBlocks:['cycle-model-panel','cycle-evidence-panel','cycle-watch-panel','recent-context','crop-progress-link','cycle-cattle'].some(id=>!g(id).hidden)}})()");
        assert.notEqual(audit.missing,audit.price,product+" price presence");
        assert.equal(audit.emptyCards,0,product+" empty visible metric");assert.equal(audit.emptyOverview,false,product+" empty overview row");assert.equal(audit.future,true,product+" empty B3 card");
        assert.equal(audit.ratio,audit.ratioResult,product+" ratio visibility");assert.equal(audit.cycle,!audit.cycleBlocks,product+" cycle visibility");
        if(audit.season){assert.equal(audit.dots,12,product+" seasonality");seasonal++;}else assert.equal(audit.dots,0,product+" stale seasonal chart");
        if(audit.price)available++;else missing++;
        // Check the full series selector, not only the automatically chosen
        // default. Each actual SVG must represent every source observation.
        const seriesKeys=await evalJS("Array.from(document.getElementById('series').options,o=>o.value)");
        const expectedKeys=[...expectedSeries].filter(([,s])=>s.product===product).map(([key])=>key);
        assert.deepEqual(seriesKeys.slice().sort(),expectedKeys.sort(),product+" series coverage");
        for(const key of seriesKeys){
          const expected=expectedSeries.get(key);
          const actual=await evalJS(`(()=>{
            const g=id=>document.getElementById(id);
            g('series').value=${JSON.stringify(key)};g('series').dispatchEvent(new Event('change'));
            return {price:g('quote').textContent,meta:g('meta').textContent,hidden:g('price-report').hidden,counts:[...g('chart').querySelectorAll('path[data-observations]')].map(p=>Number(p.getAttribute('data-observations'))),season:g('season-panel').hidden,dots:g('season-chart').querySelectorAll('circle').length,empty:[...g('metrics').querySelectorAll('strong'),...g('price-profile-metrics').querySelectorAll('strong')].some(e=>['','—','Não disponível'].includes(e.textContent.trim())),profileHidden:g('price-profile-panel').hidden,profileCount:g('price-profile-metrics').querySelectorAll('strong').length,profileNote:g('price-profile-note').textContent,axes:(${visibleAxisLabels.toString()})()};
          })()`);
          assert.equal(actual.hidden,false,key+" missing price report");
          assertAxisLabels(actual.axes,key);
          assert.ok(actual.axes.some(a=>a.chart==="chart"),key+" missing history axis");
          if(!actual.season)assert.ok(actual.axes.some(a=>a.chart==="season-chart"),key+" missing seasonality axis");
          assert.deepEqual(actual.counts,[expected.count,expected.count],key+" full historical chart");
          const quote=expected.latest.toLocaleString("pt-BR",{minimumFractionDigits:2,maximumFractionDigits:2})+" "+expected.unit;
          assert.equal(actual.price,quote,key+" quoted price and unit");
          assert.ok(actual.meta.includes(expected.date.split("-").reverse().join("/")),key+" quoted date");
          assert.equal(actual.dots,actual.season?0:12,key+" seasonal chart");
          assert.equal(actual.empty,false,key+" empty metric");
          assert.equal(actual.profileHidden,expected.count<2,key+" price profile visibility");
          if(expected.count<2)assert.equal(actual.profileCount,0,key+" stale profile");
          else{
            assert.ok(actual.profileCount>=6&&actual.profileCount<=8,key+" price profile cards");
            assert.ok(actual.profileNote.includes(expected.date.split("-").reverse().join("/")),key+" profile date");
          }
          auditedSeries++;
        }
      }
      assert.equal(available,34);assert.equal(missing,29);
      assert.equal(auditedSeries,expectedSeries.size);
      console.log("Chromium chart audit: "+auditedSeries+" series, full point counts, nominal quotes, units, dates and seasonal visibility passed.");
      console.log("Chromium catalog audit: "+products.length+" products; "+available+" with price data, "+missing+" without, "+seasonal+" default series with seasonal chart; no empty cards.");
      console.log("Chromium full official archives, source provenance and seasonality passed.");
      await changeMarketSelect("product","boi");
      const deferred=archiveIndex.files.filter(f=>f.product==="boi").flatMap(f=>f.series).find(s=>s.key[1]==="SP a prazo"&&s.key[2]==="BRL/@");
      assert.ok(deferred);
      await changeMarketSelect("series",JSON.stringify(deferred.key));
      assert.ok(await evalJS("!document.getElementById('price-report').hidden&&document.getElementById('reference-action').hidden"),"deferred quote stays visible in Mercado only");
      await changeMarketSelect("product","arroz");
      const grades=archiveIndex.files.filter(f=>f.product==="arroz").flatMap(f=>f.series).filter(s=>s.key[1].includes("%"));
      assert.equal(grades.length,4);
      for(const {key} of grades){
        await changeMarketSelect("series",JSON.stringify(key));
        assert.equal(await evalJS("!document.getElementById('reference-action').hidden"),key[2]==="BRL/sc50kg");
      }
      const rice=grades.find(s=>s.key[1]==="RS 58% inteiros"&&s.key[2]==="BRL/sc50kg");
      await changeMarketSelect("series",JSON.stringify(rice.key));
      const destination=await evalJS("document.getElementById('reference-link').href");
      assert.equal(new URL(destination).pathname,"/safra.html");
      await navigate(destination);
      await changeMarketSelect("unit","sc");
      assert.match(await evalJS("document.getElementById('market-reference-info').textContent"),/RS 58% inteiros/);
      assert.match(await evalJS("document.getElementById('market-reference-preview').textContent"),/97,224000 por saca de 60 kg/);
      const priceBefore=await evalJS("document.getElementById('price').value");
      await changeMarketSelect("unit","kg");
      assert.match(await evalJS("document.getElementById('market-reference-preview').textContent"),/1,620400 por kg/);
      assert.equal(await evalJS("document.getElementById('price').value"),priceBefore);
      await evalJS("document.getElementById('market-reference-apply').click();true");
      assert.equal(Number(await evalJS("document.getElementById('price').value")),1.6204);
      const returnURL=await evalJS("document.getElementById('market-reference-back').href");
      assert.equal(returnURL,base+"#arroz");
      await navigate(returnURL);
      await waitFor(()=>evalJS("document.getElementById('product')?.value==='arroz'"),"return to rice in Mercado");
      console.log("Chromium verified rice grades, BRL/USD eligibility and explicit unit confirmation in Safra.");
    } finally {
      // Chromium can retain speculative/keep-alive sockets after the last
      // archive request. The local test server is disposable: stop accepting
      // connections first, then close all remaining HTTP connections.
      // Do not wait indefinitely for the browser to close its pool.
      await new Promise((resolve, reject) => {
        const timer = setTimeout(() => reject(new Error("Market test server shutdown timeout")), 5000);
        server.close(error => {
          clearTimeout(timer);
          if (error) reject(error); else resolve();
        });
        server.closeAllConnections();
      });
    }
    console.log("Chromium market test server closed; starting responsive layout checks.");
    // Check real CSS bar geometry against independently parsed displayed values.
    // Default fixtures and zero/invalid states only; never use private data.
    const barSnapshot=async(root,scaleId)=>evalJS(`(()=>{
      const root=document.querySelector(${JSON.stringify(root)}),note=document.getElementById(${JSON.stringify(scaleId)});
      if(!root||!note)return null;
      return {description:root.getAttribute("aria-describedby"),scale:note.textContent,rows:[...root.querySelectorAll(".track")].map(track=>{
        const bar=track.querySelector(".bar"),label=track.nextElementSibling;
        return {value:label.textContent,width:parseFloat(bar.style.width),left:parseFloat(bar.style.left||"0"),loss:bar.classList.contains("loss"),zero:!!track.querySelector(".zero"),color:getComputedStyle(bar).backgroundColor};
      })};
    })()`);
    const brl=s=>Number(s.replace(/\u2212/g,"-").replace(/[^0-9.,-]/g,"").replace(/\./g,"").replace(",","."));
    const assertBarGeometry=(snapshot,diverging,rows,scaleId)=>{
      assert.ok(snapshot&&snapshot.description.split(" ").includes(scaleId),"bar chart accessible scale");
      assert.equal(snapshot.rows.length,rows);
      const values=snapshot.rows.map(row=>brl(row.value)),max=Math.max(1,...values.map(Math.abs));
      assert.ok(values.every(Number.isFinite));
      const scaleAmounts=(snapshot.scale.match(/(?:[-\u2212]\s*R\$\s*|R\$\s*[-\u2212]?\s*)[0-9]+(?:\.[0-9]{3})*,[0-9]{2}/g)||[]).map(brl);
      assert.equal(scaleAmounts.length,2,"scale displays min and max BRL bounds: "+snapshot.scale);
      assert.ok(scaleAmounts.every(Number.isFinite),"scale bounds are finite");
      const expectedMin=diverging?-max:0;
      assert.ok(Math.abs(scaleAmounts[0]-expectedMin)<=.01,"scale minimum matches data: "+scaleAmounts[0]+" vs "+expectedMin);
      assert.ok(Math.abs(scaleAmounts[1]-max)<=.01,"scale maximum matches data: "+scaleAmounts[1]+" vs "+max);
      const close=(a,b)=>assert.ok(Math.abs(a-b)<=Math.max(.001,2/max),"bar geometry mismatch: "+a+" vs "+b);
      snapshot.rows.forEach((row,index)=>{
        const value=values[index],width=Math.abs(value)/max*(diverging?50:100);
        close(row.width,width);close(row.left,diverging?(value<0?50-width:50):0);
        assert.equal(row.zero,diverging);
        assert.equal(row.loss,value<0);
      });
    };
    const openPage=async file=>{await navigate("about:blank");await navigate(pathToFileURL(path.join(__dirname,"../docs",file)).href);};
    await openPage("index.html");
    await waitFor(()=>evalJS("!document.getElementById('budget-comparison').hidden"),"budget bars");
    assertBarGeometry(await barSnapshot("#chart","chart-scale"),true,6,"chart-scale");
    await editField("#quantity","0");await editField("#fixed","0");
    assertBarGeometry(await barSnapshot("#chart","chart-scale"),true,6,"chart-scale");
    assert.ok(await evalJS("document.getElementById('chart-scale').textContent.includes('Todos os resultados são zero')&&document.querySelectorAll('#metrics .metric').length===3&&!document.getElementById('budget-metrics-note').hidden"));
    await editField("#quantity","-1");
    assert.ok(await evalJS("document.getElementById('budget-comparison').hidden&&document.getElementById('chart-scale').textContent===''"));
    await openPage("investimentos.html");
    await waitFor(()=>evalJS("!!document.getElementById('investment-chart')"),"investment bars");
    assertBarGeometry(await barSnapshot("#investment-chart","investment-chart-scale"),true,2,"investment-chart-scale");
    await editField("#discount","10");
    assert.ok(await evalJS("!document.getElementById('investment-chart')"),"stale investment chart must disappear");
    await evalJS("document.getElementById('investment').requestSubmit();true");
    assertBarGeometry(await barSnapshot("#investment-chart","investment-chart-scale"),true,2,"investment-chart-scale");
    await editField("#flowsA","-100\n120\n-180\n200");
    await editField("#flowsB","-100\n120\n-180\n10");
    await editField("#discount","0");
    await evalJS("document.getElementById('investment').requestSubmit();true");
    const recoveryText=await evalJS("document.getElementById('investment-result').innerText");
    assert.match(recoveryText,/2,8 anos/);
    assert.match(recoveryText,/termina com saldo negativo/);
    assert.match(recoveryText,/Déficit máximo de caixa/);
    assert.match(recoveryText,/160,00/);
    await openPage("liquidez.html");
    await waitFor(()=>evalJS("!document.getElementById('cash-chart-panel').hidden"),"cash bars");
    assertBarGeometry(await barSnapshot("#chart","cash-chart-scale"),true,24,"cash-chart-scale");
    await editField("#opening","0");
    assert.ok(await evalJS("document.getElementById('cash-chart-panel').hidden&&document.getElementById('cash-chart-scale').textContent===''"));
    await evalJS("document.getElementById('budget').requestSubmit();true");
    assertBarGeometry(await barSnapshot("#chart","cash-chart-scale"),true,24,"cash-chart-scale");
    await openPage("maquinas.html");
    await chooseTask("Comprar ou contratar");
    await waitFor(()=>evalJS("!document.getElementById('machine-chart-panel').hidden"),"machine bars");
    assertBarGeometry(await barSnapshot("#cost-chart","machine-chart-scale"),false,2,"machine-chart-scale");
    await editField("#residual_value","400000");
    assert.ok(await evalJS("document.getElementById('machine-chart-panel').hidden&&document.getElementById('machine-chart-scale').textContent===''"));
    await evalJS("document.getElementById('machine-form').reset();true");
    await waitFor(()=>evalJS("!document.getElementById('machine-chart-panel').hidden"),"machine chart reset");
    assertBarGeometry(await barSnapshot("#cost-chart","machine-chart-scale"),false,2,"machine-chart-scale");
    console.log("CSS bar chart audit: budget, investment, cash and machinery scale, direction, geometry, zero and stale states passed.");
    await openPage("index.html");
    const questions=await evalJS("Array.from(document.querySelectorAll('.task-link'),a=>[a.innerText.split('?')[0].trim(),a.getAttribute('href')])");
    assert.equal(questions.length,8);
    for(const [query,target] of [...questions,["Quanto preciso financiar?","liquidez.html"]]){
      await editField("#find",query);
      const matches=await evalJS("Array.from(document.querySelectorAll('#found a'),a=>a.getAttribute('href'))");
      assert.ok(matches.includes(target),"Missing search result for "+query);
    }
    await editField("#find","credito");
    assert.ok(await evalJS("!!document.querySelector('#found a[href*=investimentos]')"));
    await openPage("safra.html");
    await evalJS("document.getElementById('suggest-cash').click();true");
    await editField("#start-cash","3000");
    await editField("#keep-cash","1000");
    const submitSeason=()=>evalJS("document.getElementById('crop-cash-form').requestSubmit();document.getElementById('season-verdict').textContent");
    assert.match(await submitSeason(),/497[.]000,00/);
    assert.ok(await evalJS("document.getElementById('save-season').disabled"));
    await evalJS("document.getElementById('with-loan').click();true");
    for(const [key,val] of [["crop-start","2026-07"],["loan-value","350000"],["loan-rate","12"],["loan-month","12"]])
      await editField("#"+key,val);
    assert.match(await submitSeason(),/147[.]000,00.*361[.]000,00/);
    assert.ok(await evalJS("!document.getElementById('season-answer').hidden&&!document.getElementById('save-season').disabled"));
    // Both downloads travel through their normal input controls. The project
    // gets the seasonal loan once, never via a livestock calendar.
    const takeJson=async(id,filename)=>{
      const address=path.join(downloads,filename);
      await evalJS("document.getElementById("+JSON.stringify(id)+").click();true");
      await waitFor(async()=>{try{return JSON.parse(await fs.readFile(address,"utf8"));}catch{return false;}},filename);
      return address;
    };
    const cropPlan=await takeJson("save-season","agrofinbr-projeto-safra.json");
    await editField("#cash-costs","480000");
    await editField("#price","130");
    assert.ok(await evalJS("document.getElementById('season-answer').hidden&&!document.getElementById('cash-receipts').value&&document.getElementById('cash-costs').value==='480000'"));
    console.log("Search, harvest to cash, loan and stale estimates passed.");
    await openPage("pecuaria.html");
    await chooseTask("Levar ao caixa");
    await evalJS("document.getElementById('herd-source').value='milk';document.getElementById('herd-source').dispatchEvent(new Event('change'));document.getElementById('herd-copy').click();true");
    for(const [key,total] of [["sale","960000"],["cost","600000"]]){
      await editField("#herd-"+key+"-value",total);
      await editField("#herd-"+key+"-first","1");
      await editField("#herd-"+key+"-last","12");
    }
    await editField("#herd-start","2026-07");
    const herdPlan=await takeJson("herd-dated","agrofinbr-atividade.json");
    await openPage("projeto.html");
    await chooseTask("Abrir ou salvar");
    await projectFile("#project-file",cropPlan,"open-project");
    await chooseTask("Atividades");
    await evalJS("document.querySelector('#atividade-datada summary').click();true");
    const shifted=path.join(dir,"wrong-month.json");
    await fs.writeFile(shifted,(await fs.readFile(herdPlan,"utf8")).replace("2026-07","2026-06"));
    await projectFile("#dated-file",shifted,"dated-read");
    assert.ok(await evalJS("document.getElementById('dated-apply').disabled&&document.getElementById('dated-status').textContent.includes('incompatível')"));
    await projectFile("#dated-file",herdPlan,"dated-read");
    assert.match(await evalJS("document.getElementById('dated-delta').innerText"),/721[.]000,00/);
    await editField("#dated-suffix","2");
    assert.ok(await evalJS("document.getElementById('dated-apply').disabled"));
    await editField("#dated-suffix","");
    await projectFile("#dated-file",herdPlan,"dated-read");
    await evalJS("document.getElementById('dated-apply').click();true");
    assert.match(await evalJS("document.getElementById('impact-rows').innerText"),/0,50%/);
    await evalJS("document.querySelector('#impact-rows tr:last-child button').click();true");
    assert.equal(await evalJS("document.getElementById('trial-price').value"),"-0.50");
    await editField("#trial-price","-0.51");
    assert.match(await evalJS("document.getElementById('trial-run').click();document.getElementById('trial-cards').innerText"),/40,00/);
    console.log("Dated dairy plus crop credit, mismatch, stale preview and binding reserve threshold passed.");
    await chooseTask("Conciliar vendas");
    const rcFields=async entries=>{for(const [k,v] of Object.entries(entries))await editField("#rc-"+k,v);};
    await rcFields({source:"safra:2026-12",lot:"lote",unit:"milho_sc60",qty:"15000",booked:"6000",price:"68",date:"2027-01",market:"60",receipt:"2026-12"});
    await evalJS("document.getElementById('rc-use').click();true");
    await rcFields({count:"21",entry:"60",exit:"65",fee:"20",settlement:"2026-12","advance-4":"-60000"});
    const hedgeShortcut=()=>evalJS("document.getElementById('rc-hedge').getAttribute('href')");
    assert.equal(await hedgeShortcut(),"hedge.html#CCM");
    const rcSubmit=()=>evalJS("document.getElementById('rc-add').click();document.getElementById('rc-status').textContent");
    assert.match(await rcSubmit(),/excede/);
    await rcFields({count:"20"});
    assert.match(await rcSubmit(),/recalculado/);
    const rcCards=()=>evalJS("document.getElementById('rc-cards').innerText");
    assert.match(await rcCards(),/58[.]000,00/);
    assert.match(await rcCards(),/723[.]600,00/);
    assert.match(await evalJS("document.getElementById('rc-months').textContent"),/14[.]600,00/);
    const ledgerPath=await takeJson("rc-save","agrofinbr-conciliacao.json");
    assert.match(await evalJS("document.querySelector('#rc-impact').textContent"),/11\/2026.*58[.]000,00/);
    assert.ok(await evalJS("!document.querySelector('#rc-schedule').open"));
    await evalJS("window.print=()=>{};document.querySelector('#rc-print').click();true");
    assert.ok(await evalJS("document.querySelector('#rc-schedule').open&&document.body.classList.contains('rc-paper')"));
    assert.ok(await evalJS("window.dispatchEvent(new Event('afterprint'));!document.querySelector('#rc-schedule').open"));
    const exposureText=()=>evalJS("document.querySelector('#rc-calendar').textContent");
    const exposureInitial=await exposureText();
    assert.match(exposureInitial,/11\/2026.*Paga R. 60[.]000,00.*12\/2026.*Liquidação de 20 CCM.*Recebe R. 14[.]600,00/);
    assert.match(exposureInitial,/9000,00 sc de 60 kg com CCM/);
    await evalJS("document.querySelector('#rc-schedule summary').click();document.querySelector('#rc-exposure-csv').click();true");
    const exposurePath=path.join(downloads,"agrofinbr-vendas-ajustes.csv");
    const actualExposure=await waitFor(async()=>{try{return await fs.readFile(exposurePath,"utf8");}catch{return null;}},"sales calendar CSV");
    const expectedExposure=spawnSync("python",["-m","agrofinbr","reconcile",ledgerPath,"--exposure-csv"],
      {encoding:"utf8",env:{...process.env,PYTHONPATH:path.resolve(__dirname,"../src")},timeout:15000});
    assert.equal(expectedExposure.status,0);
    assert.equal(actualExposure,expectedExposure.stdout);
    await rcFields({source:"safra:2026-12",kind:"internal",buyer:"leite",amount:"100"});
    assert.match(await rcSubmit(),/já conciliado/);
    assert.ok(await evalJS("document.getElementById('rc-result').hidden"));
    await chooseTask("Abrir ou salvar");
    await projectFile("#project-file",ledgerPath,"open-project");
    assert.match(await rcCards(),/723[.]600,00/);
    assert.equal(await exposureText(),exposureInitial);
    assert.ok(await evalJS("!document.querySelector('#rc-schedule').open"));
    assert.match(await evalJS("document.getElementById('report-cards').textContent"),/721[.]000,00/);
    console.log("Reconciled crop sale, overhedge, interim payment, final settlement, duplicate and reopening passed.");
    await openPage("index.html");
    assert.equal(await evalJS("document.querySelector('.start-plan').getAttribute('href')"),"projeto.html#guiado");
    await openPage("projeto.html");
    assert.ok(await evalJS("!!document.getElementById('guiado').getClientRects().length&&!document.querySelector('.task-choices').getClientRects().length"));
    await evalJS("document.getElementById('g-demo').click();true");
    const openGuideSection=async id=>{
      assert.ok(await evalJS(`(()=>{
        const d=document.getElementById(${JSON.stringify(id)}),s=d.querySelector("summary");
        if(!s.getClientRects().length||d.open)return false;
        s.click();
        return d.open&&d.lastElementChild.getClientRects().length>0;
      })()`),id+" must expand from a visible summary");
    };
    assert.match(await evalJS("document.getElementById('g-summary').innerText"),/56[.]000,00/);
    assert.match(await evalJS("document.getElementById('g-inventory').innerText"),/28[.]000,00/);
    await openGuideSection("g-changes");
    assert.match(await evalJS("document.getElementById('g-sensitivity').innerText"),/77[.]750,00/);
    assert.ok(await evalJS("document.getElementById('g-simulate').click();document.activeElement.id==='g-pricefall'&&!document.getElementById('g-result').hidden"));
    await editField("#g-feedrise","20");
    assert.ok(await evalJS("document.getElementById('g-result').hidden"));
    await evalJS("document.getElementById('g-run').click();true");
    await openGuideSection("g-changes");
    const feedScenario=await evalJS("document.getElementById('g-sensitivity').innerText");
    for(const expected of ["45.780,00","24.000,00","2,32 por L","91.000,00","fev/2027","50.780,00"])assert.ok(feedScenario.includes(expected),expected);
    assert.match(await evalJS("document.getElementById('g-summary').innerText"),/56[.]000,00/);
    assert.equal(await evalJS("document.querySelectorAll('#g-sensitivity details p').length"),12);
    await openGuideSection("g-activity-margins");
    assert.equal(await evalJS("document.querySelectorAll('#g-compare .g-series').length"),3);
    assert.equal(await evalJS("document.querySelectorAll('#g-compare .g-track').length"),6);
    assert.match(await evalJS("document.getElementById('g-compare').innerText"),/Leite tem a maior redução de margem .*67[.]500,00/);
    await evalJS("document.getElementById('g-margin-csv').click();true");
    const marginFile=path.join(downloads,"agrofinbr-margens.csv");
    await waitFor(async()=>{
      try{return (await fs.readFile(marginFile,"utf8")).includes("2027-02;45000,00");}catch{return false;}
    },"activity margins download");
    // Browsing regional data must not invalidate the current plan.
    await evalJS(`(()=>{
      const state=document.getElementById("g-soja-uf");
      state.value="MT";
      for(const event of ["input","change"])state.dispatchEvent(new Event(event,{bubbles:true}));
      return true;
    })()`);
    assert.equal(await evalJS("document.getElementById('g-soja-week').options.length"),30);
    assert.ok(await evalJS("!document.getElementById('g-result').hidden&&document.getElementById('g-soja-price').value==='120,00'"));
    const yieldPreview=await evalJS(`(()=>{
      const place=document.getElementById("g-soja-place"),year=document.getElementById("g-soja-year");
      for(const [control,value] of [[place,"43"],[year,"2024"]]){
        control.value=value;
        for(const name of ["input","change"])control.dispatchEvent(new Event(name,{bubbles:true}));
      }
      return place.closest("details").querySelector('[role="status"]').textContent;
    })()`);
    assert.match(yieldPreview,/13,23 sc de 60 kg\/ha acima/);
    assert.ok(await evalJS("!document.getElementById('g-result').hidden&&document.getElementById('g-soja-yield').value==='60,00'"));
    const guidedPath=await takeJson("g-save","agrofinbr-plano.json");
    await editField("#g-soja-price","140");
    assert.ok(await evalJS("document.getElementById('g-result').hidden"));
    assert.match(await evalJS("document.getElementById('g-run').click();document.getElementById('g-income').innerText"),/198[.]000,00/);
    await openPage("projeto.html");
    await chooseTask("Abrir ou salvar");
    await projectFile("#project-file",guidedPath,"open-project");
    assert.match(await evalJS("document.getElementById('g-income').innerText"),/162[.]000,00/);
    await openGuideSection("g-changes");
    assert.equal(await evalJS("document.getElementById('g-sensitivity').innerText"),feedScenario);
    await evalJS("window.confirm=()=>true;document.querySelector('#g-advanced summary').click();document.getElementById('g-sale').click();true");
    assert.equal(await evalJS("document.getElementById('rc-qty').value"),"1800.00");
    assert.equal(await evalJS("document.getElementById('rc-market').value"),"120.00");
    assert.equal(await evalJS("document.getElementById('rc-receipt').value"),"2027-03");
    assert.ok(await evalJS("!!document.getElementById('conciliar').getClientRects().length"));
    console.log("Guided farm: stock, cash, collateral, price stress, saved copy and direct sales transfer passed.");
    const demoRecords=async kind=>{
      await evalJS("window.confirm=()=>true;document.getElementById('g-demo').click();document.querySelector('#g-inventory .no-paper>summary').click();true");
      const button="document.getElementById('g-demo-"+kind+"')";
      assert.ok(await evalJS(button+".getClientRects().length"));
      await evalJS(button+".click();true");
    };
    // Synthetic opening receivable + two invoices in the same activity/month.
    await openPage("projeto.html");
    await demoRecords("bills");
    const invoiceText=()=>evalJS("document.getElementById('g-inventory').innerText");
    for(const expected of ["65.000,00","25.000,00","40.000,00","64.000,00","Quitada","Vencida"])
      assert.ok((await invoiceText()).includes(expected),expected);
    const billsProject=await takeJson("g-bill-copy","agrofinbr-caixa-faturas.json");
    const billedParts=JSON.parse(await fs.readFile(billsProject,"utf8"))[1][0][5];
    assert.equal(billedParts[0][0],"faturas_soja");
    assert.equal(billedParts[0][2][8][0],"40000.00");
    const paidSelector="#g-soja-bills>.g-event:nth-child(2) .g-payments input";
    await editField(paidSelector,"25000,01");
    assert.ok(await evalJS("document.getElementById('g-result').hidden"));
    assert.match(await evalJS("document.getElementById('g-run').click();document.getElementById('g-msg').innerText"),/supera a parcela/);
    await editField(paidSelector,"10000");
    await evalJS("document.getElementById('g-run').click();true");
    // Avoid reusing the previous guide file when the browser appends (1).
    await fs.rename(guidedPath,path.join(downloads,"first-guide.json"));
    const billedPath=await takeJson("g-save","agrofinbr-plano.json");
    assert.equal(JSON.parse(await fs.readFile(billedPath,"utf8"))[0],"agrofinbr-guide-v2");
    await openPage("projeto.html");
    await chooseTask("Abrir ou salvar");
    await projectFile("#project-file",billedPath,"open-project");
    assert.match(await invoiceText(),/65[.]000,00/);
    await evalJS("window.confirm=()=>true;document.getElementById('g-bill-report').click();true");
    assert.match(await evalJS("document.getElementById('report-cards').textContent"),/64[.]000,00/);
    await chooseTask("Plano guiado");
    await evalJS("document.querySelectorAll('#g-inventory details')[2].querySelector('button').click();true");
    assert.equal(await evalJS("document.querySelectorAll('#g-soja-bills>.g-event:nth-child(2) .g-payments input').length"),2);
    assert.ok(await evalJS("document.getElementById('g-result').hidden"));
    console.log("Invoice ageing, partial payment, payment allocation, replacement cash and V2 reloading passed.");
    // A previous-year instalment cannot become a new delivery or cash at opening.
    await openPage("projeto.html");
    await demoRecords("bills");
    assert.equal(await evalJS("!!document.getElementById('g-next-year')"),false);
    await editField("#g-soja-bills .g-parts>.g-line:nth-child(2) input[type=month]","2027-08");
    await editField("#g-cutoff","2027-06");
    await evalJS("document.getElementById('g-run').click();document.querySelector('#g-next summary').click();true");
    await editField("#g-next-opening","5000");
    await editField("#g-next-reserve","2000");
    await evalJS("document.getElementById('g-next-year').click();true");
    assert.equal(await evalJS("document.getElementById('g-start').value"),"2027-07");
    assert.equal(await evalJS("document.getElementById('g-items').childElementCount"),0);
    assert.equal(await evalJS("document.getElementById('g-old-parts').childElementCount"),3);
    assert.match(await invoiceText(),/45[.]000,00/);
    await evalJS("document.querySelectorAll('#g-inventory details')[1].querySelector('button').click();true");
    await editField("#g-old-parts>details:nth-child(2) select","2027-07");
    await editField("#g-old-parts>details:nth-child(2) input","10000");
    await evalJS("document.getElementById('g-run').click();true");
    assert.ok(await evalJS("document.getElementById('g-result').hidden"));
    await editField("#g-cutoff","2027-08");
    await evalJS("document.getElementById('g-run').click();true");
    assert.match(await invoiceText(),/55[.]000,00/);
    assert.match(await invoiceText(),/15[.]000,00/);
    await fs.rename(billedPath,path.join(downloads,"second-guide.json"));
    const yearFile=await takeJson("g-save","agrofinbr-plano.json");
    assert.equal(JSON.parse(await fs.readFile(yearFile,"utf8"))[0],"agrofinbr-guide-v3");
    await openPage("projeto.html");
    await chooseTask("Abrir ou salvar");
    await projectFile("#project-file",yearFile,"open-project");
    assert.match(await invoiceText(),/55[.]000,00/);
    assert.equal(await evalJS("document.querySelectorAll('#g-old-parts .g-payments input').length"),1);
    console.log("Annual rollover: cutoff, outstanding principal, prepayment, new cash and guide V3 passed.");
    await openPage("projeto.html");
    await demoRecords("contract");
    await editField("#g-soja-sold","0");
    const totalSold=()=>evalJS("document.querySelector('#g-soja-sum-sold').click();document.querySelector('#g-soja-sold').value");
    assert.equal(await totalSold(),"1400");
    await evalJS("for(const b of document.querySelectorAll('#g-soja-bills button'))if(b.textContent==='Retirar fatura')b.click();document.getElementById('g-run').click();true");
    assert.match(await invoiceText(),/Sem entrega até/);
    await evalJS("window.confirm=()=>false;true");
    assert.equal(await totalSold(),"1400");
    await evalJS("window.confirm=()=>true;true");
    assert.equal(await totalSold(),"1200");
    await evalJS("document.getElementById('g-run').click();true");
    assert.equal(await evalJS("document.getElementById('g-bill-csv').hidden"),true);
    await evalJS("document.querySelector('#g-soja-contracts button').click();true");
    assert.deepEqual(await evalJS("['contract','price'].map(k=>document.querySelector('#g-soja-bills [id$='+k+']').value=== (k==='contract'?document.querySelector('#g-soja-contracts [data-key]').dataset.key:document.querySelector('#g-soja-contracts [id$=rate]').value))"),[true,true]);
    // Cross-check the fixed-price contract without adding its nominal
    // amount to the invoice cash flows a second time.
    await openPage("projeto.html");
    await demoRecords("contract");
    for(const expected of ["Contrato 17","100 sc de 60 kg","132.000,00","58.000,00","74.000,00","89.000,00","88.000,00"])
      assert.ok((await invoiceText()).includes(expected),expected);
    assert.match(await evalJS("document.querySelector('#g-summary .g-invoiced').innerText"),/Caixa com faturas.*88[.]000,00/s);
    const lastDelivery="#g-soja-bills>.g-event:nth-child(4) input[id$=delivery]";
    const calculateGuide=()=>evalJS("document.getElementById('g-run').click();document.getElementById('g-msg').innerText");
    await editField(lastDelivery,"1");
    assert.match(await calculateGuide(),/entrega único/);
    assert.ok(await evalJS("document.getElementById('g-result').hidden"));
    await editField(lastDelivery,"2");
    await editField("#g-soja-contracts input[id$=volume]","1000");
    assert.match(await calculateGuide(),/supera o contratado/);
    await editField("#g-soja-contracts input[id$=volume]","1200");
    await calculateGuide();
    await fs.rename(yearFile,path.join(downloads,"third-guide.json"));
    const contractFile=await takeJson("g-save","agrofinbr-plano.json");
    assert.equal(JSON.parse(await fs.readFile(contractFile,"utf8"))[0],"agrofinbr-guide-v4");
    await openPage("projeto.html");
    await chooseTask("Abrir ou salvar");
    await projectFile("#project-file",contractFile,"open-project");
    assert.match(await invoiceText(),/74[.]000,00/);
    assert.equal(await evalJS("document.querySelector("+JSON.stringify(lastDelivery)+").value"),"2");
    assert.equal(await evalJS("document.querySelector('#g-soja-bills>.g-event:nth-child(2) select[id$=contract]').value"),"spot");
    console.log("Physical contracts: linked deliveries, duplicates, excess, spot sale, cash and V4 reloading passed.");
    // A physical obligation is still open even after all earlier payments.
    const paidContract=JSON.parse(await fs.readFile(contractFile,"utf8"));
    paidContract[6]="2027-06";
    for(const bill of paidContract[5][0][4])for(const part of bill[5])part[2]=[["2027-06",part[1]]];
    const paidPath=path.join(dir,"paid-contract.json");
    await fs.writeFile(paidPath,JSON.stringify(paidContract));
    await openPage("projeto.html");
    await chooseTask("Abrir ou salvar");
    await projectFile("#project-file",paidPath,"open-project");
    assert.match(await invoiceText(),/100 sc de 60 kg/);
    await evalJS("window.confirm=()=>true;document.querySelector('#g-next summary').click();true");
    await editField("#g-next-opening","5000");await editField("#g-next-reserve","2000");
    await evalJS("document.getElementById('g-next-year').click();true");
    assert.equal(await evalJS("document.getElementById('g-items').childElementCount"),0);
    assert.ok(await evalJS("document.getElementById('g-bill-csv').hidden"));
    assert.match(await invoiceText(),/5[.]000,00/);
    await evalJS("document.getElementById('g-prior0-new').click();true");
    const previousBill=key=>"#g-prior0-bills [id$="+key+"]";
    for(const [field,v] of [["date","2027-07"],["qty","60"],["delivery","1"],["due","2027-08"]])
      await editField(previousBill(field),v);
    await editField("#g-cutoff","2027-07");
    assert.match(await calculateGuide(),/número único/);
    await editField(previousBill("delivery"),"3");
    await calculateGuide();
    assert.match(await invoiceText(),/40 sc de 60 kg/);
    assert.match(await invoiceText(),/12[.]200,00/);
    await fs.rename(contractFile,path.join(downloads,"fourth-guide.json"));
    const shipmentFile=await takeJson("g-save","agrofinbr-plano.json");
    assert.equal(JSON.parse(await fs.readFile(shipmentFile,"utf8"))[0],"agrofinbr-guide-v5");
    await openPage("projeto.html");
    await chooseTask("Abrir ou salvar");
    await projectFile("#project-file",shipmentFile,"open-project");
    assert.match(await invoiceText(),/12[.]200,00/);
    await editField("#g-cutoff","2027-08");await calculateGuide();
    assert.match(await invoiceText(),/Vencida/);
    assert.match(await evalJS("document.getElementById('g-summary').innerText"),/5[.]000,00/);
    console.log("V5 physical only, duplicate delivery, open invoice, reloading and overdue cash passed.");
    // A single count covers both soybean contracts. Missing input is not zero.
    await openPage("projeto.html");
    await demoRecords("stock");
    const stockText=()=>evalJS("document.getElementById('g-stock-check').innerText");
    const stockSummary=()=>evalJS("document.getElementById('g-summary').innerText.replaceAll('\\n',' ')");
    assert.equal(await evalJS("document.querySelectorAll('#g-prior-soja-opening').length"),1);
    for(const part of ["2 contratos","70 sc de 60 kg","90 sc de 60 kg","20 sc de 60 kg"])
      assert.ok((await stockText()).includes(part),part);
    assert.match(await stockSummary(),/faltam 20 sc.*12[.]200,00/);
    await fs.rename(shipmentFile,path.join(downloads,"fifth-guide.json"));
    const stockFile=await takeJson("g-save","agrofinbr-plano.json");
    assert.equal(JSON.parse(await fs.readFile(stockFile,"utf8"))[0],"agrofinbr-guide-v6");
    await openPage("projeto.html");
    await chooseTask("Abrir ou salvar");
    await projectFile("#project-file",stockFile,"open-project");
    assert.match(await stockSummary(),/faltam 20 sc/);
    await evalJS("window.confirm=()=>false;true");
    await editField("#g-cutoff","2027-08");
    assert.match(await calculateGuide(),/perdas acumuladas/);
    assert.ok(await evalJS("document.getElementById('g-result').hidden"));
    await evalJS("window.confirm=()=>true;true");
    await calculateGuide();
    assert.match(await stockSummary(),/faltam 20 sc.*7[.]000,00/);
    await editField("#g-prior-soja-opening","69,99");
    assert.match(await calculateGuide(),/superam/);
    await editField("#g-prior-soja-opening","160");
    await calculateGuide();assert.match(await stockText(),/Exata/);
    await editField("#g-prior-soja-opening","");
    assert.match(await calculateGuide(),/estoque anterior/);
    await editField("#g-prior-soja-loss","");
    await calculateGuide();assert.match(await stockText(),/não conferido/);
    console.log("V6 shared prior inventory, losses, cutoff review, missing counts and cash passed.");
    // An undated total is replaced, never added to the monthly entries.
    await projectFile("#project-file",stockFile,"open-project");
    await evalJS("document.getElementById('g-prior-soja-detail').click();true");
    assert.equal(await evalJS("document.getElementById('g-prior-soja-lost-0').value"),"10,00");
    await editField("#g-prior-soja-count-0","70");
    await editField("#g-cutoff","2027-08");
    assert.match(await calculateGuide(),/perda de ago/);
    await editField("#g-prior-soja-lost-1","3");
    await editField("#g-prior-soja-count-1","65");
    await calculateGuide();
    assert.match(await stockSummary(),/2 sc de 60 kg abaixo.*25 sc.*7[.]000,00/);
    assert.match(await stockText(),/67 sc/);
    await editField("#g-cutoff","2027-07");
    await calculateGuide();
    assert.match(await stockSummary(),/faltam 20 sc.*12[.]200,00/);
    assert.match(await stockText(),/posteriores salvos/);
    await fs.rename(stockFile,path.join(downloads,"sixth-guide.json"));
    const monthlyFile=await takeJson("g-save","agrofinbr-plano.json");
    const savedStock=JSON.parse(await fs.readFile(monthlyFile,"utf8"));
    assert.equal(savedStock[0],"agrofinbr-guide-v7");
    assert.deepEqual(savedStock[8][0][3],[["2027-07","10.00","70.00"],["2027-08","3.00","65.00"]]);
    await openPage("projeto.html");
    await chooseTask("Abrir ou salvar");
    await projectFile("#project-file",monthlyFile,"open-project");
    await editField("#g-cutoff","2027-08");await calculateGuide();
    assert.match(await stockSummary(),/25 sc/);
    await editField("#g-cutoff","2028-06");
    await evalJS("window.confirm=()=>false;document.getElementById('g-prior-soja-zeros').click();true");
    assert.equal(await evalJS("document.getElementById('g-prior-soja-lost-2').value"),"");
    await evalJS("window.confirm=()=>true;document.getElementById('g-prior-soja-zeros').click();true");
    await calculateGuide();
    assert.match(await stockSummary(),/faltam 23 sc/);
    assert.match(await stockText(),/Sem contagem física/);
    console.log("V7 monthly inventory loss, reconciliation, history restore and confirmed zeros passed.");
    // A count discrepancy is not a loss, a sale or an automatic adjustment.
    await projectFile("#project-file",monthlyFile,"open-project");
    await editField("#g-cutoff","2027-08");await calculateGuide();
    await evalJS("document.getElementById('g-review-out-soja').click();true");
    assert.equal(await evalJS("document.activeElement.id"),"g-prior-soja-used-1");
    assert.equal(await evalJS("document.activeElement.value"),"");
    await editField("#g-prior-soja-used-1","1,25");
    await editField("#g-prior-soja-moved-1","0,75");
    assert.ok(await evalJS("document.getElementById('g-result').hidden"));
    await calculateGuide();
    assert.match(await stockSummary(),/faltam 25 sc.*7[.]000,00/);
    assert.match(await stockText(),/perdas de 13 sc.*consumo próprio de 1,25 sc.*0,75 sc.*65 sc/);
    assert.ok(await evalJS("!document.getElementById('g-review-out-soja')"));
    await fs.rename(monthlyFile,path.join(downloads,"seventh-guide.json"));
    const outflowFile=await takeJson("g-save","agrofinbr-plano.json");
    const movedStock=JSON.parse(await fs.readFile(outflowFile,"utf8"));
    assert.equal(movedStock[0],"agrofinbr-guide-v8");
    assert.deepEqual(movedStock[8][0][3][1],["2027-08","3.00","65.00","1.25","0.75"]);
    await openPage("projeto.html");
    await chooseTask("Abrir ou salvar");
    await projectFile("#project-file",outflowFile,"open-project");
    assert.match(await stockSummary(),/faltam 25 sc/);
    await editField("#g-cutoff","2027-07");await calculateGuide();
    assert.match(await stockSummary(),/faltam 20 sc/);
    assert.doesNotMatch(await stockText(),/consumo próprio de 1,25/);
    await editField("#g-cutoff","2027-08");
    await editField("#g-prior-soja-used-1","66,26");
    assert.match(await calculateGuide(),/saídas superam/);
    await editField("#g-prior-soja-used-1","");
    await editField("#g-prior-soja-moved-1","");
    await calculateGuide();
    assert.match(await stockSummary(),/2 sc de 60 kg abaixo.*25 sc/);
    console.log("V8 reserved stock, consumption, transfer, cutoff, correction and restoration passed.");
    await openPage("projeto.html");await chooseTask("Abrir ou salvar");
    await projectFile("#project-file",outflowFile,"open-project");
    await evalJS("document.getElementById('g-prior0-cut').click();true");
    assert.ok(await evalJS("document.activeElement.matches('#g-prior0-cuts select')"));
    await editField("#g-prior0-cuts select","2027-08");
    await editField("#g-prior0-cuts input","40,01");
    assert.match(await calculateGuide(),/Contrato 17.*saldo sem entrega/);
    assert.ok(await evalJS("document.getElementById('g-result').hidden"));
    await editField("#g-prior0-cuts input","25");
    await calculateGuide();
    assert.match(await stockText(),/Cobertura pelo cálculo\s*Exata/);
    assert.match(await invoiceText(),/Cancelado até a conferência.*25 sc/);
    assert.match(await stockSummary(),/7[.]000,00/);
    await editField("#g-cutoff","2027-07");await calculateGuide();
    assert.match(await stockSummary(),/faltam 20 sc/);
    assert.equal(await evalJS("!!document.getElementById('g-cancellations-csv')"),false);
    await fs.rename(outflowFile,path.join(downloads,"eighth-guide.json"));
    const changeFile=await takeJson("g-save","agrofinbr-plano.json");
    const changedPlan=JSON.parse(await fs.readFile(changeFile,"utf8"));
    assert.equal(changedPlan[0],"agrofinbr-guide-v9");
    assert.deepEqual(changedPlan[7][2][0][8],[["2027-08","25.00"]]);
    await openPage("projeto.html");await chooseTask("Abrir ou salvar");
    await projectFile("#project-file",changeFile,"open-project");
    assert.match(await stockSummary(),/faltam 20 sc/);
    await editField("#g-cutoff","2027-08");await calculateGuide();
    assert.match(await stockText(),/Cobertura pelo cálculo\s*Exata/);
    assert.equal(await evalJS("!!document.getElementById('g-cancellations-csv')"),true);
    console.log("V9 dated contract release, excess rejection, earlier cutoff and saved changes passed.");
    await navigate("about:blank");
    await navigate(pathToFileURL(path.join(__dirname,"../docs/painel.html")).href+"#credito-br");
    const filterHistory=async(id,value)=>evalJS("(()=>{const f=document.getElementById('h-"+id+"');f.value="+JSON.stringify(value)+";f.dispatchEvent(new Event('change'));return f.value})()");
    assert.ok(await evalJS("document.getElementById('credito-br').open&&document.activeElement===document.querySelector('#credito-br>summary')"));
    const creditAnswer=()=>evalJS("document.getElementById('bc-answer').textContent");
    const chooseCredit=async(id,value)=>evalJS("(()=>{const f=document.getElementById('bc-"+id+"');f.value="+JSON.stringify(value)+";f.dispatchEvent(new Event('change'));return document.getElementById('bc-year').options.length;})()");
    assert.match(await creditAnswer(),/12\/2025 a 11\/2026.*193[.]830.*232[.]756.*-16,72%.*546[.]591.*556[.]061.*-1,70%/);
    const creditDocument=async(mode,month)=>{
      await evalJS("document.getElementById('bc-report').click();true");
      const filename=path.join(downloads,"AgroFinBR-credito-"+mode+"-"+month+"-ODbL-1.0.html");
      const file=await waitFor(async()=>{try{return await fs.readFile(filename,"utf8");}catch{return null;}},"BCB report "+mode);
      assert.ok(file.includes("default-src 'none'")&&file.includes("ODbL 1.0"));
      assert.doesNotMatch(file,/<script|<form|<iframe|href=|src=/i);
      return file;
    };
    const november=await creditDocument("rolling","2026-11");
    assert.match(november,/12\/2025 a 11\/2026[\s\S]*193[.]830[\s\S]*-16,72%[\s\S]*546[.]591[\s\S]*-1,70%/);
    assert.ok(november.includes("13.550</td><td>18.057</td><td>-4.507</td><td>-24,96%"));
    assert.equal((november.match(/scope="row"/g)||[]).length,24);
    assert.equal(await chooseCredit("year","2026-10"),178);
    assert.match(await creditAnswer(),/11\/2025 a 10\/2026.*198[.]337.*232[.]687.*-14,76%.*550[.]049.*548[.]991.*\+0,19%/);
    assert.equal(await chooseCredit("year","2012-02"),178);
    assert.match(await creditAnswer(),/48[.]070.*Sem 12 meses.*77[.]451.*65[.]622/);
    assert.equal(await chooseCredit("cycle","07"),15);
    assert.match(await creditAnswer(),/222[.]518.*562[.]807/);
    assert.equal(await chooseCredit("cycle","01"),14);
    assert.match(await creditAnswer(),/232[.]740.*558[.]348/);
    assert.equal(await chooseCredit("cycle","stock"),20);
    assert.equal(await chooseCredit("year","2007-12"),20);
    assert.match(await creditAnswer(),/^Saldo em 12\/2007.*Sem saldo/);
    assert.equal(await evalJS("document.getElementById('bc-rows').rows.length"),10);
    assert.equal(await evalJS("document.querySelector('#bc-rows td').textContent"),"—");
    const firstStocks=await creditDocument("stock","2007-12");
    assert.equal((firstStocks.match(/scope="row"/g)||[]).length,10);
    assert.doesNotMatch(firstStocks,/report-flows/);
    assert.ok(firstStocks.includes("Sem saldo do mesmo mês do ano anterior."));
    await evalJS("document.getElementById('bc-detail').open=true;true");
    for(const [id,suffix,count] of [["selection","2007-03-2007-12-",10],["full","desde-2007-",237],["export","",189]]){
      await evalJS("document.getElementById('bc-"+id+"').click();true");
      const filename=path.join(downloads,"BCB-SGS-20701-20609-"+suffix+"ODbL-1.0.csv");
      const content=await waitFor(async()=>{try{return await fs.readFile(filename,"utf8");}catch{return null;}},"BCB CSV "+id);
      const lines=content.trimEnd().split("\r\n");
      assert.equal(lines.length,count+1);
      assert.equal(lines[1],id==="export"?"2011-03,2562,66705":"2007-03,,43997");
      if(id!=="selection")assert.deepEqual(lines.slice(-4),[
        "2026-08,20661,561301","2026-09,19857,550873","2026-10,16242,550049","2026-11,13550,546591"
      ]);
    }
    await chooseCredit("cycle","rolling");
    assert.ok((await creditAnswer()).includes("193.830"));
    await evalJS("document.querySelector('#credito-br').open=false;true");
    console.log("Rolling and fixed credit periods, earlier stocks, missing flows and all downloads passed.");
    const productCount=await evalJS("document.querySelector('#h-product').options.length");
    assert.equal(productCount,120);
    // Bound each debugger command even on slower CI runners.
    let historyCount=0;
    for(let pos=0;pos<productCount;pos+=10)historyCount+=await evalJS(`(()=>{
      const el=id=>document.getElementById("h-"+id),product=el("product"),place=el("place");
      let checked=0;
      for(const p of Array.from(product.options).slice(${pos},${pos+10}))for(const g of place.options){
        product.value=p.value;place.value=g.value;place.dispatchEvent(new Event("change"));
        const m=PRODUCTION[p.value][g.value].length===2?2:0,ref=annual(p.value,g.value,m,0);
        if(!el("choice").hidden&&Number(el("metric").value)!==m)throw new Error("Wrong physical indicator");
        const svg=el("chart"),circles=svg.querySelectorAll("circle");
        if(el("picture").hidden!==(ref.valid.length<2)||circles.length!==(ref.valid.length<2?0:ref.valid.length)
           ||el("body").rows.length!==ref.rows.length||svg.querySelector("path")?.getAttribute("d").includes("NaN"))
          throw new Error("IBGE history geometry mismatch "+p.value+" "+g.value);
        if(circles.length){
          const segments=ref.rows.filter((r,i,all)=>r.value!==null&&(!i||all[i-1].value===null)).length;
          if(svg.querySelector("path").getAttribute("d").split("M").length-1!==segments)throw new Error("Missing year connected");
        }
        checked++;
      }
      return checked;
    })()`);
    assert.equal(historyCount,3360);
    console.log(historyCount+" IBGE product and geography combinations rendered with dates, markers and segment counts.");
    await filterHistory("product","2713");await filterHistory("place","41");await filterHistory("metric","4");
    assert.match(await evalJS("document.querySelector('#h-answer').textContent"),/7[.]282,14 R.\/ha em 2025/);
    assert.ok(await evalJS("document.querySelector('#h-compare').hidden&&!document.querySelector('#h-nominal').hidden&&!document.querySelector('#h-plan').hasAttribute('href')"));
    assert.equal(await evalJS("document.querySelectorAll('#h-body tr').length"),31);
    await filterHistory("basis","2025");
    const ipcaChange=()=>evalJS("document.querySelector('#h-difference').textContent");
    assert.match(await ipcaChange(),/1995.*2[.]416,06.*1995 a 2025.*[+]201,41%/);
    assert.ok(await evalJS("document.querySelector('#h-nominal').hidden&&!document.querySelector('#h-adjusted').hidden"));
    assert.equal(await evalJS("document.querySelector('#h-body tr:last-child td').textContent"),"2.416,06");
    await filterHistory("range","5");
    assert.match(await ipcaChange(),/2021.*10[.]985,21.*-33,71%/);
    await filterHistory("product","83384");await filterHistory("place","1");
    assert.equal(await ipcaChange(),"");
    assert.match(await evalJS("document.querySelector('#h-paper').textContent"),/Canola · Brasil · Valor por hectare/);
    assert.ok(await evalJS("document.querySelector('#h-picture').hidden&&document.querySelector('#h-plan').hidden"));
    await filterHistory("metric","2");
    assert.ok(await evalJS("document.querySelector('#h-money').hidden&&document.querySelector('#h-basis').value==='nominal'"));
    await filterHistory("product","2713");await filterHistory("place","41");await filterHistory("range","0");
    await filterHistory("metric","5");
    assert.match(await evalJS("document.querySelector('#h-answer').textContent"),/1[.]997,51 R.\/t em 2025/);
    await filterHistory("place","13");await filterHistory("product","2689");
    const cellsInYear=year=>evalJS("Array.from(document.querySelector('#h-body').rows[2025-"+year+"].cells,x=>x.textContent)");
    assert.deepEqual(await cellsInYear(2005),["2005","—","-","—","1","1"]);
    assert.deepEqual(await cellsInYear(2006),["2006","0,00","0,00","0,00","1","1"]);
    assert.equal(await evalJS("document.querySelector('#h-head th:nth-child(2)').textContent"),"R$/t");
    assert.equal(await evalJS("getComputedStyle(document.querySelector('#h-body td')).whiteSpace"),"nowrap");
    await filterHistory("product","2714");await filterHistory("place","24");
    assert.deepEqual(await cellsInYear(1998),["1998","—","0,00","—","0","0"]);
    await filterHistory("product","2710");await filterHistory("place","24");
    await filterHistory("metric","3");
    assert.deepEqual(await cellsInYear(2025),["2025","727.466,00","54.886,52","2.007,48","13.254","362.378"]);
    assert.match(await evalJS("document.querySelector('#h-note').textContent"),/2001.*mil frutos.*preliminares/);
    assert.match(await evalJS("document.querySelector('#h-physical').textContent"),/29\/12\/2026/);
    await filterHistory("product","2733");await filterHistory("place","41");
    assert.match(await evalJS("document.querySelector('#h-physical').textContent"),/13\/12\/2026/);
    await filterHistory("metric","3");
    assert.equal(await evalJS("document.querySelectorAll('#h-body tr').length"),25);
    assert.deepEqual(await cellsInYear(2001),["2001","69.416,00","5.062,43","229,62","13.712","302.306"]);
    assert.match(await evalJS("document.querySelector('#h-note').textContent"),/mil frutos.*preliminares/);
    assert.equal(await evalJS("document.querySelector('#h-older').hidden"),false);
    assert.match(await evalJS("document.querySelector('#h-answer').textContent"),/1[.]185[.]699,00 mil R. em 2025/);
    await filterHistory("product","2682");
    assert.equal(await evalJS("document.querySelector('#h-older').hidden"),true);
    const historyMetrics=()=>evalJS("Array.from(document.querySelector('#h-metric').options,x=>x.value)");
    assert.deepEqual(await historyMetrics(),["0","7","3","6"]);
    assert.ok(await evalJS("document.querySelector('#h-nominal').hidden&&!document.querySelector('#h-choice').hidden"));
    await filterHistory("place","1");await filterHistory("range","5");await filterHistory("metric","6");
    assert.deepEqual(await cellsInYear(2025),["2025","2,44","89.486.889,00","36.684.276"]);
    await filterHistory("basis","2025");
    assert.match(await ipcaChange(),/2021.*2,42.*2025.*[+]0,77%/);
    assert.ok(await evalJS("document.querySelector('#h-plan').hidden&&document.querySelector('#h-compare').hidden"));
    await evalJS("document.querySelector('#h-csv').click();true");
    assert.ok(await evalJS("(()=>{const svg=document.querySelector('#h-chart'),box=svg.viewBox.baseVal;return box.width===svg.clientWidth&&box.height===224&&Number(svg.querySelector('circle:last-of-type').getAttribute('cx'))<box.width;})()"));
    const ppmPath=path.join(downloads,"agrofinbr-ibge-2682-1-6-5-ipca-2025.csv");
    const ppmCsv=await waitFor(async()=>{try{return await fs.readFile(ppmPath,"utf8");}catch{return null;}},"milk IPCA CSV");
    assert.match(ppmCsv,/;2025;36684276;mil litros;89486889;87610,10;87610,10;2025;R\$\/L;2,44\r\n$/);
    for(const [id,answer] of [["2685","6,34 R$/dúzia"],["2687","17,06 R$/kg"],["32886","296,56 R$/milheiro"]]){
      await filterHistory("product",id);
      assert.ok((await evalJS("document.querySelector('#h-answer').textContent")).startsWith(answer));
    }
    await filterHistory("product","2686");await filterHistory("place","17");
    assert.deepEqual(await cellsInYear(2025),["2025","—","1,00","1","0"]);
    await filterHistory("metric","3");
    assert.deepEqual(await cellsInYear(2025),["2025","1,00","—","1","0"]);
    await filterHistory("product","2670");
    assert.ok(await evalJS("document.querySelector('#h-money').hidden&&document.querySelector('#h-choice').hidden&&document.querySelector('#h-basis').value==='nominal'"));
    await filterHistory("range","0");
    console.log("PAM values: thousands of reais, area and tonnage, missing data, zero and unit resets passed.");
    await filterHistory("place","1");await filterHistory("product","83384");
    assert.match(await evalJS("document.querySelector('#h-note').textContent"),/incluiu.*2025/);
    assert.equal(await evalJS("document.querySelector('#h-year').options.length"),1);
    for(const [id,code,place] of [["83384","canola","43"],["2707","mamona","29"],["109179","girassol","51"],["2733","laranja","41"],
      ["2689","algodao_caroco","1"],["83377","milho_verde","1"],["45981","acai","1"],["2715","tomate","1"]]){
      await filterHistory("product",id);await filterHistory("place",place);await filterHistory("year","2025");
      assert.equal(await evalJS("document.querySelector('#h-plan').hash"),"#pam-"+code+"-"+place+"-2025");
    }
    await filterHistory("product","83384");await filterHistory("place","1");
    await editField("#h-kg","3000");await editField("#h-ha","1,5");
    const compareFarm=()=>evalJS("document.querySelector('#h-form').requestSubmit();document.querySelector('#h-result').textContent");
    assert.match(await compareFarm(),/2[.]000 kg.ha.*349,02 kg.ha/);
    await editField("#h-ha","0");assert.doesNotMatch(await compareFarm(),/Minha produtividade/);
    await filterHistory("product","2698");
    assert.match(await evalJS("document.querySelector('#h-note').textContent"),/encerrada/);
    assert.equal(await evalJS("document.querySelector('#h-ha').value+document.querySelector('#h-result').textContent"),"");
    await filterHistory("product","2682");
    assert.equal(await evalJS("document.querySelector('#h-compare').hidden"),true);
    await filterHistory("product","31619");await filterHistory("place","31");
    assert.equal(await evalJS("document.querySelectorAll('#h-chart circle').length"),14);
    await filterHistory("range","5");
    assert.equal(await evalJS("document.querySelectorAll('#h-chart circle').length"),5);
    await filterHistory("year","2024");
    assert.equal(await evalJS("document.getElementById('h-plan').hash"),"#pam-cafe-31-2024");
    await filterHistory("year","2025");
    const pamHash=await evalJS("document.getElementById('h-plan').hash");
    assert.equal(pamHash,"#pam-cafe-31-2025");
    await filterHistory("place","11");await filterHistory("product","2685");
    assert.ok(await evalJS("document.getElementById('h-plan').hidden&&!document.getElementById('h-choice').hidden&&document.getElementById('h-metric').value==='0'"));
    await navigate(pathToFileURL(path.join(__dirname,"../docs/projeto.html")).href+pamHash);
    assert.equal(await evalJS("document.querySelector('#g-pam button').click();document.querySelector('#g-cafe-yield').value"),"23,73");
    await editField("#g-cafe-size","10");await editField("#g-cafe-price","1800");await editField("#g-cafe-cost","300000");
    assert.match(await evalJS("document.getElementById('g-run').click();document.getElementById('g-income').innerText"),/127[.]140,00/);
    const pamBack=()=>evalJS("document.querySelector('#g-cafe-panel').hash");
    assert.equal(await pamBack(),pamHash);
    assert.ok(await evalJS("document.querySelector('#g-cafe-panel').rel.includes('noreferrer')"));
    assert.equal(await evalJS("document.querySelector('#g-each a[href^=\"painel.html#pam-\"]').hash"),pamHash);
    await evalJS("const pamYear=document.querySelector('#g-cafe-year');pamYear.value='2024';pamYear.dispatchEvent(new Event('change'));true");
    assert.equal(await pamBack(),"#pam-cafe-31-2024");
    assert.equal(await evalJS("document.querySelector('#g-each a[href^=\"painel.html#pam-\"]').hash"),pamHash);
    assert.ok(await evalJS("!document.querySelector('#g-result').hidden"));
    await editField("#g-cafe-yield","22");
    assert.ok(await evalJS("document.getElementById('g-result').hidden&&!document.getElementById('g-cafe-origin').textContent"));
    const dashboardUrl=pathToFileURL(path.join(__dirname,"../docs/painel.html")).href;
    await navigate(dashboardUrl+await pamBack());
    assert.ok(await evalJS("document.getElementById('h-compare').open&&document.activeElement.id==='h-year'"));
    assert.equal(await evalJS("document.querySelector('#h-year').value"),"2024");
    assert.equal(await evalJS("document.querySelector('#h-plan').hash"),"#pam-cafe-31-2024");
    assert.match(await evalJS("document.querySelector('#h-year-data').textContent"),/1613.*Área colhida.*produção de.*Valor nominal/);
    await filterHistory("product","2689");await filterHistory("place","13");await filterHistory("year","2005");
    const yearDetails=()=>evalJS("document.querySelector('#h-year-data').textContent");
    assert.match(await yearDetails(),/Sem valor.*“-”/);
    await filterHistory("year","2006");
    assert.match(await yearDetails(),/0,00.*O zero foi publicado/);
    const panelText=id=>evalJS("document.getElementById('"+id+"').textContent");
    const panelClick=id=>evalJS("document.getElementById('"+id+"').click();document.activeElement.id");
    assert.equal(await panelClick("h-pair"),"region-title");
    assert.match(await panelText("region-origin"),/Histórico.*nominais.*Zero publicado/);
    assert.equal(await panelText("reference"),"2005");
    assert.equal(await panelText("current"),"2006");
    assert.equal(await panelClick("region-back"),"h-pair");
    await filterHistory("place","27");await filterHistory("year","2013");
    await panelClick("h-pair");
    const planPair=()=>evalJS("Array.from(document.querySelectorAll('#region-plans a'),a=>a.getAttribute('href')).join(',')");
    assert.match(await panelText("regional-values"),/228,13%/);
    const cottonLinks=await planPair();
    assert.match(cottonLinks,/2012,.*2013$/);
    const downloadRegional=async(name)=>{
      await panelClick("region-save");
      const filename=path.join(downloads,"AgroFinBR-IBGE-"+name+".html");
      const content=await waitFor(async()=>{try{return await fs.readFile(filename,"utf8");}catch{return null;}},"IBGE report "+name);
      assert.doesNotMatch(content,/<script|<form|<iframe|href=|src=|777123678/i);
      assert.ok(content.includes("default-src 'none'"));
      return content;
    };
    await editField("#farm-production-value","777123678");
    const cottonReport=await downloadRegional("2689-27-2012-2013");
    assert.match(cottonReport,/Algodão herbáceo.*Alagoas[\s\S]*228,13%[\s\S]*2012,2013\/c81\/2689/);
    assert.equal(await evalJS("document.querySelector('#farm-production-value').value"),"777123678");
    await editField("#farm-production-value","0");
    await evalJS("window.confirm=()=>false;true");
    await filterHistory("product","2710");await filterHistory("place","24");await filterHistory("year","2025");
    await panelClick("h-pair");
    assert.equal(await panelText("current"),"2013");
    assert.equal(await planPair(),cottonLinks);
    assert.equal(await evalJS("document.querySelector('#farm-production-value').value"),"0");
    await evalJS("window.confirm=()=>true;true");
    assert.equal(await panelClick("h-pair"),"region-title");
    assert.equal(await evalJS("document.querySelector('#farm-production-value').value"),"");
    assert.match(await panelText("region-title"),/Melão.*Rio Grande do Norte/);
    assert.match(await panelText("region-origin"),/2025 preliminares/);
    assert.equal(await planPair(),"projeto.html#pam-melao-24-2024,projeto.html#pam-melao-24-2025");
    assert.match(await panelText("region-plan-links"),/26[.]688,43 kg.ha.*27[.]341,03 kg.ha/);
    assert.ok(await evalJS("Array.from(document.querySelectorAll('#region-plans a')).every(a=>a.target==='_blank'&&a.relList.contains('noopener')&&a.relList.contains('noreferrer'))"));
    assert.match(await downloadRegional("2710-24-2024-2025"),/27[.]341,03[\s\S]*preliminares[\s\S]*29\/12\/2026/);
    await evalJS("const pairYear=document.querySelector('#region-year');pairYear.value='2024';pairYear.dispatchEvent(new Event('change'));true");
    assert.equal(await panelText("current"),"2024");
    assert.doesNotMatch(await downloadRegional("2710-24-2023-2024"),/preliminares/);
    assert.equal(await planPair(),"projeto.html#pam-melao-24-2023,projeto.html#pam-melao-24-2024");
    assert.equal(await evalJS("document.querySelector('#h-year').value"),"2025");
    await filterHistory("year","2001");
    assert.ok(await evalJS("document.querySelector('#h-pair').hidden"));
    assert.equal(await panelClick("region-back"),"h-product");
    await filterHistory("product","2701");await filterHistory("place","41");await filterHistory("metric","3");
    assert.match(await panelText("h-pair"),/2009 e 2010/);
    assert.equal(await panelClick("h-pair"),"region-title");
    assert.match(await panelText("region-origin"),/Zero publicado/);
    assert.ok(await evalJS("document.querySelector('#yield-section').hidden&&document.querySelector('#value-section').hidden"));
    assert.ok(await evalJS("document.querySelector('#region-period').hidden"));
    assert.equal(await planPair(),"projeto.html#pam-fava-41-2009");
    const favaReport=await downloadRegional("2701-41-2009-2010");
    assert.match(favaReport,/4[.]627[.]000,00[\s\S]*<\/span>-<\/td>[\s\S]*Zero em mil reais/);
    await filterHistory("metric","2");
    await filterHistory("product","2713");await filterHistory("place","1");await filterHistory("year","1994");
    assert.match(await yearDetails(),/começa em 1995/);
    await navigate("about:blank");await navigate(dashboardUrl+"#pam-cafe-31-2011");
    assert.ok(await evalJS("!document.querySelector('#h-unavailable').hidden&&!document.querySelector('#h-plan').hasAttribute('href')"));
    assert.equal(await evalJS("document.activeElement.id"),"h-unavailable");
    assert.ok(await evalJS("document.querySelector('#h-pair').hidden"));
    await filterHistory("place","41");
    assert.ok(await evalJS("document.querySelector('#h-unavailable').hidden&&document.querySelector('#h-plan').hasAttribute('href')"));
    console.log("Regional history, coffee productivity and removal of stale attribution passed.");
    await openPage("projeto.html");
    await projectFile("#project-file",path.join(__dirname,"../scripts/evaluation/revenda.json"),"open-project");
    assert.match(await invoiceText(),/130 sc de 60 kg/);
    assert.doesNotMatch(await invoiceText(),/Contrato 18/);
    await editField("#g-cutoff","2026-11");await calculateGuide();
    assert.match(await invoiceText(),/Contrato 18/);
    assert.match(await invoiceText(),/30 sc de 60 kg/);
    await openPage("projeto.html");
    await evalJS("document.querySelector('#g-pick-arroz').click();const riceState=document.getElementById('g-arroz-uf');riceState.value='RS';riceState.onchange();document.querySelector('#g-arroz-week').closest('details').querySelector('button').click();true");
    assert.equal(await evalJS("document.querySelector('#g-arroz-price').value"),"81,53");
    await editField("#g-arroz-price","85");
    assert.equal(await evalJS("document.querySelector('#g-arroz-source').textContent"),"");
    console.log("Dated resale and removal of historical rice price attribution passed.");
    await openPage("projeto.html");
    await evalJS("document.getElementById('g-pick-soja').click();true");
    const choosePrice=async(code,field,value)=>evalJS(`(()=>{
      const x=document.getElementById("g-"+${JSON.stringify(code)}+"-"+${JSON.stringify(field)});
      x.value=${JSON.stringify(value)};
      for(const name of ["input","change"])x.dispatchEvent(new Event(name,{bubbles:true}));
      return x.value;
    })()`);
    await choosePrice("soja","uf","PR");
    assert.equal(await evalJS("document.getElementById('g-soja-week').options.length"),56);
    assert.equal(await evalJS("document.getElementById('g-soja-price').value"),"");
    await evalJS("document.querySelector('#g-soja-week').closest('details').querySelector('button').click();true");
    assert.equal(await evalJS("document.getElementById('g-soja-price').value"),"137,40");
    assert.match(await evalJS("document.getElementById('g-soja-source').textContent"),/Conab via Painel Commodities .*21.12.2026/);
    await choosePrice("soja","basis","unit");
    for(const [id,val] of [["size","10"],["yield","60"],["cost","8400"]])await editField("#g-soja-"+id,val);
    await evalJS("document.getElementById('g-run').click();true");
    assert.match(await evalJS("document.getElementById('g-each').textContent"),/5 de 56 semanas/);
    assert.ok(await evalJS("document.getElementById('g-resources').hidden&&!document.getElementById('g-funding-csv')"));
    assert.ok(await evalJS("document.getElementById('g-offer').hidden"));
    await evalJS("window.confirm=()=>false;true");
    assert.equal(await choosePrice("soja","basis","total"),"unit");
    assert.equal(await evalJS("document.getElementById('g-soja-cost').value"),"8400");
    assert.ok(await evalJS("!document.getElementById('g-result').hidden"));
    const printable=await evalJS("window.print=()=>{};document.getElementById('g-short').click();document.getElementById('g-brief').textContent");
    assert.match(printable,/137,40.*61,14/);
    assert.ok(await evalJS("window.dispatchEvent(new Event('afterprint'));document.getElementById('g-brief').hidden"));
    await choosePrice("soja","coverage","MT");
    assert.match(await evalJS("document.getElementById('g-each').textContent"),/Siagro .*30 semanas.*Painel Commodities .*4 de 56 semanas/);
    assert.equal(await evalJS("document.getElementById('g-soja-price').value"),"137,40");
    assert.ok(await evalJS("!document.getElementById('g-result').hidden"));
    console.log("Weekly producer prices: source separation and cost coverage passed.");
    await openPage("mercado.html");
    const citrus=await evalJS(`(()=>{
      const p=document.querySelector("#product"),s=document.querySelector("#series"),link=document.querySelector("#plan-price");
      p.value="laranja_generica";p.dispatchEvent(new Event("change"));
      return Array.from(s.options,o=>{
        s.value=o.value;s.dispatchEvent(new Event("change"));
        return [o.textContent.slice(0,2),link.hash];
      });
    })()`);
    assert.equal(citrus.length,10);
    for(const [state,hash] of citrus)assert.equal(hash,"#preco-laranja-"+state+"-conab_painel-2026-12-"+(state==="RS"?"14":"21"));
    await navigate(pathToFileURL(path.join(__dirname,"../docs/projeto.html")).href+citrus.find(([state])=>state==="PR")[1]);
    assert.match(await evalJS("document.querySelector('#g-pam').textContent"),/470,00 por t.*0,470 por kg.*Destino não informado/);
    assert.equal(await evalJS("document.querySelector('#g-pam button').click();document.querySelector('#g-laranja-price').value"),"470,00");
    assert.equal(await evalJS("document.querySelector('#g-laranja-place').value"),"41");
    assert.equal(await evalJS("document.querySelector('#g-laranja a[href^=\"mercado.html\"]').hash"),"#laranja_generica");
    await evalJS("window.confirm=()=>true;document.querySelector('#g-laranja-regional button').click();true");
    assert.equal(await evalJS("document.querySelector('#g-laranja-yield').value"),"33,75");
    await choosePrice("laranja","basis","unit");
    await editField("#g-laranja-size","10");await editField("#g-laranja-cost","15000");
    await calculateGuide();
    assert.match(await evalJS("document.querySelector('#g-each').textContent"),/444,45.*8[.]625,00.*31,92.*7 de 10.*48 de 56 semanas/);
    await choosePrice("laranja","uf","RS");
    assert.equal(await evalJS("document.querySelector('#g-laranja-week').length"),33);
    assert.equal(await evalJS("document.querySelector('#g-laranja-price').value"),"470,00");
    await evalJS("document.querySelector('#g-laranja-package').open=true;window.confirm=()=>false;true");
    await editField("#g-laranja-pack-price","20");await editField("#g-laranja-pack-weight","40,80");
    assert.match(await evalJS("document.querySelector('#g-laranja-pack-result').textContent"),/490,20 por t.*165[.]442,50.*165[.]441,18.*aumenta.*1,32/);
    const useBox=code=>evalJS("document.querySelector('#g-"+code+"-pack-use').click();true");
    await useBox("laranja");
    assert.ok(await evalJS("!document.querySelector('#g-result').hidden&&document.querySelector('#g-laranja-source').textContent.includes('Conab')"));
    await evalJS("window.confirm=()=>true;true");
    await useBox("laranja");
    assert.equal(await evalJS("document.activeElement.id"),"g-laranja-price");
    assert.ok(await evalJS("document.querySelector('#g-result').hidden&&!document.querySelector('#g-laranja-source').textContent"));
    assert.equal(await evalJS("document.querySelector('#g-laranja-price').value"),"490,20");
    await calculateGuide();
    await fs.rename(changeFile,path.join(downloads,"ninth-guide.json"));
    const orangeCopy=JSON.parse(await fs.readFile(await takeJson("g-save","agrofinbr-plano.json"),"utf8"));
    assert.deepEqual(orangeCopy[2][0],["laranja","10.00","33.75","490.20","15000.00","unit",["41","2025"]]);
    await editField("#g-laranja-price","450");
    assert.ok(await evalJS("document.querySelector('#g-result').hidden&&!document.querySelector('#g-laranja-source').textContent"));
    console.log("Orange producer price links, conversion, plan and missing weeks passed.");
    await openPage("projeto.html");
    await evalJS("document.getElementById('g-pick-soja').click();true");
    await choosePrice("soja","place","41");
    assert.match(await evalJS("document.getElementById('g-soja-regional').textContent"),/137,40/);
    await evalJS("window.confirm=()=>false;document.querySelector('#g-soja-regional button').click();true");
    assert.equal(await evalJS("document.getElementById('g-soja-price').value"),"");
    await evalJS("window.confirm=()=>true;document.querySelector('#g-soja-regional button').click();true");
    assert.equal(await evalJS("document.getElementById('g-soja-yield').value"),"60,76");
    assert.equal(await evalJS("document.getElementById('g-soja-price').value"),"137,40");
    await evalJS("document.getElementById('g-pick-leite').click();true");
    const milkTarget=()=>evalJS("document.getElementById('g-leite-ppm').closest('details').querySelector('a').hash");
    assert.equal(await milkTarget(),"#ppm-leite-1-2025");
    await choosePrice("leite","uf","MG");
    assert.match(await evalJS("document.getElementById('g-leite-ppm').closest('details').textContent"),/3398,31 L\/vaca/);
    const milkHash=await milkTarget();
    assert.equal(milkHash,"#ppm-leite-31-2025");
    await choosePrice("leite","ppm","1987");await choosePrice("leite","uf","SP");
    assert.equal(await milkTarget(),"#ppm-leite-35-1987");
    await choosePrice("leite","uf","TO");
    assert.equal(await milkTarget(),"#ppm-leite-17-2025");
    assert.match(await evalJS("document.getElementById('g-leite-ppm').closest('details').textContent"),/Sem referência de 1987/);
    assert.equal(await evalJS("document.querySelector('#g-leite-size').value+document.querySelector('#g-leite-price').value"),"");
    await navigate(pathToFileURL(path.join(__dirname,"../docs/painel.html")).href+milkHash);
    assert.equal(await evalJS("document.activeElement.id"),"h-year");
    assert.match(await evalJS("document.querySelector('#h-ref').textContent"),/Minas Gerais.*2025.*3[.]398,31 L\/vaca/);
    assert.match(await evalJS("document.querySelector('#h-year-data').textContent"),/10[.]070[.]127 mil litros.*2[.]963[.]271 vacas.*mil reais/);
    assert.ok(await evalJS("document.querySelector('#h-plan').hidden&&document.querySelector('#h-money').hidden"));
    assert.deepEqual(await cellsInYear(2025),["2025","3.398,31","10.070.127","2.963.271"]);
    assert.equal(await panelClick("h-pair"),"region-title");
    assert.match(await panelText("region-dairy"),/3[.]254,23 L.vaca.*3[.]398,31 L.vaca.*-1,42%.*[+]4,43%.*PPM 94/);
    assert.ok(await evalJS("document.querySelector('#region-plans').hidden"));
    const dairyFile=await downloadRegional("2682-31-2024-2025");
    assert.match(dairyFile,/3[.]398,31 L.vaca[\s\S]*[+]4,43%[\s\S]*94.n3.31.v.107.p.2024,2025/);
    await evalJS("const periodMilk=document.querySelector('#region-year');periodMilk.value='2001';periodMilk.dispatchEvent(new Event('change'));true");
    assert.match(await panelText("region-dairy-url"),/107.p.2000,2001$/);
    assert.doesNotMatch(await panelText("region-dairy"),/3[.]398,31/);
    await panelClick("restore");
    assert.equal(await panelText("region-dairy"),"");
    assert.equal(await panelText("region-dairy-url"),"");
    const milkResult=()=>evalJS("document.querySelector('#h-form').requestSubmit();document.querySelector('#h-result').textContent");
    await editField("#h-kg","100000");await editField("#h-ha","40,5");
    assert.match(await milkResult(),/inteiro/);
    await editField("#h-ha","40");
    assert.match(await milkResult(),/2[.]500 L\/vaca.*-898,31 L\/vaca.*-26,43%.*100000 L e 40 vacas/);
    await filterHistory("year","1994");
    assert.equal(await evalJS("document.querySelector('#h-result').textContent"),"");
    assert.match(await evalJS("document.querySelector('#h-year-data').textContent"),/começa em 1995/);
    await filterHistory("product","2685");
    assert.deepEqual(await historyMetrics(),["0","3","6"]);
    assert.ok(await evalJS("document.querySelector('#h-dairy').hidden&&document.querySelector('#h-compare').hidden&&document.querySelector('#h-metric').value==='0'"));
    await filterHistory("product","2713");
    assert.ok(await evalJS("!document.querySelector('#h-kg').value&&!document.querySelector('#h-ha').value&&document.querySelector('#h-ha').labels[0].textContent.includes('ha')"));
    await navigate("about:blank");
    await navigate(pathToFileURL(path.join(__dirname,"../docs/painel.html")).href+"#ppm-leite-17-1988");
    assert.equal(await evalJS("document.activeElement.id"),"h-unavailable");
    assert.ok(await evalJS("document.querySelector('#h-pair').hidden"));
    await navigate("about:blank");
    await navigate(pathToFileURL(path.join(__dirname,"../docs/projeto.html")).href+"#preco-soja-PR-conab_painel-2026-12-07");
    assert.equal(await evalJS("document.getElementById('g-soja')===null"),true);
    assert.equal(await evalJS("document.querySelector('#g-pam button').click();document.getElementById('g-soja-price').value"),"140,40");
    await navigate("about:blank");
    await navigate(pathToFileURL(path.join(__dirname,"../docs/projeto.html")).href+"#exemplo-integrado");
    assert.match(await evalJS("document.getElementById('g-income').textContent"),/81.707,04/);
    assert.match(await evalJS("document.getElementById('g-summary').textContent"),/7.500,00/);
    assert.match(await evalJS("document.getElementById('g-answer').textContent"),/exemplo fictício/);
    const cards=await evalJS("Array.from(document.querySelectorAll('#g-summary article'),a=>a.innerText)");
    assert.equal(cards.length,2);
    assert.match(cards[0],/Margem prevista.*81[.]707,04.*7[.]500,00.*nov\/2026.*Nenhum fechamento negativo/s);
    assert.match(cards[1],/Margem simulada.*-R\$ 1[.]462,48.*37[.]000,00.*nov\/2026.*out\/2026/s);
    assert.equal(await evalJS("document.activeElement.id"),"g-answer");
    await openGuideSection("g-resources");
    const stages=await evalJS("Array.from(document.querySelectorAll('#g-funding .g-stage'),x=>x.innerText)");
    assert.equal(stages.length,4);
    assert.match(stages[0],/out\/2026.*2[.]200,00/s);
    assert.match(stages[1],/nov\/2026.*5[.]300,00.*7[.]500,00/s);
    assert.match(stages[3],/nov\/2026.*11[.]200,00.*37[.]000,00/s);
    await evalJS("document.getElementById('g-funding-csv').click();true");
    const reserveCsv=await waitFor(async()=>{
      try{return await fs.readFile(path.join(downloads,"agrofinbr-reserva.csv"),"utf8");}catch{return null;}
    },"reserve schedule download");
    assert.equal(reserveCsv.trimEnd().split("\r\n").length,27);
    assert.ok(reserveCsv.includes("simulado;;2026-11;-27000,00;10000,00;37000,00;11200,00;37000,00;10000,00;12000,00;"));
    await openGuideSection("g-offer");
    const offer=(id,value,event="input")=>evalJS("(()=>{const e=document.getElementById('g-offer-"+id+"');e.value="+JSON.stringify(value)+";e.dispatchEvent(new Event('"+event+"',{bubbles:true}));return document.getElementById('g-offer-summary').innerText})()");
    await offer("count","3","change");
    assert.match(await offer("value","1345,84"),/Simulado.*mar\/2027 a mai\/2027.*1[.]345,84.*jun\/2027.*37[.]000,00/s);
    assert.match(await offer("value","1345,85"),/Simulado.*supera o limite/s);
    assert.equal(await offer("value","-1"),"");
    assert.ok(await evalJS("document.getElementById('g-offer-csv').hidden&&document.getElementById('g-offer-value').getAttribute('aria-invalid')==='true'"));
    await offer("value","1345,84");
    await evalJS("document.getElementById('g-offer-csv').click();true");
    const offerCsv=await waitFor(async()=>{
      try{return await fs.readFile(path.join(downloads,"agrofinbr-compra.csv"),"utf8");}catch{return null;}
    },"monthly payment comparison");
    assert.equal(offerCsv.trimEnd().split("\r\n").length,21);
    assert.ok(offerCsv.includes(";1345,84;4037,52;sim\r\n"));
    // The preserved milk quote now opens the reference alert automatically.
    assert.ok(await evalJS("document.getElementById('g-activities').open"));
    assert.match(await evalJS("document.querySelector('#g-each .g-alert').innerText"),/2026-12-22.*2,67.*2,63/);
    assert.equal(await evalJS("document.getElementById('g-leite-price').value"),"2,67");
    await evalJS("document.querySelector('#g-activities summary').click();true");
    await openGuideSection("g-activities");
    const yieldView=state=>evalJS(`(()=>{
      const choice=document.getElementById("g-soja-yield-place"),fold=choice.closest("details");
      fold.open=true;
      if(${JSON.stringify(state)}){choice.value=${JSON.stringify(state)};choice.dispatchEvent(new Event("change",{bubbles:true}));}
      return [choice.value,fold.innerText,fold.querySelector("button").hidden];
    })()`);
    const pamFirst=await yieldView("");
    assert.equal(pamFirst[0],"41");
    assert.match(pamFirst[1],/Paraná.*4 de 10.*59,83.*66,48.*0 de 10/s);
    assert.equal((await yieldView("28"))[2],true);
    assert.match((await yieldView("25"))[1],/0 de 1 ano com dados.*2016.*2025/s);
    await evalJS("document.getElementById('g-soja-yield-csv').click();true");
    const yieldFile=await waitFor(async()=>{
      try{return await fs.readFile(path.join(downloads,"agrofinbr-rendimentos-soja.csv"),"utf8");}catch{return null;}
    },"PAM yield comparison");
    assert.equal(yieldFile.trimEnd().split("\r\n").length,11);
    assert.ok(yieldFile.includes(";25;Paraíba;2022;140,40;126,36;84000,00;10,00;soja_sc60;25,23;59,83;nao;66,48;nao"));
    assert.match((await yieldView("51"))[1],/Mato Grosso.*2 de 10/s);
    assert.equal(await evalJS("document.getElementById('g-soja-place').value"),"41");
    assert.equal(await evalJS("document.getElementById('g-soja-yield').value"),"60,76");
    assert.deepEqual(await yieldView("41"),pamFirst);
    await openGuideSection("g-months");
    assert.equal(await evalJS("document.querySelectorAll('#g-cash .g-month').length"),12);
    assert.ok(await evalJS(`(()=>{
      const open=()=>Array.from(document.querySelectorAll('#g-result details[open]'));
      const before=open();
      window.print=()=>{};
      window.dispatchEvent(new Event("beforeprint"));
      if(!document.getElementById('g-changes').open)return false;
      window.dispatchEvent(new Event("afterprint"));
      if(open().length!==before.length||!before.every(d=>d.open))return false;
      document.getElementById('g-print').click();
      window.dispatchEvent(new Event("beforeprint"));
      const ready=['#g-compare','#g-sensitivity','#g-each','#g-cash .g-month p'].every(q=>document.querySelector(q).getClientRects().length);
      window.dispatchEvent(new Event("afterprint"));
      return ready&&open().length===before.length&&before.every(d=>d.open);
    })()`));
    await evalJS("window.print=()=>{};document.getElementById('g-short').click();true");
    assert.match(await evalJS("document.getElementById('g-brief').textContent"),/7[.]500,00.*primeira falta de R\$ 2[.]200,00.*37[.]000,00.*25[.]800,00/s);
    await evalJS("window.dispatchEvent(new Event('afterprint'));true");
    console.log("Guide summary, reserve schedule, CSV, scenario shortcut, disclosure and print restoration passed.");
    console.log("Regional price and yield confirmation, milk productivity, integrated demo and transfer passed.");
    const guideUrl=pathToFileURL(path.join(__dirname,"../docs/projeto.html")).href;
    const exampleResults={"soja-pr":"240,00","laranja-pr":"15.375,00",arroz:"37.435,81",fazenda:"162.000,00",revenda:"-R$ 35.000,00",estoque:"7.000,00"};
    for(const [name,value] of Object.entries(exampleResults)){
      await navigate("about:blank");
      await navigate(guideUrl+"#exemplo-"+name);
      const result=await evalJS("document.querySelector('#g-summary').textContent");
      assert.ok(result.includes(value),name+" expected "+value);
      assert.ok(await evalJS("document.activeElement.id==='g-answer'&&document.querySelector('#g-answer').textContent.includes('exemplo fictício')"));
    }
    for(const key of ["constructor","__proto__","integrado-extra","arroz?area=20"]){
      await navigate("about:blank");
      await navigate(guideUrl+"#exemplo-"+key);
      assert.ok(await evalJS("document.querySelector('#g-result').hidden&&document.querySelector('#g-example').hidden"));
    }
    await evalJS("document.querySelector('#g-pick-arroz').click();true");
    await editField("#g-arroz-size","23");
    await evalJS("location.hash='#exemplo-integrado';true");
    await evalJS("new Promise(resolve=>requestAnimationFrame(()=>resolve(true)))");
    assert.equal(await evalJS("document.querySelector('#g-arroz-size').value"),"23");
    assert.ok(await evalJS("document.querySelector('#g-example').hidden&&document.querySelector('#g-soja')===null"));
    console.log("All seven direct examples, unrecognized keys and preservation of manual edits passed.");
    await openPage("projeto.html");
    await evalJS("document.querySelector('#g-others summary').click();true");
    const otherCrops=()=>evalJS("Array.from(document.querySelectorAll('#g-extra-crops button:not([hidden])'),x=>x.id)");
    assert.equal((await otherCrops()).length,12);
    await evalJS("document.querySelector('#g-show-crops').click();true");
    assert.equal((await otherCrops()).length,65);
    await editField("#g-crop-search","melao");
    assert.deepEqual(await otherCrops(),["g-pick-melao"]);
    await editField("#g-crop-search","melancia");
    assert.deepEqual(await otherCrops(),["g-pick-melancia"]);
    await editField("#g-crop-search","batata");
    assert.deepEqual(await otherCrops(),["g-pick-batata_doce","g-pick-batata_inglesa"]);
    await editField("#g-crop-search","caroco algodao");
    assert.deepEqual(await otherCrops(),["g-pick-algodao_caroco"]);
    await editField("#g-crop-search","pluma");
    assert.deepEqual(await otherCrops(),[]);
    await editField("#g-crop-search","Acai");
    assert.deepEqual(await otherCrops(),["g-pick-acai"]);
    assert.equal(await evalJS("document.querySelector('#g-pick-acai').click();document.activeElement.id"),"g-acai-size");
    assert.ok(await evalJS("!document.querySelector('#g-others').open&&!document.querySelector('#g-acai-week')"));
    for(const [key,v] of [["size","10"],["yield","7000"],["price","3,50"],["cost","115000"]])await editField("#g-acai-"+key,v);
    await calculateGuide();
    assert.match(await evalJS("document.querySelector('#g-summary').textContent"),/130[.]000,00/);
    await evalJS("document.querySelector('#g-acai-package').open=true;true");
    await editField("#g-acai-pack-price","50");
    const previewBox=()=>evalJS("document.querySelector('#g-acai-pack-result').textContent");
    for(const bad of ["0","-1","0,123","abc"]){
      await editField("#g-acai-pack-weight",bad);
      assert.ok(await evalJS("document.querySelector('#g-acai-pack-use').disabled&&!document.querySelector('#g-result').hidden"));
    }
    await editField("#g-acai-pack-weight","15");
    assert.match(await previewBox(),/3,33 por kg.*233[.]100,00.*233[.]333,33.*reduz.*233,33/);
    await editField("#g-acai-size","1");
    assert.match(await previewBox(),/23[.]310,00.*reduz.*23,33/);
    await editField("#g-acai-yield","");
    assert.match(await previewBox(),/Informe área e rendimento/);
    await editField("#g-acai-yield","70000");
    await evalJS("window.confirm=()=>false;true");
    await useBox("acai");
    assert.equal(await evalJS("document.querySelector('#g-acai-price').value"),"3,50");
    await evalJS("window.confirm=()=>true;true");
    await useBox("acai");
    await calculateGuide();
    assert.match(await evalJS("document.querySelector('#g-summary').textContent"),/118[.]100,00/);
    console.log("Net package weight, rounding, quote replacement and provenance passed.");
    await evalJS("document.querySelector('#g-others summary').click();true");
    await editField("#g-crop-search","milho verde");
    assert.ok(await evalJS("!document.querySelector('#g-result').hidden"));
    await evalJS("document.querySelector('#g-pick-milho_verde').click();true");
    assert.match(await evalJS("document.querySelector('#g-milho_verde').textContent"),/milho em grão.*só um ano/);
    const olderCorn=path.join(dir,"earlier-price.json");
    await fs.writeFile(olderCorn,JSON.stringify(["agrofinbr-guide-v1","demo",[
      ["milho","10.00","100.00","57.00","5000.00","unit",null,["MG","2026-12-07","conab_painel"]]],[],[],[]]));
    await openPage("projeto.html");
    await projectFile("#project-file",olderCorn,"open-project");
    const oldPrice=()=>evalJS("document.querySelector('#g-milho-price').value");
    const updateCorn=()=>evalJS("Array.from(document.querySelectorAll('#g-each button')).find(x=>x.textContent.startsWith('Atualizar preço')).click();true");
    assert.equal(await oldPrice(),"57,00");
    assert.match(await evalJS("document.querySelector('#g-each').textContent"),/2026-12-15.*57,00.*58,80/);
    await evalJS("window.confirm=()=>false;true");
    await updateCorn();
    assert.equal(await oldPrice(),"57,00");
    await evalJS("window.confirm=()=>true;true");
    await updateCorn();
    assert.equal(await oldPrice(),"58,80");
    assert.match(await evalJS("document.querySelector('#g-summary').textContent"),/8[.]800,00/);
    console.log("Crop search, kg sales, cancellation and explicit corn price revision passed.");
    await navigate("about:blank");
    await navigate(guideUrl+"#exemplo-fazenda");
    const sendSale=()=>evalJS("document.querySelector('#g-sale').click();true");
    const saleInput=key=>evalJS("document.getElementById('rc-"+key+"').value");
    await evalJS("window.confirm=()=>true;document.querySelector('#g-advanced summary').click();true");
    assert.deepEqual(await evalJS("Array.from(document.querySelector('#g-sell').options,x=>x.value)"),["soja","milho"]);
    await sendSale();
    assert.equal(await saleInput("unit"),"soja_sc60");
    assert.equal(await saleInput("qty"),"1800.00");
    assert.ok(await evalJS("document.querySelector('#rc-use').disabled"));
    assert.equal(await hedgeShortcut(),"hedge.html");
    await evalJS("window.confirm=()=>false;document.querySelector('#rc-guide-buttons button').click();true");
    assert.equal(await saleInput("lot"),"soja_1");
    await rcFields({unit:"tomate_kg"});
    assert.equal(await saleInput("unit"),"soja_sc60");
    assert.match(await rcSubmit(),/recalculado/);
    assert.match(await rcCards(),/167[.]000,00/);
    assert.match(await evalJS("document.querySelector('#rc-next').textContent"),/Milho .*2000,00 sc/);
    await evalJS("document.querySelector('#rc-next').click();true");
    assert.equal(await saleInput("source"),"milho:2027-05");
    assert.equal(await saleInput("unit"),"milho_sc60");
    assert.equal(await saleInput("market"),"60.00");
    assert.ok(await evalJS("!document.querySelector('#rc-use').disabled"));
    await rcFields({booked:"500",price:"65",date:"2027-05"});
    assert.match(await rcSubmit(),/recalculado/);
    assert.match(await rcCards(),/169[.]500,00/);
    assert.ok(await evalJS("document.querySelector('#rc-next').hidden&&document.querySelector('#rc-guide').hidden"));
    await sendSale();
    assert.match(await evalJS("document.querySelector('#rc-status').textContent"),/já conciliada/);
    assert.equal(await evalJS("document.querySelector('#rc-lines').childElementCount"),2);
    await evalJS("window.confirm=()=>true;document.querySelector('#rc-lines button').click();true");
    assert.ok(await evalJS("document.querySelector('#rc-guide').hidden"));
    await rcFields({unit:"boi_arroba"});
    assert.equal(await hedgeShortcut(),"hedge.html#BGI");
    await rcFields({unit:"tomate_kg"});
    assert.equal(await saleInput("qty"),"");
    assert.equal(await saleInput("market"),"");
    await evalJS("document.querySelector('#rc-reset').click();true");
    assert.match(await rcCards(),/169[.]500,00/);
    await navigate("about:blank");
    await navigate(guideUrl+"#exemplo-laranja-pr");
    await evalJS("window.confirm=()=>true;true");
    await sendSale();
    assert.equal(await saleInput("unit"),"laranja_t");
    assert.equal(await saleInput("qty"),"337.50");
    assert.equal(await saleInput("market"),"490.00");
    assert.ok(await evalJS("document.querySelector('#rc-use').parentElement.hidden"));
    await rcFields({source:""});
    assert.equal(await saleInput("unit"),"");
    assert.equal(await saleInput("qty"),"");
    // Allocating one cent over 12 months creates a single nonzero receipt.
    // It is not a unique shipment.
    const tinyPlan=path.join(dir,"spread-one-cent.json");
    await fs.writeFile(tinyPlan,JSON.stringify(["agrofinbr-guide-v1","demo",[
      ["tomate","1.00","1.00","0.01","0.00","total"]],[],
      ["2027-01","0.00","0.00",[["tomate","all","all"]],[],[],[]],[]]));
    await openPage("projeto.html");
    await projectFile("#project-file",tinyPlan,"open-project");
    await evalJS("window.confirm=()=>true;true");
    await sendSale();
    assert.equal(await saleInput("qty"),"");
    assert.ok(await evalJS("document.querySelector('#rc-guide').hidden"));
    console.log("Two guided sales, same-base return, unit change, prior drafts and distributed receipt safeguards passed.");
    // Verify small-width layouts and local navigation. Headless viewport
    // simulation does not replace physical-device or assistive-tech testing.
    const docPages=["atividades.html","mercado.html","hedge.html","comparar.html","continuidade.html","decisoes.html","projeto.html","painel.html","safra.html","index.html","pecuaria.html","investimentos.html","liquidez.html","maquinas.html","propriedade.html","custos.html","risco.html","planejamento.html"];
    const inventory=(await fs.readdir(path.join(__dirname,"../docs"))).filter(n=>n.endsWith(".html")).sort();
    assert.deepEqual([...docPages].sort(),inventory,"Real-browser coverage differs from site inventory");
    const marketDeepLinks=new Set();
    for(const width of [320,360,390,768,1280]){
      console.log("Starting responsive viewport "+width+"px.");
      await cdp.send("Emulation.setDeviceMetricsOverride",{width,height:850,deviceScaleFactor:1,mobile:width<=390});
      const loadTimes=[];
      for(const name of docPages){
        const local=pathToFileURL(path.join(__dirname,"../docs",name)).href;
        const started=performance.now();
        await navigate(local);
        loadTimes.push(performance.now()-started);
        const audit=await evalJS("(()=>{const ids=[...document.querySelectorAll('[id]')].map(e=>e.id);return {viewport:window.innerWidth,width:document.documentElement.clientWidth,scroll:document.documentElement.scrollWidth,duplicateIds:ids.filter((id,i)=>ids.indexOf(id)!==i),unlabelled:[...document.querySelectorAll('input:not([type=hidden]),textarea,select')].filter(e=>!(e.labels?.length||e.hasAttribute('aria-label')||e.hasAttribute('aria-labelledby'))).map(e=>e.id||e.tagName),links:[...document.querySelectorAll('a[href]')].map(e=>e.getAttribute('href')).filter(v=>!v.startsWith('https:')&&!v.startsWith('http:')&&!v.startsWith('mailto:'))}})()");
        if(width===390){
          const exposure=await evalJS(`(()=>{
            const shown=q=>[...document.querySelectorAll(q)].filter(e=>e.getClientRects().length&&!e.closest("details:not([open])"));
            const fields=shown("main input,main select,main textarea");
            return {fields:fields.length,required:fields.filter(e=>e.required&&!e.disabled).length,metrics:shown("main .metric").length};
          })()`);
          console.log("Initial exposure 390px",name,JSON.stringify(exposure));
        }
        assert.equal(audit.viewport,width,name+" viewport");
        assert.ok(audit.width>0&&audit.width<=width,name+" client width");
        assert.ok(audit.scroll<=audit.width+2,name+" page overflow "+audit.scroll+" > "+audit.width);
        assert.deepEqual(audit.duplicateIds,[],name+" duplicate IDs");
        assert.deepEqual(audit.unlabelled,[],name+" controls without labels");
        if(width===360)for(const href of audit.links){
          const [target,fragment]=href.split("#");
          const content=await fs.readFile(path.join(__dirname,"../docs",target||name),"utf8");
          if(fragment?.startsWith("ref=")){assert.ok(["safra.html","pecuaria.html","hedge.html"].includes(target));assert.equal(JSON.parse(decodeURIComponent(fragment.slice(4))).length,8);assert.ok(content.includes('id="market-reference"'));}else if(fragment?.startsWith("pam-")){
            assert.equal(target,"projeto.html");assert.match(fragment,/^pam-[a-z]+-[0-9]{1,2}-[0-9]{4}$/);
            const context={module:{exports:{}}};
            require("node:vm").runInNewContext(content.match(/<script>([\s\S]*?)<\/script>/)[1],context);
            assert.ok(Number(context.module.exports.regionalYield(...fragment.split("-").slice(1)))>0);
            assert.ok(content.includes('id="g-pam"'));
          }else if(fragment?.startsWith("preco-")){
            assert.equal(name,"mercado.html");
            assert.equal(target,"projeto.html");
            assert.match(fragment,/^preco-[a-z]+-[A-Z]{2}-conab_(painel|siagro)-[0-9]{4}-[0-9]{2}-[0-9]{2}$/);
            const context={module:{exports:{}}};
            require("node:vm").runInNewContext(content.match(/<script>([\s\S]*?)<\/script>/)[1],context);
            const [,code,state,source,...parts]=fragment.split("-");
            const key=[state,parts.join("-")];
            if(source==="conab_painel")key.push(source);
            assert.ok(Number(context.module.exports.weeklyPrice(code,key))>0);
          }else if(fragment&&target==="mercado.html")marketDeepLinks.add(fragment);else if(fragment)assert.ok(content.includes('id="'+fragment+'"'),name+" missing fragment "+href);
        }
      }
      loadTimes.sort((a,b)=>a-b);
      console.log("Responsive viewport "+width+"px: "+docPages.length+" pages, labelled controls, unique IDs and no page overflow. Local navigation median "+Math.round(loadTimes[Math.floor(loadTimes.length/2)])+" ms; maximum "+Math.round(loadTimes.at(-1))+" ms (runner-specific; includes CDP).");
    }
    // Product hashes on the market page are interpreted by its router, not HTML IDs.
    // Verify every distinct linked product in the actual document, not just its markup.
    assert.ok(marketDeepLinks.has("algodao_pluma"),"cotton deep link missing from audit");
    for(const product of marketDeepLinks){
      await navigate(pathToFileURL(path.join(__dirname,"../docs/mercado.html")).href+"#"+product);
      const isProduct=await evalJS("Array.from(document.getElementById('product').options,o=>o.value).includes("+JSON.stringify(product)+")");
      if(isProduct)await waitFor(()=>evalJS("document.getElementById('product').value==="+JSON.stringify(product)),"market deep link "+product);
      else assert.equal(await evalJS("!!document.getElementById("+JSON.stringify(product)+")"),true,"missing market section "+product);
    }
    console.log("Market activity deep links: "+marketDeepLinks.size+" reached the expected product or section.");
    await cdp.send("Emulation.clearDeviceMetricsOverride");
    const pressKey=async(key,code,virtualKey,modifiers=0)=>{
      for(const type of ["keyDown","keyUp"])await cdp.send("Input.dispatchKeyEvent",{type,key,code,windowsVirtualKeyCode:virtualKey,nativeVirtualKeyCode:virtualKey,modifiers});
    };
    // Actual Tab and Shift+Tab on every published page, not synthetic focus().
    // Initial focus traversal and body contrast are partial checks, not WCAG certification.
    for(const name of docPages){
      await navigate(pathToFileURL(path.join(__dirname,"../docs",name)).href);
      const audit=await evalJS(`(()=>{
        const luminance=rgb=>{
          const parts=rgb.match(/[\\d.]+/g).slice(0,3).map(Number).map(x=>x/255);
          const linear=parts.map(x=>x<=0.04045?x/12.92:((x+0.055)/1.055)**2.4);
          return linear[0]*0.2126+linear[1]*0.7152+linear[2]*0.0722;
        };
        const s=getComputedStyle(document.body),a=luminance(s.color),b=luminance(s.backgroundColor);
        return {contrast:(Math.max(a,b)+0.05)/(Math.min(a,b)+0.05),lang:document.documentElement.lang};
      })()`);
      assert.ok(audit.contrast>=4.5,name+" body text contrast "+audit.contrast);
      assert.ok(audit.lang.startsWith("pt"),name+" document language");
      const visited=new Set(), sequence=[];
      for(let i=0;i<4;i++){
        await cdp.send("Input.dispatchKeyEvent",{type:"keyDown",key:"Tab",code:"Tab",windowsVirtualKeyCode:9,nativeVirtualKeyCode:9});
        await cdp.send("Input.dispatchKeyEvent",{type:"keyUp",key:"Tab",code:"Tab",windowsVirtualKeyCode:9,nativeVirtualKeyCode:9});
        const focused=await evalJS(`(()=>{const e=document.activeElement,r=e.getBoundingClientRect(),s=getComputedStyle(e);
          return {tag:e.tagName,visible:r.width>0&&r.height>0&&s.visibility!=="hidden"&&s.display!=="none",key:e.id||e.getAttribute("href")||e.textContent.trim().slice(0,80),focusVisible:e.matches(":focus-visible")};
        })()`);
        assert.ok(focused.visible&&focused.focusVisible&&focused.tag!=="BODY",name+" invalid keyboard focus");
        const key=focused.tag+":"+focused.key;
        visited.add(key);sequence.push(key);
      }
      assert.equal(sequence[0],"A:skip-main",name+" skip link must be the first keyboard stop");
      assert.ok(visited.size>=3,name+" repeated keyboard focus");
      await cdp.send("Input.dispatchKeyEvent",{type:"keyDown",key:"Tab",code:"Tab",windowsVirtualKeyCode:9,nativeVirtualKeyCode:9,modifiers:8});
      await cdp.send("Input.dispatchKeyEvent",{type:"keyUp",key:"Tab",code:"Tab",windowsVirtualKeyCode:9,nativeVirtualKeyCode:9,modifiers:8});
      const back=await evalJS(`(()=>{const e=document.activeElement;return {key:e.tagName+":"+(e.id||e.getAttribute("href")||e.textContent.trim().slice(0,80)),visible:e.matches(":focus-visible")};})()`);
      assert.equal(back.key,sequence[2],name+" reverse keyboard navigation");
      assert.ok(back.visible,name+" reverse keyboard focus invisible");
      console.log("Keyboard and body contrast "+name+": "+audit.contrast.toFixed(2)+":1, four Tab steps and one Shift+Tab passed.");
    }
    console.log("Initial keyboard and body contrast coverage: "+docPages.length+" pages.");
    // Re-enter clean pages at desktop and narrow mobile widths; exercise
    // the actual keyboard activation and the next sequential focus target.
    for(const width of [320,1280]){
      await cdp.send("Emulation.setDeviceMetricsOverride",{width,height:850,deviceScaleFactor:1,mobile:width===320});
      for(const name of docPages){
        await navigate("about:blank");
        await navigate(pathToFileURL(path.join(__dirname,"../docs",name)).href);
        await pressKey("Tab","Tab",9);
        const skip=await evalJS(`(()=>{const e=document.getElementById("skip-main"),r=e.getBoundingClientRect(),s=getComputedStyle(e);return {active:document.activeElement===e,visible:e.matches(":focus-visible")&&s.clipPath==="none"&&r.width>20&&r.height>15&&r.left>=0&&r.right<=innerWidth+1,label:e.textContent.trim()};})()`);
        assert.ok(skip.active&&skip.visible&&skip.label==="Ir para o conteúdo principal",name+" visible first skip link "+width);
        await pressKey("Enter","Enter",13);
        await waitFor(()=>evalJS("document.activeElement.id==='conteudo-principal'"),name+" main heading focus");
        await pressKey("Tab","Tab",9);
        assert.ok(await evalJS("document.activeElement!==document.body&&!document.activeElement.closest('nav')&&document.activeElement.id!=='skip-main'"),name+" did not bypass navigation");
      }
      console.log("Skip navigation: "+docPages.length+" pages at "+width+"px passed.");
    }
    await cdp.send("Emulation.clearDeviceMetricsOverride");
    // Fragment-driven screens must not discard a selected product/quote.
    await navigate(pathToFileURL(path.join(__dirname,"../docs/mercado.html")).href+"#soja");
    await waitFor(()=>evalJS("document.getElementById('product').value==='soja'"),"soy selection before skip");
    await evalJS("document.getElementById('skip-main').focus();true");
    await pressKey("Enter","Enter",13);
    assert.ok(await evalJS("location.hash==='#soja'&&document.getElementById('product').value==='soja'&&document.activeElement.id==='conteudo-principal'"),"market selection after skip");
    for(const [file,row] of [
      ["safra",["milho","MG","BRL/sc60kg","producer","weekly","local","2026-11-30","60"]],
      ["pecuaria",["boi","MG","BRL/@","producer","weekly","local","2026-11-30","300"]],
      ["hedge",["boi","BGIF27","BRL/@","future_settlement","daily","b3","2026-12-04","310"]]
    ]){
      const hash=fragment(...row);
      await navigate(pathToFileURL(path.join(__dirname,"../docs/"+file+".html")).href+hash);
      if(file==="safra")await evalJS("document.getElementById('unit').value='sc';document.getElementById('unit').dispatchEvent(new Event('change',{bubbles:true}));true");
      if(file==="hedge")await evalJS("document.getElementById('contract').value='BGI';document.getElementById('contract').dispatchEvent(new Event('change',{bubbles:true}));true");
      await waitFor(()=>evalJS("!document.getElementById('market-reference').hidden&&!document.getElementById('market-reference-apply').disabled"),file+" quote before skip");
      await evalJS("document.getElementById('skip-main').focus();true");
      await pressKey("Enter","Enter",13);
      assert.ok(await evalJS("location.hash==="+JSON.stringify(hash)+"&&document.activeElement.id==='conteudo-principal'&&!document.getElementById('market-reference').hidden&&!document.getElementById('market-reference-apply').disabled"),file+" quote after skip");
    }
    console.log("Skip navigation preserves four fragment-driven product/reference contexts.");
    // Generate a synthetic offline page with the actual Python builder, even
    // when remote DERAL/SIDRA servers are unavailable. Do not use real data.
    const offlinePath=path.join(dir,"synthetic-market-offline.html");
    const rootDir=path.resolve(__dirname,"..");
    const generator=[
      "from pathlib import Path",
      "import sys",
      "from scripts.build_market_offline import render_local_market",
      "template=Path('docs/mercado.html').read_text(encoding='utf-8')",
      "history=['agrofinbr-market-v1',[['boi','PR','BRL/@','producer','monthly','deral',[['2020-01-31','100'],['2020-02-29','110']]]]]",
      "ipca=['agrofinbr-ipca-v1',[['2020-01','100'],['2020-02','110']]]",
      "Path(sys.argv[1]).write_text(render_local_market(template,history,ipca,as_of='2020-03-01'),encoding='utf-8')"
    ].join("\n");
    const generated=spawnSync("python",["-c",generator,offlinePath],{cwd:rootDir,env:{...process.env,PYTHONPATH:path.join(rootDir,"src")},encoding:"utf8",timeout:30000});
    assert.equal(generated.status,0,"Synthetic offline viewer generation failed: "+(generated.stderr||generated.error||""));
    await navigate("about:blank");
    await navigate(pathToFileURL(offlinePath).href+"#boi");
    await waitFor(()=>evalJS("!document.getElementById('offline-banner').hidden&&document.getElementById('offline-description').textContent.includes('2 observações DERAL')"),"synthetic offline data render");
    assert.ok(await evalJS("document.querySelector('meta[http-equiv=Content-Security-Policy]').content.includes(\"connect-src 'none'\")"),"offline connect policy");
    await evalJS("document.getElementById('skip-main').focus();true");
    await pressKey("Enter","Enter",13);
    assert.ok(await evalJS("document.activeElement.id==='conteudo-principal'&&location.hash==='#boi'&&document.getElementById('product').value==='boi'&&!document.getElementById('offline-banner').hidden"),"offline skip and data retention");
    await evalJS("document.getElementById('market-type').value='deral';document.getElementById('market-level').value='producer';document.getElementById('market-level').dispatchEvent(new Event('change'));true");
    assert.ok(await evalJS("!document.getElementById('export-history').disabled&&JSON.parse(document.getElementById('series').value)[5]==='deral'"));
    const offlineDownloads=path.join(dir,"offline-downloads");
    await fs.mkdir(offlineDownloads);
    await cdp.send("Page.setDownloadBehavior",{behavior:"allow",downloadPath:offlineDownloads});
    await evalJS("document.getElementById('export-history').click();true");
    const offlineCSV=await waitFor(async()=>{try{return await fs.readFile(path.join(offlineDownloads,"agrofinbr-historico-nominal.csv"),"utf8");}catch{return null;}},"offline DERAL nominal download");
    assert.equal(offlineCSV,"\uFEFFproduct;market;unit;kind;frequency;source;date;price\r\n"+
      "boi;PR;BRL/@;producer;monthly;deral;2020-01-31;100\r\n"+
      "boi;PR;BRL/@;producer;monthly;deral;2020-02-29;110\r\n");
    await editField("#unit-cost","105");
    assert.match(await evalJS("document.querySelector('#cost-answer').textContent"),/5,00 .*1 de 2 .*50,00%/);
    await editField("#unit-cost","105000,009");
    assert.match(await evalJS("document.querySelector('#cost-answer').textContent"),/Informe um custo/);
    const packageFile=path.join(dir,"evaluation-market.html");
    const pack=spawnSync("python",["-c",[
      "from pathlib import Path",
      "import sys",
      "from build_evaluation import market_bundle",
      "Path(sys.argv[1]).write_text(market_bundle()[0],encoding='utf-8')"
    ].join("\n"),packageFile],{cwd:rootDir,env:{...process.env,PYTHONPATH:[path.join(rootDir,"src"),path.join(rootDir,"scripts")].join(path.delimiter)},timeout:30000});
    assert.equal(pack.status,0,String(pack.stderr));
    await navigate(pathToFileURL(packageFile).href+"#frango_resfriado");
    await waitFor(()=>evalJS("document.getElementById('archive-status').textContent.includes('integral carregado')"),"offline CEPEA archive");
    assert.ok(await evalJS("document.querySelector('meta[http-equiv=Content-Security-Policy]').content.includes(\"connect-src 'none'\")"));
    console.log("Offline CEPEA archive verified from the evaluation package with network policy blocked.");
    console.log("Synthetic generated offline market viewer: data, nominal download, CSP and keyboard shortcut passed.");

  } finally {
    if (cdp) cdp.close();
    if (browser && browser.exitCode === null) {
      browser.kill();
      await Promise.race([new Promise(resolve => browser.once("exit", resolve)), pause(3000)]);
      if (browser.exitCode === null) browser.kill("SIGKILL");
    }
    await fs.rm(dir, {recursive: true, force: true, maxRetries: 3, retryDelay: 200});
  }
}

main().catch(error => {
  console.error(error.stack || error.message);
  process.exitCode = 1;
});
