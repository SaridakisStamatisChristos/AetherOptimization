"use strict";
const $=id=>document.getElementById(id);
let nonce="",current=null,job=null,run=null,model=null,edited=true;
const message=x=>{$("status").textContent=x};
async function api(path,body){
  const init=body===undefined?{}:{method:"POST",headers:{"Content-Type":"application/json","X-Aether-Session":nonce},body:JSON.stringify(body)};
  const r=await fetch("/api/v1"+path,init);
  if(!r.ok){const e=await r.json();throw Error(typeof e.detail==="string"?e.detail:JSON.stringify(e.detail))}
  return r.json();
}
function edit(){edited=true;message("Model edited — displayed run is historical");}
function sync(){model=JSON.parse($("model").value);return model}
function source(){ $("model").value=JSON.stringify(model,null,2);edit();variables();}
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
      field.addEventListener("change",()=>{v[key]=field.type==="number"?(field.value===""?null:Number(field.value)):field.value;$("model").value=JSON.stringify(model,null,2);edit()});
      label.append(field);box.append(label);
    }$("variables").append(box)
  })
}
async function validate(){
  sync();const r=await api("/models/validate",model);
  $("method").replaceChildren();
  const auto=document.createElement("option");auto.value="auto";auto.textContent="auto";$("method").append(auto);
  for(const [k,v] of Object.entries(r.methods)){if(v.available){const o=document.createElement("option");o.value=k;o.textContent=k;$("method").append(o)}}
  $("errors").textContent="";variables();return r;
}
function download(name,data,type="application/json"){
  const url=URL.createObjectURL(new Blob([data],{type})),a=document.createElement("a");a.href=url;a.download=name;a.click();URL.revokeObjectURL(url)
}
async function start(kind){
  if(job)throw Error("A run is already active");
  const selected=$("method").value;
  await validate();
  if([...$("method").options].some(o=>o.value===selected))$("method").value=selected;
  const request={method_id:$("method").value,max_evaluations:Number($("budget").value),time_seconds:Number($("seconds").value),seed:Number($("seed").value)};
  const values=$("values").value.split(",").map(Number);
  const options=kind==="pareto"?{epsilons:values}:kind==="sweep"?{parameter:$("parameter").value,values}:{};
  const created=await api("/jobs",{model,request,kind,options});
  job=created.id;current=job;edited=false;
  $("cancel").disabled=false;message("Running");await poll()
}
async function poll(){
  if(!job)return;
  const s=await api("/jobs/"+job);
  if(s.state==="running"){setTimeout(()=>poll().catch(fail),300);return}
  job=null;$("cancel").disabled=true;
  message(s.state+(edited?" — historical model":""));
  if(s.state!=="finished"){$("errors").textContent=s.error||s.state;return}
  run=s.result;$("download").disabled=false;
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
$("model").addEventListener("input",edit);$("timeline").addEventListener("input",showEvent);
$("import").addEventListener("change",async e=>{try{const f=e.target.files[0];if(f.size>8*1024*1024)throw Error("Import too large");model=JSON.parse(await f.text());source();await validate()}catch(err){fail(err)}});
(async()=>{nonce=(await api("/session")).nonce;for(const id of await api("/examples")){const o=document.createElement("option");o.value=id;o.textContent=id;$("gallery").append(o)}model=await api("/examples/"+$("gallery").value);source();await validate();message("Ready")})().catch(fail);
