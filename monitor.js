// Only the daily counters survive a panel remount. Samples stay in memory.
const day=t=>new Date(t).toDateString()
const start=n=>n.turnStart||n.rounds?.[0]?.start||n.start
export function attention(n){
 if(n.prompt)return n.prompt
 if(n.botAsk)return n.botAsk
 if(n.status==='waiting'||n.status==='blocked')return {kind:n.status,time:n.last}
 if(n.status!=='running')return
 const log=n.logs.find(l=>l.time>=start(n)&&(
  ['awaiting_approval','awaiting_input','waiting_for_approval'].includes(l.state)||
  (l.state==='running'&&/^(request_user_input(_async)?|question|askuserquestion|ask_user_question)$/i.test(l.name))))
 if(log)return {kind:'waiting',time:log.time,name:log.name}
}
export function monitor(storage){
 let stats
 try{stats=JSON.parse(storage.getItem('daily-v1'))}catch{}
 const samples=new Map()
 let previous=0
 function output(n,at){
  const s=samples.get(n.id)
  if(!s)return
  s.output.add(Math.floor(at/5000))
  s.last=at
  for(const t of s.output)if(t<at/5000-25)s.output.delete(t)
 }
 function observe(snapshot){
  const now=snapshot.time
  if(!Number.isFinite(now)||now<previous)return
  if(!stats||!Array.isArray(stats.projects)||!Array.isArray(stats.models)||!Array.isArray(stats.hours)||day(stats.since)!==day(now)){
   stats={since:now,done:0,agents:0,ms:0,calls:0,hours:Array(24).fill(0),projects:[],models:[]}
   samples.clear()
   previous=0
  }
  if(snapshot.cached)return
  const seen=new Set()
  function increment(rows,key,x){
   const r=rows.find(r=>r[0]===key)
   if(r)r[1]+=x
   else rows.push([key,x])
  }
  for(const n of snapshot.nodes){
   const old=samples.get(n.id)
   const same=old&&(old.start===start(n)||old.running&&n.status!=="running"&&old.total===n.total)
   const running=n.status==='running'
   seen.add(n.id)
   const s={total:n.total,start:start(n),at:now,running,status:n.status,count:n.count,preview:n.preview,
    tokens:n.progress?.tokens,used:n.context?.used,cap:n.context?.window,rate:n.tps,
    output:same?old.output:new Set(),last:Math.max(n.last||0,same?old.last:0),
    base:same?old.base??n.context?.used:n.context?.used}
   samples.set(n.id,s)
   if(!old&&previous&&now-previous<=15000&&n.parent&&n.start>=previous)stats.agents++
   if(!old||now<=old.at||now-old.at>15000)continue
   if(running&&same&&n.preview&&n.preview!==old.preview)output(n,now)
   if(!same)continue
   if(old.running&&running&&!attention(n)){
    stats.ms+=now-old.at
    stats.hours[new Date(now).getHours()]+=now-old.at
    increment(stats.projects,n.project,now-old.at)
   }
   if(!n.parent&&n.status==='completed'&&old.status!=='completed'&&['running','blocked','waiting'].includes(old.status))stats.done++
   stats.calls+=Math.max(0,n.count-old.count)||0
   if(s.tokens>old.tokens&&Number.isFinite(old.tokens))increment(stats.models,n.model||'—',s.tokens-old.tokens)
   if(old.rate>=10&&n.tps>0&&n.tps<old.rate*.25)s.drop=old.rate
   else if(n.tps>0&&n.tps<old.drop*.25)s.drop=old.drop
  }
  previous=now
  for(const id of samples.keys())if(!seen.has(id))samples.delete(id)
  try{storage.setItem('daily-v1',JSON.stringify(stats))}catch{}
 }
 function describe(n,now){
  const s=samples.get(n.id)
  const bins=Array(24).fill(0)
  const thinkBins=Array(24).fill(0)
  const failBins=Array(24).fill(0)
  const bin=t=>Math.floor(t/5000)-Math.floor(now/5000)+23
  let tools=0,thinking=0,failed=0
  const activity=Array.isArray(n.activity)?n.activity:[]
 if(activity.length){
   for(const entry of activity){
    if(!Array.isArray(entry))continue
    const [time,kind,state]=entry
    const i=bin(time)
    if(i<0||i>=24)continue
    if(kind==='thinking'){thinkBins[i]++;thinking++}
    else{bins[i]++;tools++;if(state==='failed'){failBins[i]++;failed++}}
   }
  }else{
   for(const l of n.logs){
    const i=bin(l.time)
    if(i<0||i>=24)continue
    bins[i]++;tools++
    if(l.state==='failed'){failBins[i]++;failed++}
   }
  }
  for(const t of s?.output||[])if(bin(t*5000)>=0&&bin(t*5000)<24)bins[bin(t*5000)]++
  const last=Math.max(s?.last||0,n.last||0,...n.logs.map(l=>l.time))
  const logs=n.logs.slice(0,3)
  const repeated=logs.length===3&&logs[0].command&&logs.every(l=>l.time>=start(n)&&l.state==='failed'&&l.command===logs[0].command&&l.name===logs[0].name)
  return {bins,thinkBins,failBins,tools,thinking,failed,commandFailed:n.status==='running'&&logs.some(l=>l.state==='failed')?logs.filter(l=>l.state==='failed').length:0,quiet:last&&!n.terminal?now-last:0,repeated,drop:s?.drop,
   delta:s?.cap===n.context?.window?n.context?.used-s?.base:0}
 }
 return {observe,describe,output,get stats(){return stats}}
}
