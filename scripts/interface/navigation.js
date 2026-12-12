(()=>{
 const id=k=>document.getElementById(k);
 const heading=id("conteudo-principal"),drawer=id("nav-drawer");
 id("skip-main").addEventListener("click",e=>{
  if(e.ctrlKey||e.metaKey||e.shiftKey||e.altKey)return;
  e.preventDefault();heading.focus({preventScroll:true});heading.scrollIntoView();
 });
 const wide=matchMedia("(min-width:960px)");
 const groups=[...drawer.querySelectorAll("details")];
 function closeMenus(){
  groups.forEach(g=>g.open=false);
  drawer.open=wide.matches;
 }
 closeMenus();
 wide.addEventListener("change",closeMenus);
 groups.forEach(g=>g.addEventListener("toggle",()=>{
  if(g.open)groups.forEach(other=>{if(other!==g)other.open=false;});
 }));
 document.addEventListener("click",e=>{
  if(!drawer.contains(e.target)||e.target.closest("a"))closeMenus();
 });
 document.addEventListener("focusin",e=>{if(!drawer.contains(e.target))closeMenus();});
 drawer.addEventListener("keydown",e=>{
  if(e.key!=="Escape")return;
  const group=groups.find(g=>g.open);
  if(group){group.open=false;group.querySelector("summary").focus();}
  else if(!wide.matches){drawer.open=false;drawer.querySelector("summary").focus();}
 });

 // Keep the original nodes, inputs and event listeners when changing tasks.
 const panels=[...document.querySelectorAll("main>[data-task]")];
 if(panels.length){
  const choices=document.createElement("div");
  choices.className="task-choices";
  choices.setAttribute("role","group");
  choices.setAttribute("aria-label","Escolha o que deseja fazer");
  const first=panels[0];
  first.before(choices);
  const tasks=[...new Set(panels.map(p=>p.dataset.task))];
  function select(task){
   for(const panel of panels)panel.toggleAttribute("data-rest",!!task&&panel.dataset.task!==task);
   for(const button of choices.children)button.setAttribute("aria-pressed",String(task===button.value));
  }
  for(const key of [...tasks,""]){
   const btn=document.createElement("button");
   btn.type="button";btn.value=key;btn.textContent=key||"Ver tudo";
   btn.addEventListener("click",()=>select(key));
   choices.append(btn);
  }
  function reveal(node){
   const panel=node?.closest("[data-task]");
   if(panel?.hasAttribute("data-rest"))select(panel.dataset.task);
   for(let n=node?.parentElement;n;n=n.parentElement)if(n.tagName==="DETAILS")n.open=true;
  }
  function follow(){
   let node;
   try{node=id(decodeURIComponent(location.hash.slice(1)));}catch{return;}
   if(!node)return;
   reveal(node);node.scrollIntoView();
  }
  select(tasks[0]);follow();
  window.addEventListener("hashchange",follow);
  document.addEventListener("click",e=>{
   const a=e.target.closest("a");
   if(a?.getAttribute("href")?.startsWith("#"))reveal(id(a.hash.slice(1)));
  });
  document.addEventListener("invalid",e=>reveal(e.target),true);
  document.addEventListener("input",e=>{if(e.target.closest("#milkdetail"))reveal(e.target);});
  document.addEventListener("agro-show",e=>{reveal(e.target);e.target.scrollIntoView();});
 }
})();
