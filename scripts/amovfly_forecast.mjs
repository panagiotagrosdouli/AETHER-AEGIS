// Node.js 18+; use an authorized checkout of the pinned AMOVFLY data.
import {readFileSync} from "node:fs";
import {createHash} from "node:crypto";
import {join} from "node:path";
const definitions=[
  {
    "altitude_setting": 10,
    "speed_setting": 2,
    "blob": "ce4bc1da322fc86121c8439733290de3efd21fd7",
    "split": "train",
    "path": "FAFS/FAFS/UavY_P0A10S2_1.csv"
  },
  {
    "altitude_setting": 10,
    "speed_setting": 4,
    "blob": "edbe2ebbd3c070bff2658ddd145b41eeba4e6952",
    "split": "train",
    "path": "FAFS/FAFS/UavY_P0A10S4_1.csv"
  },
  {
    "altitude_setting": 10,
    "speed_setting": 6,
    "blob": "3b778138b22e35aaac3ed82bf30e1d126f91a1b1",
    "split": "train",
    "path": "FAFS/FAFS/UavY_P0A10S6_1.csv"
  },
  {
    "altitude_setting": 10,
    "speed_setting": 8,
    "blob": "00ee6fb6482dab94ac93b0697e8046151e5aa9ea",
    "split": "evaluation",
    "path": "FAFS/FAFS/UavY_P0A10S8_1.csv"
  },
  {
    "altitude_setting": 20,
    "speed_setting": 2,
    "blob": "bed91fc310be46d7138fcaa8897405b57ec63746",
    "split": "evaluation",
    "path": "FAFS/FAFS/UavY_P0A20S2_1.csv"
  },
  {
    "altitude_setting": 20,
    "speed_setting": 4,
    "blob": "717c53a6e48ca9e08c1469c3ea3698fa06b6a91d",
    "split": "evaluation",
    "path": "FAFS/FAFS/UavY_P0A20S4_1.csv"
  },
  {
    "altitude_setting": 20,
    "speed_setting": 6,
    "blob": "43f6714041333896aa1270d5296bcbe0923994d1",
    "split": "evaluation",
    "path": "FAFS/FAFS/UavY_P0A20S6_1.csv"
  },
  {
    "altitude_setting": 20,
    "speed_setting": 8,
    "blob": "64fd48730eea0810aae374dcc468a0cc764f5998",
    "split": "evaluation",
    "path": "FAFS/FAFS/UavY_P0A20S8_1.csv"
  }
];
function parseFlight(raw) {
  const lines=raw.trim().split(/\r?\n/);
  const h=lines.shift().replace(/^\uFEFF/,"").split(",");
  const indexes=["time","battery_voltage","battery_current"].map(k=>h.indexOf(k));
  if(indexes.some(i=>i<0)||new Set(h).size!==h.length)throw Error("Invalid header");
  const points=[];let area=0;
  for(const line of lines){
    const row=line.split(",");
    if(row.length!==h.length||indexes.some(i=>!row[i].trim()))throw Error("Invalid row");
    const [t,v,a]=indexes.map(i=>Number(row[i]));
    if(![t,v,a,v*a].every(Number.isFinite)||v<=0||a<0)throw Error("Invalid measurement");
    const p=v*a,previous=points[points.length-1];
    if(previous){
      if(t<=previous.t)throw Error("Timestamp not strictly increasing");
      area+=(t-previous.t)*(p+previous.p)/7200;
    }
    points.push({t,p,area});
  }
  if(points.length<2)throw Error("Insufficient samples");
  return points;
}

function areaAt(points,t,last=points.length-1){
  if(t<points[0].t||t>points[last].t)throw Error("Timestamp out of available support");
  let lo=0,hi=last;
  while(lo<hi){const mid=Math.floor((lo+hi)/2);if(points[mid].t<t)lo=mid+1;else hi=mid;}
  const b=points[lo];
  if(b.t===t)return b.area;
  const a=points[lo-1],dt=t-a.t,p=a.p+(b.p-a.p)*dt/(b.t-a.t);
  return a.area+dt*(a.p+p)/7200;
}

function fit(flights){
  let wh=0,s=0;
  for(const points of flights){
    const a=points[0],b=points[points.length-1];wh+=b.area;s+=b.t-a.t;
  }
  if(!(s>0))throw Error("No training support");
  return 3600*wh/s;
}

function forecast(points,meanPower,horizon=10){
  if(!Number.isFinite(meanPower)||meanPower<0||!Number.isFinite(horizon)||horizon<=0)throw Error("Invalid forecast configuration");
  let next=points[0].t+horizon;const windows=[];
  for(let i=0;i<points.length;i++){
    const p=points[i];
    if(p.t<next)continue;
    if(p.t+horizon>points[points.length-1].t)break;
    const pastWh=p.area-areaAt(points,p.t-horizon,i);
    windows.push({start_s:p.t,end_s:p.t+horizon,actual:areaAt(points,p.t+horizon)-p.area,
      pooled:meanPower*horizon/3600,instantaneous:p.p*horizon/3600,trailing:pastWh});
    next=p.t+horizon;
  }
  return windows;
}

function summarize(windows){
  if(!windows.length)throw Error("No evaluation windows");
  const n=windows.length, metrics={};
  for(const method of ["pooled","instantaneous","trailing"]){
    const errors=windows.map(w=>w[method]-w.actual);
    metrics[method]={mae_wh:errors.reduce((s,e)=>s+Math.abs(e),0)/n,
      rmse_wh:Math.sqrt(errors.reduce((s,e)=>s+e*e,0)/n),
      bias_wh:errors.reduce((s,e)=>s+e,0)/n,
      underprediction_fraction:errors.filter(e=>e<0).length/n};
  }
  return {windows:n,metrics};
}

function selfTest(){
  const check=(condition,label)=>{if(!condition)throw Error("Self-test failed: "+label);};
  const csv=(powers)=>"time,battery_voltage,battery_current\n"+powers.map((p,i)=>`${i*10},10,${p/10}`).join("\n");
  const flat=parseFlight(csv([100,100,100,100]));
  check(Math.abs(flat[3].area-100*30/3600)<1e-12,"trapezoid");
  const windows=forecast(flat,fit([flat]));
  check(windows.length===2&&summarize(windows).metrics.trailing.mae_wh<1e-12,"constant power and disjoint windows");
  const ramp=parseFlight(csv([0,100,200,300]));
  check(Math.abs(areaAt(ramp,5)-25*5/3600)<1e-12,"interpolation");
  const a=forecast(ramp,100)[0],b=forecast(parseFlight(csv([0,100,1000,1000])),100)[0];
  check(a.pooled===b.pooled&&a.instantaneous===b.instantaneous&&a.trailing===b.trailing&&a.actual!==b.actual,"future perturbation cannot alter prediction");
  let rejected=false;try{parseFlight("time,battery_voltage,battery_current\n0,10,1\n0,10,1");}catch{rejected=true;}
  check(rejected,"duplicate timestamp rejection");
  return 5;
}
if(process.argv[2]==="--self-test"){console.log(selfTest()+" checks passed");}
else{
 const root=process.argv[2];if(!root)throw Error("Usage: node scripts/amovfly_forecast.mjs DATASET_ROOT or --self-test");
 const flights=definitions.map(def=>{const bytes=readFileSync(join(root,def.path));const sha=createHash("sha1").update("blob "+bytes.length+"\0").update(bytes).digest("hex");if(sha!==def.blob)throw Error("Blob mismatch "+def.path);return {def,points:parseFlight(bytes.toString("utf8"))};});
 const meanPower=fit(flights.filter(x=>x.def.split==="train").map(x=>x.points));
 const perFlight=flights.map(({def,points})=>({...def,rows:points.length,duration_s:points.at(-1).t-points[0].t,total_wh:points.at(-1).area,...(def.split==="evaluation"?summarize(forecast(points,meanPower)):{})}));
 const windows=flights.filter(x=>x.def.split==="evaluation").flatMap(x=>forecast(x.points,meanPower));
 console.log(JSON.stringify({training_pooled_power_w:meanPower,flights:perFlight,evaluation_micro:summarize(windows)},null,2));
}
