"use strict";
const $=id=>document.getElementById(id);
let methodInfo={},runModels=new Map(),animationJob=null,checkpoints=[];
let nonce="",current=null,job=null,run=null,model=null,edited=true,sourceDirty=false,history=[],timer=null,submitted=new Map();
const message=x=>{$("status").textContent=x};
async function api(path,body){
  const init=body===undefined?{}:{method:"POST",headers:{"Content-Type":"application/json","X-Aether-Session":nonce},body:JSON.stringify(body)};
  const r=await fetch("/api/v1"+path,init);
  if(!r.ok){const e=await r.json();throw Error(typeof e.detail==="string"?e.detail:JSON.stringify(e.detail))}
  return r.json();
}
function edit(){edited=true;message("Model edited — displayed run is historical");if(run?.trace)showSummary(run,runModels.get(current),true)}
function sync(){if(sourceDirty){model=JSON.parse($("model").value);sourceDirty=false}return model}
function source(){ sourceDirty=false;$("model").value=JSON.stringify(model,null,2);edit();variables();forms();}
function variables(){
  $("variables").replaceChildren();
  model.variables.forEach((v,i)=>{
    const box=document.createElement("div");box.className="variable";
    for(const key of ["id","name","kind","lower","upper","scale","unit","initial"]){
      const label=document.createElement("label");label.textContent=key;
      const field=document.createElement(key==="kind"?"select":"input");field.setAttribute("aria-label",key);
      if(key==="kind"){for(const k of ["continuous","integer","binary"]){const o=document.createElement("option");o.value=k;o.textContent=k;field.append(o)}}
      if(["lower","upper","scale","initial"].includes(key)){field.type="number";field.step="any"}
      field.value=v[key]??"";
      field.addEventListener("change",()=>{if(sourceDirty){fail(Error("Validate edited JSON before editing forms"));return}v[key]=field.type==="number"?(field.value===""?null:Number(field.value)):field.value;$("model").value=JSON.stringify(model,null,2);edit();forms()});
      label.append(field);box.append(label);
    }$("variables").append(box)
  })
}
async function validate(){
  sync();const snapshot=JSON.stringify(model);const r=await api("/models/validate",model);
  if(sourceDirty||JSON.stringify(model)!==snapshot)throw Error("Model changed during validation; validate the current revision");
  methodInfo=r.methods;$("dimensions").textContent=JSON.stringify(r.dimensions,null,2);
  $("method").replaceChildren();
  const auto=document.createElement("option");auto.value="auto";auto.textContent="auto";$("method").append(auto);
  for(const [k,v] of Object.entries(r.methods)){if(v.available){const o=document.createElement("option");o.value=k;o.textContent=k;$("method").append(o)}}
  $("errors").textContent="";variables();forms();showOptions();return r;
}
function download(name,data,type="application/json"){
  const url=URL.createObjectURL(new Blob([data],{type})),a=document.createElement("a");a.href=url;a.download=name;a.click();URL.revokeObjectURL(url)
}
async function start(kind,weighted=false){
  if(job)throw Error("A run is already active");
  const selected=$("method").value;
  sync();const prev=submitted.get(model.id);if(prev&&JSON.stringify(model)!==prev.raw&&model.revision<=prev.revision){model.revision=prev.revision+1;source()}
  await validate();
  if([...$("method").options].some(o=>o.value===selected))$("method").value=selected;
  else throw Error("Previously selected method is not compatible; select an available method");
  const seed=Number($("seed").value);if(!Number.isSafeInteger(seed)||seed<0)throw Error("Browser seed must be a nonnegative safe integer");
  const request={method_id:$("method").value,max_evaluations:Number($("budget").value),max_iterations:Number($("iterations").value),max_constraint_evaluations:Number($("constraintbudget").value),options:JSON.parse($("methodoptions").value),time_seconds:Number($("seconds").value),seed};
  const values=$("values").value.split(",").map(Number);
  const options=kind==="pareto"?(weighted?{weights:JSON.parse($("weights").value),scales:JSON.parse($("scales").value)}:{epsilons:values}):kind==="sweep"?{parameter:$("parameter").value,values}:kind==="compare"?{methods:$("comparemethods").value.split(",").map(x=>x.trim()).filter(Boolean)}:{};
  if(kind!=="solve"){if($("totalevals").value!=="")options.total_evaluations=Number($("totalevals").value);if($("totalseconds").value!=="")options.total_seconds=Number($("totalseconds").value)}
  const created=await api("/jobs",{model,request,kind,options});runModels.set(created.id,JSON.parse(JSON.stringify(model)));
  submitted.set(model.id,{raw:JSON.stringify(model),revision:model.revision});job=created.id;current=job;edited=false;$("interactive").hidden=true;$("experimentview").hidden=true;clearInterval(timer);timer=null;$("figure").hidden=true;$("canvas").querySelector("p").hidden=false;$("termination").textContent=$("candidate").textContent=$("claim").textContent="—";$("result").textContent=$("experiment").textContent=$("event").textContent="";$("download").disabled=true;run=null;
  showSummary(null,model,false);$("cancel").disabled=false;message("Running");await poll()
}
async function poll(){
  if(!job)return;
  const s=await api("/jobs/"+job);
  if(s.state==="running"){setTimeout(()=>poll().catch(fail),300);return}
  job=null;$("cancel").disabled=true;
  message(s.state+(edited?" — historical model":""));
  if(s.kind==="animation"){
    $("animationresult").textContent=JSON.stringify(s.result??{state:s.state,error:s.error},null,2);
    if(s.state==="finished"){animationJob=s.id;$("animationmp4").disabled=s.result.status!=="mp4_verified";$("animationframes").disabled=false;$("animationmanifest").disabled=false}
    return
  }
  if(s.kind==="sweep")await refreshCheckpoints();
  if(s.kind==="sensitivity"){$("sensitivityresult").textContent=JSON.stringify(s.result??{error:s.error,state:s.state},null,2);return}
  if(s.state!=="finished"){$("errors").textContent=s.error||s.state;if(!s.result)return}
  run=s.result;history.push({id:current,kind:s.kind,run});const entry=document.createElement("option");entry.value=current;entry.textContent=s.kind+" · "+current; $("history").append(entry);$("history").value=current;$("download").disabled=false;
  if(s.kind!=="solve"){$("experiment").textContent=JSON.stringify(run,null,2);experimentView(run);showSummary(null,runModels.get(current),edited);$("summarytermination").textContent=s.state+" experiment";return}
  $("termination").textContent=run.termination;$("candidate").textContent=run.candidate_state;$("claim").textContent=run.claim;
  showSummary(run,runModels.get(current),edited);$("result").textContent=JSON.stringify({...run,trace:undefined},null,2);
  $("timeline").max=Math.max(0,run.trace.length-1);$("timeline").value=0;showEvent();await render()
}
function showEvent(){ $("event").textContent=JSON.stringify(run?.trace?.[Number($("timeline").value)]??null,null,2)}
async function render(){
  if(!current||!run||!run.trace)return;
  const id=current,url="/api/v1/jobs/"+id+"/plot?"+plotQuery("svg");
  const r=await fetch(url);if(current!==id)return;if(!r.ok)throw Error("Figure unavailable for this model");
  const blob=await r.blob();if(current!==id)return;
  const img=$("figure");if(img.src.startsWith("blob:"))URL.revokeObjectURL(img.src);
  img.src=URL.createObjectURL(blob);img.hidden=false;$("canvas").querySelector("p").hidden=true
}
function fail(e){$("errors").textContent=String(e);message("Action failed")}
const bind=(id,fn)=>$(id).addEventListener("click",()=>Promise.resolve().then(fn).catch(fail));
bind("blank",async()=>{model={schema_version:"1.0",id:"new-model",revision:1,title:"New model",variables:[{id:"x0",name:"x0",kind:"continuous",lower:null,upper:null}],objectives:[{id:"f",sense:"min",kind:"linear",coefficients:[1]}],linear_rows:[]};source();await validate();message("New model ready")});
bind("add",()=>{sync();const i=model.variables.length;model.variables.push({id:"x"+i,name:"x"+i,kind:"continuous",lower:null,upper:null});for(const o of model.objectives){if(Array.isArray(o.coefficients))o.coefficients.push(0);if(o.kind==="quadratic"){o.matrix.forEach(r=>r.push(0));o.matrix.push(Array(i+1).fill(0))}}for(const r of model.linear_rows||[]){if(Array.isArray(r.coefficients))r.coefficients.push(0)}source()});
bind("load",async()=>{model=await api("/examples/"+$("gallery").value);source();await validate()});
bind("validate",async()=>{await validate();message("Model validated")});
bind("solve",()=>start("solve"));bind("pareto",()=>start("pareto"));bind("sweep",()=>start("sweep"));
bind("cancel",async()=>{if(job)await api("/jobs/"+job+"/cancel",{})});
bind("refresh",render);bind("save",()=>download("model.json",JSON.stringify(sync(),null,2)));
bind("download",()=>{if(run)download("result.json",JSON.stringify(run,null,2))});
bind("exportplot",async()=>{if(current){const r=await fetch("/api/v1/jobs/"+current+"/plot?"+plotQuery("svg"));if(!r.ok)throw Error("Plot unavailable");download("figure.svg",await r.text(),"image/svg+xml")}});
$("model").addEventListener("input",()=>{sourceDirty=true;edit()});$("timeline").addEventListener("input",showEvent);
$("import").addEventListener("change",async e=>{try{const f=e.target.files[0];if(f.size>8*1024*1024)throw Error("Import too large");model=JSON.parse(await f.text());source();await validate()}catch(err){fail(err)}});
(async()=>{nonce=(await api("/session")).nonce;for(const id of await api("/examples")){const o=document.createElement("option");o.value=id;o.textContent=id;$("gallery").append(o)}model=await api("/examples/"+$("gallery").value);source();await validate();await refreshCheckpoints();message("Ready")})().catch(fail);

function control(box,name,value,convert,change,options){
 const l=document.createElement("label");l.textContent=name;const a=document.createElement(options?"select":"input");a.setAttribute("aria-label",name);
 if(options)for(const k of options){const o=document.createElement("option");o.value=k;o.textContent=k;a.append(o)}
 a.value=value??"";a.addEventListener("change",()=>{try{if(sourceDirty)throw Error("Validate edited JSON before editing forms");change(convert(a.value));$("model").value=JSON.stringify(model,null,2);edit();forms()}catch(e){fail(e)}});l.append(a);box.append(l);
}
const str=x=>x;
const num=x=>{if(x.trim()==="")return null;const n=Number(x);if(!Number.isFinite(n))throw Error("Finite number required");return n};
const json=x=>JSON.parse(x);
function panel(parent,title,remove){
 const d=document.createElement("div");d.className="editcard";const h=document.createElement("strong");h.textContent=title;d.append(h);const b=document.createElement("button");b.textContent="Remove";b.addEventListener("click",()=>{if(sourceDirty){fail(Error("Validate edited JSON first"));return}remove();source()});d.append(b);parent.append(d);return d
}
function forms(){
 if(!model)return;for(const id of ["objectives","rows","params"])$(id).replaceChildren();
 for(const [i,o] of model.objectives.entries()){
  const b=panel($("objectives"),o.id,()=>{if(model.objectives.length<=1){fail(Error("At least one objective required"));return}model.objectives.splice(i,1)});
  control(b,"ID",o.id,str,v=>o.id=v);control(b,"Sense",o.sense,str,v=>o.sense=v,["min","max"]);
  control(b,"Type",o.kind,str,v=>{o.kind=v;o.coefficients=v==="expression"?[]:model.variables.map(()=>0);o.matrix=v==="quadratic"?model.variables.map(()=>model.variables.map(()=>0)):[];o.expression=v==="expression"?"0":null},["linear","quadratic","expression"]);
  if(o.kind==="expression")control(b,"Expression",o.expression,str,v=>o.expression=v);
  else control(b,"Coefficients (JSON)",JSON.stringify(o.coefficients),json,v=>o.coefficients=v);
  if(o.kind==="quadratic")control(b,"Symmetric matrix (JSON)",JSON.stringify(o.matrix),json,v=>o.matrix=v);
  control(b,"Constant",o.constant??0,num,v=>o.constant=v);control(b,"Unit",o.unit??"",str,v=>o.unit=v);
 }
 for(const type of ["linear_rows","nonlinear_rows"])for(const [i,r] of (model[type]||[]).entries()){
  const b=panel($("rows"),type+" · "+r.id,()=>model[type].splice(i,1));
  control(b,"ID",r.id,str,v=>r.id=v);if(type==="linear_rows")control(b,"Coefficients (dense or sparse JSON)",JSON.stringify(r.coefficients),json,v=>r.coefficients=v);else control(b,"Expression",r.expression,str,v=>r.expression=v);
  for(const k of ["lower","upper","scale"])control(b,k,r[k]??(k==="scale"?1:null),num,v=>r[k]=v);
  control(b,"Unit",r.unit??"",str,v=>r.unit=v);
 }
 for(const [k,v] of Object.entries(model.parameters||{})){
  const b=panel($("params"),k,()=>delete model.parameters[k]);control(b,"Value",v,num,x=>model.parameters[k]=x)
 }
}
function nextid(prefix,ids){let i=0;while(ids.includes(prefix+i))i++;return prefix+i}
bind("addobj",()=>{sync();model.objectives.push({id:nextid("f",model.objectives.map(x=>x.id)),kind:"linear",sense:"min",coefficients:model.variables.map(()=>0)});source()});
for(const [id,type] of [["addlin","linear_rows"],["addnonlin","nonlinear_rows"]])bind(id,()=>{sync();model[type]??=[];const rid=nextid("r",[...(model.linear_rows||[]),...(model.nonlinear_rows||[])].map(x=>x.id));model[type].push({id:rid,lower:null,upper:0,...(type==="linear_rows"?{coefficients:model.variables.map(()=>0)}:{expression:"0"})});source()});
bind("addparam",()=>{sync();model.parameters??={};model.parameters[nextid("p",[...Object.keys(model.parameters),...model.variables.map(x=>x.id)])]=0;source()});
bind("pause",()=>{clearInterval(timer);timer=null});
bind("play",()=>{clearInterval(timer);if(!run?.trace?.length)return;if($("reducedmotion").checked){message("Manual timeline enabled");return}const slider=$("timeline");slider.value=0;showEvent();timer=setInterval(()=>{if(Number(slider.value)>=Number(slider.max)){clearInterval(timer);timer=null;return}slider.value=Number(slider.value)+1;showEvent()},Number($("speed").value))});
bind("inspect",async()=>{if(job)throw Error("Wait for active job");const h=history.find(x=>x.id===$("history").value);if(!h)return;current=h.id;run=h.run;edited=true;$("interactive").hidden=true;$("experimentview").hidden=true;message("Historical run · "+h.id);$("figure").hidden=true;$("canvas").querySelector("p").hidden=false;if(h.kind==="solve"){showSummary(run,runModels.get(current),true);$("termination").textContent=run.termination;$("candidate").textContent=run.candidate_state;$("claim").textContent=run.claim;$("result").textContent=JSON.stringify({...run,trace:undefined},null,2);$("timeline").max=Math.max(0,run.trace.length-1);$("timeline").value=0;showEvent();await render()}else{$("termination").textContent=$("candidate").textContent=$("claim").textContent="—";$("result").textContent="";$("experiment").textContent=JSON.stringify(run,null,2);experimentView(run)}});
bind("archive",async()=>{if(!current)throw Error("No run selected");const r=await fetch("/api/v1/jobs/"+current+"/project");if(!r.ok)throw Error("No scalar project available");const url=URL.createObjectURL(await r.blob()),a=document.createElement("a");a.href=url;a.download="aether-run.zip";a.click();URL.revokeObjectURL(url)});
$("project").addEventListener("change",async e=>{try{if(job)throw Error("Wait for active job");const f=e.target.files[0];if(!f||f.size>64*1024*1024)throw Error("Invalid archive size");const r=await fetch("/api/v1/projects/import",{method:"POST",headers:{"X-Aether-Session":nonce},body:f});if(!r.ok)throw Error("Archive rejected");const x=await r.json();model=x.model;source();await validate();current=null;run=x.result;showSummary(run,model,true);$("download").disabled=false;$("termination").textContent=run.termination;$("candidate").textContent=run.candidate_state;$("claim").textContent=run.claim+" (historical; not recertified)";$("result").textContent=JSON.stringify({...run,trace:undefined},null,2);$("figure").hidden=true;$("canvas").querySelector("p").hidden=false;$("timeline").max=Math.max(0,run.trace.length-1);$("timeline").value=0;showEvent();message(x.warning)}catch(err){fail(err)}});

function plotQuery(format){
 const q=new URLSearchParams({kind:$("plot").value,format});
 if($("plotaxes").value.trim()){q.set("axes",$("plotaxes").value.trim());q.set("fixed",$("plotfixed").value)}
 return q.toString()
}
async function downloadResponse(r,name){if(!r.ok)throw Error("Export unavailable");const url=URL.createObjectURL(await r.blob()),a=document.createElement("a");a.href=url;a.download=name;a.click();URL.revokeObjectURL(url)}
let tablePreview=null;
$("csvfile").addEventListener("change",async e=>{try{
 tablePreview=null;$("applycsv").disabled=true;$("csvpreview").textContent="";
 const file=e.target.files[0];if(!file||file.size>7*1024*1024)throw Error("CSV exceeds browser import cap");
 tablePreview=await api("/tables/preview",{csv:await file.text()});
 $("csvpreview").textContent=JSON.stringify(tablePreview,null,2);$("applycsv").disabled=false;
}catch(err){fail(err)}});
bind("applycsv",async()=>{if(!tablePreview||job)throw Error("No validated table or active run");model=tablePreview.model;source();await validate();tablePreview=null;$("applycsv").disabled=true;message("Validated coefficient table applied")});
bind("exportcsv",async()=>downloadResponse(await fetch("/api/v1/tables/export",{method:"POST",headers:{"Content-Type":"application/json","X-Aether-Session":nonce},body:JSON.stringify(sync())}),"model.csv"));
bind("relax",async()=>{if(job)throw Error("Wait for active job");const x=await api("/models/relax",sync());model=x;source();await validate();message("Explicit continuous relaxation opened; original model hash preserved in derivation")});
bind("audit",async()=>{const point=JSON.parse($("auditpoint").value);$("auditresult").textContent=JSON.stringify(await api("/derivatives/audit",{model:sync(),point}),null,2)});
bind("compare",()=>start("compare"));bind("weighted",()=>start("pareto",true));
bind("publication",async()=>{if(!current)throw Error("No run selected");await downloadResponse(await fetch("/api/v1/jobs/"+current+"/publication"),"publication.zip")});
bind("exportpng",async()=>{if(!current)throw Error("No run selected");await downloadResponse(await fetch("/api/v1/jobs/"+current+"/plot?"+plotQuery("png")),"figure.png")});
$("reducedmotion").checked=window.matchMedia("(prefers-reduced-motion: reduce)").matches;
$("reducedmotion").addEventListener("change",()=>{clearInterval(timer);timer=null});
let chart=null,zoom=1,pan=[0,0],drag=null,chartPoints=[];
const graph=$("dataplot"),ctx=graph.getContext("2d");
const finite=x=>typeof x==="number"&&Number.isFinite(x);
function range(a){let lo=Math.min(...a),hi=Math.max(...a);if(lo===hi){lo-=1;hi+=1}return [lo,hi]}
function axesContext(c,width,height,xr,yr,xlabel,ylabel){
 c.clearRect(0,0,width,height);c.fillStyle="#f5f8fa";c.fillRect(0,0,width,height);
 const left=65,right=width-24,top=24,bottom=height-50;
 const X=x=>left+(x-xr[0])/(xr[1]-xr[0])*(right-left);
 const Y=y=>bottom-(y-yr[0])/(yr[1]-yr[0])*(bottom-top);
 c.font="12px system-ui";c.fillStyle="#172a38";c.strokeStyle="#b9c9d0";
 for(let i=0;i<=4;i++){const x=xr[0]+(xr[1]-xr[0])*i/4,y=yr[0]+(yr[1]-yr[0])*i/4;
  c.beginPath();c.moveTo(X(x),top);c.lineTo(X(x),bottom);c.moveTo(left,Y(y));c.lineTo(right,Y(y));c.stroke();
  c.fillText(x.toPrecision(3),X(x)-15,bottom+17);c.fillText(y.toPrecision(3),4,Y(y)+4)}
 c.fillText(xlabel,left,bottom+36);c.fillText(ylabel,left,14);
 return {X,Y,left,right,top,bottom}
}
function displayRange(r,p){const mid=(r[0]+r[1])/2+p*(r[1]-r[0]);const half=(r[1]-r[0])/2/zoom;return [mid-half,mid+half]}
function drawChart(){
 if(!chart)return;const d=chart,points=[];let xr,yr,xlabel,ylabel;
 if(d.dimension===2){xr=range(d.x);yr=range(d.y);[xlabel,ylabel]=d.axis_labels}
 else if(d.dimension===1){xr=range(d.x);const z=d.z.filter(finite);yr=range(z.length?z:[0,1]);xlabel=d.axis_labels[0];ylabel="Objective "+d.objective_unit;d.x.forEach((x,i)=>{if(finite(d.z[i]))points.push({x,y:d.z[i],text:"x="+x+" objective="+d.z[i]+" feasible="+d.feasible[i],color:d.feasible[i]?"#087f71":"#637b92"})})}
 else if(d.kind==="convergence"){d.events.forEach(e=>{if(finite(e.objective))points.push({x:e.seq,y:e.objective,text:e.kind+" #"+e.seq+" objective="+e.objective,color:e.kind==="incumbent"?"#087f71":e.kind==="accepted_iterate"?"#a14a15":"#637b92"})});xr=range(points.length?points.map(p=>p.x):[0,1]);yr=range(points.length?points.map(p=>p.y):[0,1]);xlabel="Recorded sequence";ylabel="Objective "+d.objective_unit}
 else if(d.kind==="solution"){if(d.candidate)d.candidate.x.forEach((y,i)=>points.push({x:i,y,text:d.variables[i].id+" = "+y+" "+d.variables[i].unit,color:"#087f71"}));xr=range(points.length?points.map(p=>p.x):[0,1]);yr=range(points.length?points.map(p=>p.y):[0,1]);xlabel="Variable index";ylabel="Decision (original units)"}
 else return;
 const a=axesContext(ctx,graph.width,graph.height,displayRange(xr,pan[0]),displayRange(yr,pan[1]),xlabel,ylabel);
 ctx.save();ctx.beginPath();ctx.rect(a.left,a.top,a.right-a.left,a.bottom-a.top);ctx.clip();
 if(d.dimension===2){const z=d.z.flat().filter(finite),zrange=range(z.length?z:[0,1]);const dx=d.x.length>1?d.x[1]-d.x[0]:1,dy=d.y.length>1?d.y[1]-d.y[0]:1;
  d.y.forEach((y,j)=>d.x.forEach((x,i)=>{const v=d.z[j][i],ok=d.feasible[j][i];if(!finite(v))ctx.fillStyle="#d6dbe0";else if(d.kind==="feasible-region")ctx.fillStyle=ok?"#a1dac8":"#e4e9ec";else{const t=(v-zrange[0])/(zrange[1]-zrange[0]);ctx.fillStyle="hsl("+String(210-165*t)+" 64% 67%)"}if(d.discrete_axes?.some(Boolean)){ctx.beginPath();ctx.arc(a.X(x),a.Y(y),4,0,Math.PI*2);ctx.fill()}else{ctx.fillRect(a.X(x-dx/2),a.Y(y+dy/2),Math.abs(a.X(x+dx/2)-a.X(x-dx/2))+1,Math.abs(a.Y(y-dy/2)-a.Y(y+dy/2))+1)}points.push({x,y,text:xlabel+"="+x.toPrecision(5)+"; "+ylabel+"="+y.toPrecision(5)+"; objective="+(v??"invalid")+"; feasible="+ok,grid:true})}));
  if(d.geometry?.vertices?.length){ctx.strokeStyle="#075b50";ctx.lineWidth=2;ctx.beginPath();d.geometry.vertices.forEach(([x,y],i)=>i?ctx.lineTo(a.X(x),a.Y(y)):ctx.moveTo(a.X(x),a.Y(y)));if(d.geometry.kind==="polygon")ctx.closePath();ctx.stroke()}
  for(const e of d.events){if(e.x?.length===2&&["evaluation","accepted_iterate","incumbent"].includes(e.kind))points.push({x:e.x[0],y:e.x[1],text:e.kind+" #"+e.seq,color:e.kind==="accepted_iterate"?"#a14a15":"#38576c"})}
  if(d.candidate)points.push({x:d.candidate.x[0],y:d.candidate.x[1],text:"Verified feasible candidate",color:"#101b28",marker:true})
 }
 for(const p of points){if(p.grid)continue;ctx.fillStyle=p.color;ctx.beginPath();ctx.arc(a.X(p.x),a.Y(p.y),p.marker?6:3,0,Math.PI*2);ctx.fill()}
 ctx.restore();chartPoints=points.map(p=>({...p,px:a.X(p.x),py:a.Y(p.y)}));$("plottooltip").textContent="Actual data only · "+(d.render_evaluations??d.events?.length??points.length)+" samples/events. Gray grid = invalid; feasible-region green = feasible.";
}
bind("inspectplot",async()=>{if(!current||!run?.trace)throw Error("Select a scalar run");chart=await api("/jobs/"+current+"/data?"+plotQuery("svg"));zoom=1;pan=[0,0];$("interactive").hidden=false;drawChart()});
bind("zoomplus",()=>{zoom=Math.min(32,zoom*1.5);drawChart()});bind("zoomminus",()=>{zoom=Math.max(.5,zoom/1.5);drawChart()});bind("zoomreset",()=>{zoom=1;pan=[0,0];drawChart()});
function localPoint(e,c){const r=c.getBoundingClientRect();return [(e.clientX-r.left)*c.width/r.width,(e.clientY-r.top)*c.height/r.height]}
graph.addEventListener("wheel",e=>{e.preventDefault();zoom=Math.max(.5,Math.min(32,zoom*(e.deltaY<0?1.2:1/1.2)));drawChart()},{passive:false});
graph.addEventListener("pointerdown",e=>{drag=localPoint(e,graph);graph.setPointerCapture(e.pointerId)});
graph.addEventListener("pointerup",()=>drag=null);graph.addEventListener("pointercancel",()=>drag=null);
graph.addEventListener("pointermove",e=>{const [x,y]=localPoint(e,graph);if(drag){pan[0]-=(x-drag[0])/(graph.width-90)/zoom;pan[1]+=(y-drag[1])/(graph.height-74)/zoom;drag=[x,y];drawChart();return}let nearest=null,dist=Infinity;for(const p of chartPoints){const d=(p.px-x)**2+(p.py-y)**2;if(d<dist){dist=d;nearest=p}}if(nearest)$("plottooltip").textContent=nearest.text});
let experimentItems=[],experimentPoints=[];
function experimentView(result){
 const c=$("experimentplot"),g=c.getContext("2d"),select=$("experimentpoint");select.replaceChildren();experimentItems=[];experimentPoints=[];
 let xlabel="Run index",ylabel="Objective";
 if(result.kind==="pareto"){
  xlabel="Original objective 1";ylabel="Original objective 2";
  experimentItems=result.points.map((p,i)=>({label:"Configuration "+i,detail:p,xy:p.original_feasibility.state==="feasible"?p.original_feasibility.objective_values:null,nd:result.nondominated.includes(i)}));
 }else if(result.kind==="sweep"){
  xlabel=result.parameter??"Ordered grid index";
  experimentItems=result.runs.map((p,i)=>({label:"Scenario "+i+" · "+JSON.stringify(p.coordinates),detail:p,xy:p.result?.candidate_state==="feasible"?[p.coordinate??i,p.result.candidate.objective_values[0]]:null,nd:true}));
 }else if(result.kind==="compare"){
  experimentItems=result.runs.map((p,i)=>({label:p.method+" · "+p.termination,detail:p,xy:p.candidate_state==="feasible"?[i,p.candidate.objective_values[0]]:null,nd:true}));
 }
 const good=experimentItems.filter(p=>p.xy?.every(finite));const a=axesContext(g,c.width,c.height,range(good.length?good.map(p=>p.xy[0]):[0,1]),range(good.length?good.map(p=>p.xy[1]):[0,1]),xlabel,ylabel);
 experimentItems.forEach((p,i)=>{const o=document.createElement("option");o.value=i;o.textContent=p.label+(p.xy?"":" · no feasible value");select.append(o);if(!p.xy)return;const x=a.X(p.xy[0]),y=a.Y(p.xy[1]);g.fillStyle=p.nd?"#087f71":"#9d826b";g.beginPath();g.arc(x,y,5,0,Math.PI*2);g.fill();experimentPoints.push({x,y,i})});
 $("experimentview").hidden=false;showExperiment();
}
function showExperiment(){const item=experimentItems[Number($("experimentpoint").value)];$("experimentdetail").textContent=item?JSON.stringify(item.detail,null,2):"No observed runs"}
$("experimentpoint").addEventListener("change",showExperiment);
$("experimentplot").addEventListener("click",e=>{const [x,y]=localPoint(e,$("experimentplot"));let best=null,dist=Infinity;for(const p of experimentPoints){const d=(p.x-x)**2+(p.y-y)**2;if(d<dist){best=p;dist=d}}if(best){$("experimentpoint").value=best.i;showExperiment()}});

function showOptions(){$("optionhelp").textContent=JSON.stringify(methodInfo[$("method").value]?.options??{},null,2)}
$("method").addEventListener("change",showOptions);

function showSummary(result,sourceModel,historical){
 const modelLabel=sourceModel?sourceModel.id+" r"+sourceModel.revision:"—";
 $("summarymodel").textContent=modelLabel+(historical?" · historical":"");
 $("summarytermination").textContent=result?.termination??"—";
 $("summarycandidate").textContent=result?.candidate_state??"—";
 $("summaryclaim").textContent=result?.claim??"—";
 $("summaryobjective").textContent=result?.candidate?.objective_values?.map((v,i)=>String(v)+" "+(sourceModel?.objectives?.[i]?.unit??"")).join("; ")??"—";
 const makeTable=(id,head,rows)=>{
   const el=$(id);el.replaceChildren();if(!rows.length)return;
   const table=document.createElement("table"),thead=document.createElement("thead"),tr=document.createElement("tr");
   head.forEach(label=>{const th=document.createElement("th");th.textContent=label;th.scope="col";tr.append(th)});thead.append(tr);table.append(thead);
   const body=document.createElement("tbody");rows.slice(0,250).forEach(row=>{const tr=document.createElement("tr");row.forEach(value=>{const td=document.createElement("td");td.textContent=value??"—";tr.append(td)});body.append(tr)});table.append(body);el.append(table);if(rows.length>250){const notice=document.createElement("p");notice.textContent="Showing 250 of "+rows.length+" rows; publication export retains complete data.";el.append(notice)}
 };
 makeTable("decisiontable",["Variable","Value","Unit"],result?.candidate?.x?.map((v,i)=>[sourceModel?.variables?.[i]?.id??i,v,sourceModel?.variables?.[i]?.unit])??[]);
 makeTable("residualtable",["Constraint","Side","Activity","Limit","Violation","Tolerance","State"],(result?.feasibility?.rows??[]).map(r=>[r.id,r.side,r.value,r.limit,r.violation,r.tolerance,r.passed?"Pass":"Violation"]));
}
bind("exportdata",async()=>{if(!current||!run?.trace)throw Error("Select a scalar run");download("plot-data.json",JSON.stringify(await api("/jobs/"+current+"/data?"+plotQuery("svg")),null,2))});
bind("sensitivity",async()=>{if(!current||job)throw Error("Select a completed LP");const x=await api("/jobs/"+current+"/sensitivity",{row:$("sensitivityrow").value,side:$("sensitivityside").value,delta:Number($("sensitivitydelta").value)});job=x.id;$("cancel").disabled=false;message("Running sensitivity");await poll()});

async function refreshCheckpoints(){
 const selected=$("checkpointlist").value;checkpoints=await api("/checkpoints");
 const select=$("checkpointlist");select.replaceChildren();
 for(const c of checkpoints){const o=document.createElement("option");o.value=c.id;o.textContent=(c.model_id??c.id)+" · "+c.state+" · "+(c.completed??0)+"/"+(c.total??"?");select.append(o)}
 if(checkpoints.some(c=>c.id===selected))select.value=selected;
 showCheckpoint();
}
function showCheckpoint(){
 const c=checkpoints.find(x=>x.id===$("checkpointlist").value);
 $("checkpointinfo").textContent=c?JSON.stringify(c,null,2):"No saved sweeps";
 $("checkpointresume").disabled=!!job||!c?.can_resume;
}
$("checkpointlist").addEventListener("change",showCheckpoint);
bind("checkpointrefresh",refreshCheckpoints);
bind("checkpointresume",async()=>{
 if(job)throw Error("A run is already active");
 const c=checkpoints.find(x=>x.id===$("checkpointlist").value);if(!c?.can_resume)throw Error("Checkpoint unavailable");
 const created=await api("/checkpoints/"+c.id+"/resume",{});
 model=created.model;source();
 runModels.set(created.id,JSON.parse(JSON.stringify(model)));job=created.id;current=job;run=null;edited=false;
 $("interactive").hidden=true;$("experimentview").hidden=true;$("figure").hidden=true;$("canvas").querySelector("p").hidden=false;
 clearInterval(timer);timer=null;$("result").textContent=$("experiment").textContent=$("event").textContent="";
 $("termination").textContent=$("candidate").textContent=$("claim").textContent="—";$("download").disabled=true;
 showSummary(null,model,false);$("cancel").disabled=false;$("checkpointresume").disabled=true;message("Resuming saved sweep");
 try{await validate()}catch(e){fail(e)}await poll()
});
bind("animate",async()=>{
 if(job||!current||!run)throw Error("Select a recorded run and wait for active jobs");
 const options={fps:Number($("animationfps").value),duration:Number($("animationduration").value),resolution:$("animationresolution").value};
 if(!run.trace){if($("experimentview").hidden||!experimentItems.length)throw Error("Select an experiment child");options.child=Number($("experimentpoint").value)}
 const created=await api("/jobs/"+current+"/animation",options);
 animationJob=null;for(const id of ["animationmp4","animationframes","animationmanifest"])$(id).disabled=true;
 $("animationresult").textContent="Rendering recorded events locally…";job=created.id;$("cancel").disabled=false;message("Rendering animation");await poll()
});
for(const [id,format,name] of [["animationmp4","mp4","trajectory.mp4"],["animationframes","frames","frames.zip"],["animationmanifest","manifest","manifest.json"]]){
 bind(id,()=>{if(!animationJob)throw Error("No completed animation");const a=document.createElement("a");a.href="/api/v1/jobs/"+animationJob+"/animation?format="+format;a.download=name;a.click()})
}
