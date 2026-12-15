// Offline AMOVFLY causal energy forecast pilot. Requires Node.js 18+.
// Usage: node scripts/amovfly_causal_forecast.cjs /authorized/AMOVFLY-Dataset
const fs=require('node:fs');
const path=require('node:path');
const crypto=require('node:crypto');
function parseFlight(s){
  const lines=s.trimEnd().split(/\r?\n/), header=lines.shift().split(",");
  const ix=["time","battery_voltage","battery_current"].map(k=>header.indexOf(k));if(ix.some(i=>i<0))throw Error("Missing required column");
  const t=[],p=[],e=[];let origin;
  for(const line of lines){const row=line.split(",");if(row.length!==header.length||ix.some(i=>!row[i].trim()))throw Error("Invalid row");const [a,v,c]=ix.map(i=>Number(row[i]));if(![a,v,c,v*c].every(Number.isFinite)||v<=0||c<0)throw Error("Invalid measurement");if(origin===undefined)origin=a;const x=a-origin,i=t.length;if(i&&x<=t[i-1])throw Error("Non-increasing time");t.push(x);p.push(v*c);e.push(i?e[i-1]+(x-t[i-1])*(p[i]+p[i-1])/7200:0);}
  if(t.length<2)throw Error("Too few samples");return {t,p,e};
}
function integralAt(f,x,limit=f.t.length-1){
  if(x<f.t[0]||x>f.t[limit])throw Error("Out of range");let lo=0,hi=limit;
  while(lo<hi){let mid=Math.floor((lo+hi+1)/2);if(f.t[mid]<=x)lo=mid;else hi=mid-1;}
  if(x===f.t[lo])return f.e[lo];let dt=x-f.t[lo],v=f.p[lo]+(f.p[lo+1]-f.p[lo])*dt/(f.t[lo+1]-f.t[lo]);return f.e[lo]+dt*(f.p[lo]+v)/7200;
}
function metrics(err){let n=err.length;if(!n)throw Error("No windows");return {n,mae_wh:err.reduce((a,b)=>a+Math.abs(b),0)/n,rmse_wh:Math.sqrt(err.reduce((a,b)=>a+b*b,0)/n),bias_wh:err.reduce((a,b)=>a+b,0)/n};}
function evaluate(train,test){
 const mean=3600*train.reduce((s,f)=>s+f.e.at(-1),0)/train.reduce((s,f)=>s+f.t.at(-1),0);
 const results=[];
 for(const h of [10,30,60]){
  const errors={train_constant:[],instantaneous:[],trailing_10s:[]};let next=10;
  for(let i=0;i<test.t.length;i++){const t=test.t[i];if(t<next)continue;if(t+h>test.t.at(-1))break;
   const actual=integralAt(test,t+h)-test.e[i];
   const trail=3600*(test.e[i]-integralAt(test,t-10,i))/10;
   for(const [k,p] of Object.entries({train_constant:mean,instantaneous:test.p[i],trailing_10s:trail}))errors[k].push(p*h/3600-actual);
   next=t+h;
  }
  results.push({horizon_s:h,models:Object.fromEntries(Object.entries(errors).map(([k,v])=>[k,metrics(v)]))});
 }
 return {train_mean_w:mean,results};
}
function selfTest(){
 const f=parseFlight("time,battery_voltage,battery_current\n"+Array.from({length:121},(_,i)=>`${i},10,2`).join("\n"));if(Math.abs(integralAt(f,2.5)-50/3600)>1e-12)throw Error("Integration fixture failed");
 if(evaluate([f],f).results.some(x=>Object.values(x.models).some(y=>y.mae_wh>1e-12)))throw Error("Constant fixture failed");
 const g=parseFlight("time,battery_voltage,battery_current\n0,10,1\n1,10,3\n2,10,5");if(Math.abs(integralAt(g,.5)-7.5/3600)>1e-12)throw Error("Linear fixture failed");
 let rejected=false;try{parseFlight("time,battery_voltage,battery_current\n0,10,1\n0,10,2")}catch{rejected=true}if(!rejected)throw Error("Timestamp fixture failed");
}
selfTest();
if(process.argv[2]==='--self-test'){console.log('PASS');process.exit(0);}
if(!process.argv[2])throw Error('Provide authorized local dataset root');
const manifest=JSON.parse(fs.readFileSync(path.join(__dirname,'../evidence/amovfly_byte_audit_20261215.json'),'utf8'));
const flights={};
for(const m of manifest.records){const raw=fs.readFileSync(path.join(process.argv[2],m.path));if(raw.length!==m.bytes||crypto.createHash('sha256').update(raw).digest('hex')!==m.sha256)throw Error('Manifest mismatch: '+m.path);const f=parseFlight(raw.toString('utf8'));if(f.t.length!==m.rows||Math.abs(f.e.at(-1)-m.energy_wh)>1e-8)throw Error('Prior integral mismatch');flights[m.speed_setting]=f;}
console.log(JSON.stringify({revision:manifest.revision,...evaluate([flights[2],flights[4],flights[6]],flights[8])},null,2));
