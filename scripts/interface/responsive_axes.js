function chartSize(svg,axis,redraw){
 const width=Math.max(200,Math.min(700,svg.clientWidth||window.innerWidth-64));
 const left=Math.ceil(Math.max(...axis.ticks.map(v=>formatAxisTick(v).length))*7.9)+10;
 svg.setAttribute("viewBox","0 0 "+width+" "+svg.viewBox.baseVal.height);
 svg.setAttribute("font-size","13");
 if(typeof ResizeObserver!=="undefined"){
  svg.redraw=redraw;
  svg.layoutWidth=width;
  if(!svg.layoutObserver){
   svg.layoutObserver=new ResizeObserver(()=>{
    if(svg.clientWidth&&svg.childElementCount&&Math.max(200,Math.min(700,svg.clientWidth))!==svg.layoutWidth)svg.redraw();
   });
   svg.layoutObserver.observe(svg);
  }
 }
 return {width,left,right:width-12};
}
