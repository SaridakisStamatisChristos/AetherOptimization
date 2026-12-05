"use strict";
const $=id=>document.getElementById(id);
let nonce="",current=null,job=null,run=null,model=null,edited=true,sourceDirty=false,history=[],timer=null,submitted=new Map();
const message=x=>{$("status").textContent=x};
async function api(path,body){
  const init=body===undefined?{}:{method:"POST",headers:{"Content-Type":"application/json","X-Aether-Session":nonce},body:JSON.stringify(body)};
  const r=await fetch("/api/v1"+path,init);
  if(!r.ok){const e=await r.json();throw Error(typeof e.detail==="string"?e.detail:JSON.stringify(e.detail))}
  return r.json();
}
function edit(){edited=true;message("Model edited — displayed run is historical");}
function sync(){if(sourceDirty){model=JSON.parse($("model").value);sourceDirty=false}return model}
function source(){ sourceDirty=false;$("model").value=JSON.stringify(model,null,2);edit();variables();forms();}
function variables(){
  $("variables").replaceChildren();
  model.variables.forEach((v,i)=>{
    const box=document.createElement("div");box.className="variable";
    for(const key of ["id","name","kind","lower","upper","scale","unit","initial"]){
      const label=document.createElement("label");label.textContent=key;
      const field=document.createElement(key==="kind"?"select":"input");
      if(key==="kind"){for(const k of ["continuous","integer","binary"]){const o=document.createElement("option");o.value=k;o.textContent=k;field.append(o)}}
      if(["lower","upper","scale","initial"].includes(key)){field.type="number";field.step="any"}
      field.value=v[key]??"";
      field.addEventListener("change",()=>{if(sourceDirty){fail(Error("Validate edited JSON before editing forms"));return}v[key]=field.type==="number"?(field.value===""?null:Number(field.value)):field.value;$("model").value=JSON.stringify(model,null,2);edit();forms()});
      label.append(field);box.append(label);
    }$("variables").append(box)
  })
}
async function validate(){
  sync();const r=await api("/models/validate",model);
  $("method").replaceChildren();
  const auto=document.createElement("option");auto.value="auto";auto.textContent="auto";$("method").append(auto);
  for(const [k,v] of Object.entries(r.methods)){if(v.available){const o=document.createElement("option");o.value=k;o.textContent=k;$("method").append(o)}}
  $("errors").textContent="";variables();forms();return r;
}
function download(name,data,type="application/json"){
  const url=URL.createObjectURL(new Blob([data],{type})),a=document.createElement("a");a.href=url;a.download=name;a.click();URL.revokeObjectURL(url)
}
async function start(kind){
  if(job)throw Error("A run is already active");
  const selected=$("method").value;
  sync();const prev=submitted.get(model.id);if(prev&&JSON.stringify(model)!==prev.raw&&model.revision<=prev.revision){model.revision=prev.revision+1;source()}
  await validate();
  if([...$("method").options].some(o=>o.value===selected))$("method").value=selected;
  const seed=Number($("seed").value);if(!Number.isSafeInteger(seed)||seed<0)throw Error("Browser seed must be a nonnegative safe integer");
  const request={method_id:$("method").value,max_evaluations:Number($("budget").value),time_seconds:Number($("seconds").value),seed};
  const values=$("values").value.split(",").map(Number);
  const options=kind==="pareto"?{epsilons:values}:kind==="sweep"?{parameter:$("parameter").value,values}:{};
  const created=await api("/jobs",{model,request,kind,options});
  submitted.set(model.id,{raw:JSON.stringify(model),revision:model.revision});job=created.id;current=job;edited=false;clearInterval(timer);timer=null;$("figure").hidden=true;$("canvas").querySelector("p").hidden=false;$("termination").textContent=$("candidate").textContent=$("claim").textContent="—";$("result").textContent=$("experiment").textContent=$("event").textContent="";$("download").disabled=true;run=null;
  $("cancel").disabled=false;message("Running");await poll()
}
async function poll(){
  if(!job)return;
  const s=await api("/jobs/"+job);
  if(s.state==="running"){setTimeout(()=>poll().catch(fail),300);return}
  job=null;$("cancel").disabled=true;
  message(s.state+(edited?" — historical model":""));
  if(s.state!=="finished"){$("errors").textContent=s.error||s.state;return}
  run=s.result;history.push({id:current,kind:s.kind,run});const entry=document.createElement("option");entry.value=current;entry.textContent=s.kind+" · "+current; $("history").append(entry);$("history").value=current;$("download").disabled=false;
  if(s.kind!=="solve"){$("experiment").textContent=JSON.stringify(run,null,2);return}
  $("termination").textContent=run.termination;$("candidate").textContent=run.candidate_state;$("claim").textContent=run.claim;
  $("result").textContent=JSON.stringify({...run,trace:undefined},null,2);
  $("timeline").max=Math.max(0,run.trace.length-1);$("timeline").value=0;showEvent();await render()
}
function showEvent(){ $("event").textContent=JSON.stringify(run?.trace?.[Number($("timeline").value)]??null,null,2)}
async function render(){
  if(!current||!run||!run.trace)return;
  const url="/api/v1/jobs/"+current+"/plot?kind="+encodeURIComponent($("plot").value)+"&format=svg";
  const r=await fetch(url);if(!r.ok)throw Error("Figure unavailable for this model");
  const img=$("figure");if(img.src.startsWith("blob:"))URL.revokeObjectURL(img.src);
  img.src=URL.createObjectURL(await r.blob());img.hidden=false;$("canvas").querySelector("p").hidden=true
}
function fail(e){$("errors").textContent=String(e);message("Action failed")}
const bind=(id,fn)=>$(id).addEventListener("click",()=>Promise.resolve().then(fn).catch(fail));
bind("blank",()=>{model={schema_version:"1.0",id:"new-model",revision:1,title:"New model",variables:[{id:"x0",name:"x0",kind:"continuous",lower:null,upper:null}],objectives:[{id:"f",sense:"min",kind:"linear",coefficients:[1]}],linear_rows:[]};source()});
bind("add",()=>{sync();const i=model.variables.length;model.variables.push({id:"x"+i,name:"x"+i,kind:"continuous",lower:null,upper:null});for(const o of model.objectives){if(Array.isArray(o.coefficients))o.coefficients.push(0);if(o.kind==="quadratic"){o.matrix.forEach(r=>r.push(0));o.matrix.push(Array(i+1).fill(0))}}for(const r of model.linear_rows||[]){if(Array.isArray(r.coefficients))r.coefficients.push(0)}source()});
bind("load",async()=>{model=await api("/examples/"+$("gallery").value);source();await validate()});
bind("validate",async()=>{await validate();message("Model validated")});
bind("solve",()=>start("solve"));bind("pareto",()=>start("pareto"));bind("sweep",()=>start("sweep"));
bind("cancel",async()=>{if(job)await api("/jobs/"+job+"/cancel",{})});
bind("refresh",render);bind("save",()=>download("model.json",JSON.stringify(sync(),null,2)));
bind("download",()=>{if(run)download("result.json",JSON.stringify(run,null,2))});
bind("exportplot",async()=>{if(current){const r=await fetch("/api/v1/jobs/"+current+"/plot?kind="+encodeURIComponent($("plot").value)+"&format=svg");if(!r.ok)throw Error("Plot unavailable");download("figure.svg",await r.text(),"image/svg+xml")}});
$("model").addEventListener("input",()=>{sourceDirty=true;edit()});$("timeline").addEventListener("input",showEvent);
$("import").addEventListener("change",async e=>{try{const f=e.target.files[0];if(f.size>8*1024*1024)throw Error("Import too large");model=JSON.parse(await f.text());source();await validate()}catch(err){fail(err)}});
(async()=>{nonce=(await api("/session")).nonce;for(const id of await api("/examples")){const o=document.createElement("option");o.value=id;o.textContent=id;$("gallery").append(o)}model=await api("/examples/"+$("gallery").value);source();await validate();message("Ready")})().catch(fail);

function control(box,name,value,convert,change,options){
 const l=document.createElement("label");l.textContent=name;const a=document.createElement(options?"select":"input");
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
bind("play",()=>{clearInterval(timer);if(!run?.trace?.length)return;const slider=$("timeline");slider.value=0;showEvent();timer=setInterval(()=>{if(Number(slider.value)>=Number(slider.max)){clearInterval(timer);timer=null;return}slider.value=Number(slider.value)+1;showEvent()},200)});
bind("inspect",async()=>{if(job)throw Error("Wait for active job");const h=history.find(x=>x.id===$("history").value);if(!h)return;current=h.id;run=h.run;edited=true;message("Historical run · "+h.id);$("figure").hidden=true;$("canvas").querySelector("p").hidden=false;if(h.kind==="solve"){$("termination").textContent=run.termination;$("candidate").textContent=run.candidate_state;$("claim").textContent=run.claim;$("result").textContent=JSON.stringify({...run,trace:undefined},null,2);$("timeline").max=Math.max(0,run.trace.length-1);$("timeline").value=0;showEvent();await render()}else{$("termination").textContent=$("candidate").textContent=$("claim").textContent="—";$("result").textContent="";$("experiment").textContent=JSON.stringify(run,null,2)}});
bind("archive",async()=>{if(!current)throw Error("No run selected");const r=await fetch("/api/v1/jobs/"+current+"/project");if(!r.ok)throw Error("No scalar project available");const url=URL.createObjectURL(await r.blob()),a=document.createElement("a");a.href=url;a.download="aether-run.zip";a.click();URL.revokeObjectURL(url)});
$("project").addEventListener("change",async e=>{try{if(job)throw Error("Wait for active job");const f=e.target.files[0];if(!f||f.size>64*1024*1024)throw Error("Invalid archive size");const r=await fetch("/api/v1/projects/import",{method:"POST",headers:{"X-Aether-Session":nonce},body:f});if(!r.ok)throw Error("Archive rejected");const x=await r.json();model=x.model;source();await validate();current=null;run=x.result;$("download").disabled=false;$("termination").textContent=run.termination;$("candidate").textContent=run.candidate_state;$("claim").textContent=run.claim+" (historical; not recertified)";$("result").textContent=JSON.stringify({...run,trace:undefined},null,2);$("figure").hidden=true;$("canvas").querySelector("p").hidden=false;$("timeline").max=Math.max(0,run.trace.length-1);$("timeline").value=0;showEvent();message(x.warning)}catch(err){fail(err)}});
