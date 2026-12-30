import { monitor, attention } from './monitor.js'
const metricsStore=monitor({getItem:k=>localStorage.getItem(k),setItem:(k,v)=>localStorage.setItem(k,v)})
import { lexer } from './marked.js'
import { languages } from './languages.js'
const hostLang=String(window.orca?.locale||navigator.language).toLowerCase().split(/[-_]/)[0]
let preference=''
try{preference=localStorage.getItem('language')||''}catch{}
function choose(lang){return Object.hasOwn(languages,lang)?lang:'en'}
let locale=choose(preference||hostLang),L=languages[locale]
// Use whole device pixels for both bars and gaps, including after a zoom change.
function sizeEffortBars(){
 const dpr=window.devicePixelRatio||1
 for(const size of [1,2,3]){
  document.documentElement.style.setProperty('--effort-'+size,Math.max(1,Math.round(size*dpr))/dpr+'px')
 }
 window.matchMedia('(resolution: '+dpr+'dppx)').addEventListener('change',sizeEffortBars,{once:true})
}
sizeEffortBars()
// Tree refreshes replace the bars. Keep their sweep on the document timeline.
document.addEventListener('animationstart',event=>{
 if(event.animationName!=='fastSweep')return
 for(const animation of event.target.getAnimations()){
  if(animation.animationName==='fastSweep')animation.startTime=0
 }
})
function effortLabel(level){
 if(locale!=='zh')return level
 return ({none:'无',off:'关闭',minimal:'最低',low:'低',medium:'中',high:'高',xhigh:'极高',extrahigh:'极高',veryhigh:'很高',max:'最高',ultra:'超高',persistent:'持续',auto:'自动',adaptive:'自适应',enabled:'开启',disabled:'关闭',on:'开启',default:'默认'})[level.replace(/[_-]/g,'')]||level
}
// Ordered as in Orca's model catalog, using the unprefixed model ID.
const astraScale=['low','medium','high','xhigh','max','ultra']
const effortScales=new Map([
 ['gemini-4-carbon',['low','medium','high']],
 ['gpt-6.3-astra',[...astraScale,'persistent']],
 ['gpt-6.2-astra',astraScale],
 ['gpt-6-astra',astraScale]
])
function effortBadge(level,n,id){
 const key=level.replace(/[_-]/g,'').replace(/^(extra|very)high$/,'xhigh')
 const engine=String(n.engine||n.source||'').toLowerCase()
 const scale=effortScales.get(id)
 let total=scale?.length??(['antigravity','codex'].includes(engine)?4:3)
 let filled=null
 if(/^(none|off|disabled)$/.test(key))filled=0
 else if(scale)filled=scale.indexOf(key)+1||null
 else if(key==='minimal'){total=5;filled=1}
 else if(key==='low')filled=1
 else if(key==='medium')filled=2
 else if(key==='high')filled=3
 else if(key==='xhigh'){total=4;filled=4}
 else if(/^(max|ultra)$/.test(key)){total=5;filled=5}
 const text=effortLabel(level)
 if(filled===null)return `<span class="effort" title="${L.effort} · ${esc(text)}">${esc(text)}</span>`
 const cls=filled<=0?'effort-off':filled===1?'effort-low':filled<=Math.ceil(total/2)?'effort-mid':'effort-high'
 const fast=n.fast===true && filled>0
 const bars=Array.from({length:total},(_,i)=>'<i'+(i<filled?' class="on"':'')+(fast&&i<filled?' style="animation-delay:'+(i*110-1600)+'ms"':'')+'></i>').join('')
 const tip=`${L.effort} · ${text} (${filled}/${total})${fast?' · Fast':''}`
 return `<span class="effort effortMeter ${cls}${fast?' fast':''}" title="${esc(tip)}" aria-label="${esc(tip)}">${bars}</span>`
}
const $=s=>document.querySelector(s), tree=$('#tree'), info=$('#info')
const esc=x=>String(x??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]))
const clock=t=>new Date(t).toTimeString().slice(0,8)
const stamp=t=>new Date(t).toLocaleString(locale,{hour12:false})
const labels=()=>({blocked:L.blocked,waiting:L.input,completed:L.done,running:L.running,failed:L.failed,interrupted:L.interrupted,unknown:L.unknown,idle:L.idle})
const state=s=>labels()[s]||s
let data,mode=1,selected,openMap={},busy=false,lastSelected,collapsed=false
try{openMap=JSON.parse(localStorage.getItem('expanded')||'{}');selected=localStorage.getItem('picked')}catch{}
let stored=openMap;openMap={}
function save(){if(stored)return;try{localStorage.setItem('expanded',JSON.stringify(openMap));localStorage.setItem('picked',selected||'')}catch{}}
const initial={}
const expandedTeams=new Set()
const apps={'Antigravity':'antigravity','Orca':'orca','OpenCode':'opencode','DSH':'dsh','Codex Desktop':'codex','Trae':'trae','Qoder':'qoder','Qoder CN':'qoder'}
const appAsset=name=>name==='antigravity'?'icons/antigravity-color.svg':name==='codex'?'icons/openai.svg':'icons/app-'+name+'.png'
const rowApp=n=>apps[n.engine==='Codex'?'Codex Desktop':n.engine]
function projectLabel(n){
 if(!n.remote||!n.hostName)return '<svg class="hostIcon" viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.5" aria-hidden="true"><rect x="2" y="3" width="16" height="11" rx="2"/><path d="M10 14v3m-4 0h8"/></svg><bdi>'+esc(n.workspace||n.project)+'</bdi>'
 const shapes={
  macOS:'<path d="M12.152 6.896c-.948 0-2.415-1.078-3.96-1.04-2.04.027-3.91 1.183-4.961 3.014-2.117 3.675-.546 9.103 1.519 12.09 1.013 1.454 2.208 3.09 3.792 3.0391.52-.065 2.09-.987 3.935-.987 1.831 0 2.35.987 3.96.948 1.637-.026 2.676-1.48 3.676-2.948 1.156-1.688 1.636-3.325 1.662-3.415-.039-.013-3.182-1.221-3.22-4.857-.026-3.04 2.48-4.494 2.597-4.559-1.429-2.09-3.623-2.324-4.39-2.376-2-.156-3.675 1.09-4.61 1.09zM15.53 3.83c.843-1.012 1.4-2.427 1.245-3.83-1.207.052-2.662.805-3.532 1.818-.78.896-1.454 2.338-1.273 3.714 1.338.104 2.715-.688 3.559-1.701"/>',
  Windows:'<path transform="translate(1 2) scale(.92)" d="M0 3.449L9.75 2.1v9.451H0m10.949-9.602L24 0v11.4H10.949M0 12.6h9.75v9.451L0 20.699M10.949 12.6H24V24l-12.9-1.801"/>'
 }
 const shape=shapes[n.platform]||'<path fill="none" stroke="currentColor" stroke-width="2" d="M2 4h20v13H2zM12 17v4m-5 0h10"/>'
 return '<svg class="hostIcon" viewBox="0 0 24 24" fill="currentColor" role="img"><title>'+esc(n.platform)+'</title>'+shape+'</svg><bdi class="hostName">'+esc(n.hostName)+'</bdi><i class="hostSep">/</i><bdi>'+esc(n.workspace)+'</bdi>'
}
function appTitle(cls,h,html,title){
 const name=apps[h]
 return '<span class="'+cls+'">'+(name?'<img class="appIcon" src="'+appAsset(name)+'" alt="">':'')+'<span'+(title?' title="'+esc(title)+'"':'')+'>'+html+'</span></span>'
}
function appHeading(h){return appTitle('appHeading',h,esc(h))}
function projectHeading(h,text,title){return appTitle('title projectHeading',h,text,title)}
function visibleKids(n){
 if(mode===2)return n.kids.filter(k=>k.issue||k.past)
 const searching=!!$('#query').value.trim()
 return n.kids.filter(k=>(searching&&k.hit)||expandedTeams.has(n.id)||(mode===1&&k.waiting)||k.live||k.issue||k.status!=='completed')
}
function indicator(status){
 const label=esc(state(status))
 return '<i role="img" aria-label="'+label+'" title="'+label+'" class="dot '+esc(status)+'"></i>'
}
function markChanges(result){
 if(!data||result.cached)return
 const previous=new Map(data.nodes.map(n=>[n.id,n]))
 for(const n of result.nodes){
  const old=previous.get(n.id)
  if(!old)n.motion='arrive'
  else if(old.status!==n.status)n.motion='change-'+n.status
  else if(n.steps>old.steps||n.count>old.count)n.motion='advance'
 }
}
function signals(n){
 if(n.status!=='running')return {}
 const {bins,thinkBins,failBins,tools,failed,quiet,repeated,drop,delta}=metricsStore.describe(n,data.time)
 n.delta=delta
 const max=Math.max(...bins,1)
 const hint=L.activity+' · 120s · '+tools+' '+L.calls+(failed?' · '+failed+' '+L.workerCounts[4]:'')
  const activity=n.terminal&&!n.logs.length?'':'<span class="pulse" role="img" aria-label="'+esc(hint)+'" title="'+esc(hint)+'">'+
   bins.map((v,i)=>{
    const think=thinkBins[i]>0,fail=failBins[i]>0
    const h=think?15:v?3+Math.round(11*v/max):1
    const cls=[think?'think':'',fail?'fail':''].filter(Boolean).join(' ')
    const title=[fail?L.workerCounts[4]+' ×'+failBins[i]:'',think?L.workerCounts[0]+' ×'+thinkBins[i]:''].filter(Boolean).join(' · ')
    return '<i'+(cls?' class="'+cls+'"':'')+(title?' title="'+esc(title)+'"':'')+' style="height:'+h+'px"></i>'
   }).join('')+'</span>'
 const warnings=[]
 if(repeated&&limits.repeat)warnings.push(L.repeat+' ×3')
 if(quiet>=limits.idle*60000&&limits.idle)warnings.push(L.idle+' '+Math.floor(quiet/60000)+' '+L.minutes)
 if(drop&&limits.speed)warnings.push(Math.round(drop)+' → '+n.tps.toFixed(1)+' tok/s')
 if(n.context?.window>0&&limits.context&&n.context.used/n.context.window*100>=limits.context)warnings.push(L.context+' '+Math.round(n.context.used/n.context.window*100)+'%')
 const text=esc(warnings.join(' · '))
 return {activity,alerts:text?'<span class="signal" title="'+text+'" aria-label="'+text+'">⚠</span>':''}
}
const initialLimits={idle:3,context:90,speed:true,repeat:true}
const limits={...initialLimits}
function limitSettings(){
 const root=$('#limits')
 root.replaceChildren()
 settingText(root,'h3',L.alertTitle)
 settingText(root,'p',L.alertHelp)
 for(const [key,label,max] of [['idle',L.idle+' · '+L.minutes,120],['context',L.context+' %',100],['speed',L.speed+' ↓ 75%'],['repeat',L.repeat+' ×3']]){
  const row=document.createElement('label'),box=document.createElement('input')
  box.type='checkbox';box.checked=!!limits[key]
  row.append(box,label)
  const value=document.createElement('input')
  if(max){
   value.type='number';value.min=1;value.max=max;value.value=limits[key]||initialLimits[key]
   value.disabled=!box.checked
   row.append(value)
  }
  box.onchange=value.onchange=()=>{
   value.disabled=!box.checked
   if(max)value.value=Math.min(max,Math.max(1,Math.round(+value.value)))
   limits[key]=box.checked?(max?+value.value:true):false
   try{localStorage.setItem('limits',JSON.stringify(limits))}catch{}
   draw()
  }
  const desc=key+'Help'
  box.setAttribute('aria-describedby',desc)
  if(max){
   value.setAttribute('aria-label',label)
   value.setAttribute('aria-describedby',desc)
  }
  root.append(row)
  settingText(root,'small',L[desc],desc)
 }
}
try{Object.assign(limits,JSON.parse(localStorage.getItem('limits')||'{}'))}catch{}
function botLabel(n){
 const icon=rowApp(n)
 const via=icon?'<img class="via" src="'+appAsset(icon)+'" title="'+esc(n.engine)+'" alt="'+esc(n.engine)+'">':''
 if(!n.bot)return via?via+'<em class="identity">'+esc(n.title)+'</em>':esc(n.title)
 const name=n.bot.name,src=data.botImages?.[n.bot.index]
 const face=/^data:image\/(webp|png);base64,/.test(src)?'<img alt="" src="'+esc(src)+'">':esc(Array.from(name)[0])
 return via+'<b class="botFace">'+face+'</b><em class="identity"><b class="botName">'+esc(name)+'</b>'+(name===n.title?'':' · '+esc(n.title))+'</em>'
}
function attentionList(nodes){
 const rows=[]

 for(const n of nodes){
  const a=attention(n)
  if(!a)continue
  const note=a.kind==='approval'?L.approval:a.kind==='question'?L.input+' ×'+a.count:(a.kind==='attention'?L.attention:a.kind==='blocked'?L.blocked:L.input)+(a.name?' · '+a.name:'')
  rows.push('<button class="line" data-attend="'+esc(n.id)+'" data-jump="'+!!n.canOpen+'"><span class="title">'+botLabel(n)+'</span><span>'+esc(note)+'</span>'+
   (Number.isFinite(a.time)&&a.time>0?'<time data-start="'+a.time+'">'+elapsedText(a.time)+'</time>':'')+'</button>')
 }
 return rows.length?'<section class="attention"><b>'+L.attention+' · '+rows.length+'</b>'+rows.join('')+'</section>':''
}
const daily=$('#daily'),report=$('#report')
daily.onclick=()=>{
 report.hidden=!report.hidden
 daily.ariaExpanded=String(!report.hidden)
 if(!report.hidden){closeQuota();renderReport()}
}
document.addEventListener('click',e=>{
 if(!report.hidden&&!report.contains(e.target)&&!daily.contains(e.target))daily.click()
})
document.addEventListener('keydown',e=>{if(!report.hidden&&e.key==='Escape')daily.click()})
function renderReport(){
 const s=metricsStore.stats
 daily.querySelector('span').textContent=L.today
 if(report.hidden||!s)return
 const duration=x=>elapsedText(Date.now()-x)
 const scale=Math.max(1,...s.hours)
 const chart='<div class="hours" dir="ltr">'+s.hours.map((x,h)=>'<i title="'+h+':00 · '+duration(x)+'" style="height:'+Math.max(1,30*x/scale)+'px"></i>').join('')+'</div>'
 const bars=(rows,format)=>rows.slice().sort((a,b)=>b[1]-a[1]).slice(0,6).map(([key,x],i,list)=>
  '<div class="line"><span class="title">'+esc(key)+'</span><meter max="'+list[0][1]+'" value="'+x+'"></meter><small>'+format(x)+'</small></div>').join('')
 const tokens=s.models.reduce((total,row)=>total+row[1],0)
 report.innerHTML='<div class="line"><b>'+L.today+'</b><small>'+L.since+' '+clock(s.since)+'</small></div>'+
  '<p>'+L.done+' '+s.done+' · '+L.team+' +'+s.agents+' · '+s.calls+' '+L.calls+'</p>'+
  '<div class="line">'+L.runtime+'<small>'+duration(s.ms)+'</small></div>'+chart+
  '<div class="line hint" dir="ltr">00:00<small>24:00</small></div>'+bars(s.projects,duration)+
  (tokens?'<p>Tokens · '+tokens.toLocaleString()+'</p>'+bars(s.models,x=>x.toLocaleString()):'')
}

function contextRing(n){
 if(n.context){
  const {used,window:cap}=n.context,pc=Math.min(100,Math.round(100*used/cap))
  const desc=`${L.context} `+pc+'% · '+used.toLocaleString()+' / '+cap.toLocaleString()+' tokens · '+Math.max(0,cap-used).toLocaleString()+' ↓'+(n.delta>0?' · +'+n.delta.toLocaleString():'')
  return '<span class="ctx '+(pc>=90?'danger':pc>=70?'caution':'')+'" title="'+desc+'" aria-label="'+desc+'"><svg viewBox="0 0 20 20" width="15" height="15" aria-hidden="true"><circle cx="10" cy="10" r="8" opacity=".25"/><circle cx="10" cy="10" r="8" pathLength="100" stroke-dasharray="'+pc+' 100"/></svg>'+pc+'%</span>'
 }
 return ''
}
const defaultOrder=['activity','alerts','branch','counts','speed','channel','icon','model','effort','context','elapsed']
let fieldKeys=[...defaultOrder]
try{
 const saved=JSON.parse(localStorage.getItem('fieldOrder')||'[]')
 if(saved.length&&Array.isArray(saved))fieldKeys=[...new Set([...defaultOrder.filter(k=>!saved.includes(k)),...saved.filter(k=>defaultOrder.includes(k))])]
}catch{}
let hiddenFields=new Set()
try{hiddenFields=new Set(JSON.parse(localStorage.getItem('hiddenFields')||'[]'))}catch{}
const enabled=key=>!hiddenFields.has(key)
let showCurrent=true
try{showCurrent=localStorage.getItem('showCurrent')!=='0'}catch{}
let showDetails=true
try{showDetails=localStorage.getItem('showDetails')!=='0'}catch{}
let currentOpen=true
try{currentOpen=localStorage.getItem('currentOpen')!=='0'}catch{}
function applyViewOptions(){
 $('#current').hidden=!showCurrent
 const aside=$('aside')
 if(aside)aside.hidden=!showDetails
 if(!showDetails){info.hidden=true;$('#toggle').ariaExpanded='false'}
}
const fields=$('#fields')
let remoteIds=[],remoteBusy=false,remoteNext=0,remoteLoaded=false
let remoteData={hosts:[],nodes:[],warnings:[]}
let excluded=[],legacy=null
try{
 const saved=JSON.parse(localStorage.getItem('remoteExcluded'))
 if(Array.isArray(saved))excluded=saved
 else{
  const old=JSON.parse(localStorage.getItem('remoteHosts'))
  if(Array.isArray(old))legacy=remoteIds=old
 }
}catch{}
function saveDevices(){
 try{
  localStorage.setItem('remoteExcluded',JSON.stringify(excluded))
  localStorage.removeItem('remoteHosts')
 }catch{}
}
function settingText(parent,tag,text,id){
 const el=document.createElement(tag)
 el.textContent=text
 if(id)el.id=id
 parent.append(el)
}
function devices(){
 const box=$('#devices')
 box.replaceChildren()
 if(!remoteData.hosts.length){
  if(!remoteLoaded){
   settingText(box,'h3',L.deviceTitle)
   settingText(box,'p',L.deviceLoading,'deviceLoading')
  }
  return
 }
 settingText(box,'h3',L.deviceTitle)
 settingText(box,'p',L.deviceHelp,'deviceHelp')
 for(const host of remoteData.hosts){
  const row=document.createElement('label'),check=document.createElement('input')
  check.type='checkbox'
  check.checked=!excluded.includes(host.id)
  check.setAttribute('aria-describedby','deviceHelp')
  check.onchange=()=>{
   excluded=check.checked?excluded.filter(id=>id!==host.id):[...excluded,host.id]
   remoteIds=remoteData.hosts.map(h=>h.id).filter(id=>!excluded.includes(id))
   saveDevices()
   remoteNext=0
   remoteData.nodes=remoteData.nodes.filter(n=>!n.id.startsWith('Remote:'+host.id+':'))
   remoteData.focus=null
   void sync()
  }
  row.append(check,'Orca · '+host.name)
  box.append(row)
 }
}
const remoteUpdates=new Map()
try{for(const [id,last] of JSON.parse(localStorage.getItem('remoteUpdates')||'[]'))remoteUpdates.set(id,last)}catch{}
function remoteFocus(nodes,local){
 const active=nodes.find(n=>n.remote&&n.id===remoteData.focus)
 return active&&!nodes.some(n=>!n.remote&&n.id===local&&n.title===active.title)?active.id:local
}
async function pollRemote(){
 if(remoteBusy||Date.now()<remoteNext)return
 remoteBusy=true
 const ids=remoteIds
 remoteNext=Date.now()+(ids.length?3000:60000)
 try{
  const result=await window.orca.plugin.request('remoteChats',legacy?{ids}:{excluded},{timeoutMs:13000})
  if(ids===remoteIds&&Array.isArray(result?.hosts)){
   if(legacy&&result.hosts.length){
    // Old builds persisted an allowlist only after a manual change.
    excluded=result.hosts.map(h=>h.id).filter(id=>!legacy.includes(id))
    legacy=null
    saveDevices()
   }
   remoteIds=result.hosts.map(h=>h.id).filter(id=>!excluded.includes(id))
   if(remoteIds.length)remoteNext=Date.now()+3000
   remoteData=result
   if(seedRemoteIssues){
    seedHistoricalIssues(result.nodes)
    seedRemoteIssues=false
   }
   for(const n of result.nodes){
    const before=remoteUpdates.get(n.id)
    if(n.status==='completed'&&n.last>(before??Date.now()-1800000))waiting.add(n.id)
    if(n.last)remoteUpdates.set(n.id,n.last)
   }
   try{localStorage.setItem('remoteUpdates',JSON.stringify([...remoteUpdates].slice(-500)))}catch{}
   if(data&&!busy&&(ids.length||remoteIds.length)){
    const next={...data,nodes:[...data.nodes.filter(n=>!n.remote),...result.nodes.map(n=>({...n}))]}
    next.focus=remoteFocus(next.nodes,data.localFocus)
    const changed=trackChanges(next)
    data=next
    draw(changed)
   }
   saveTracked()
  }
 }catch{remoteData={hosts:remoteData.hosts,nodes:[],warnings:ids.length?['Orca']:[]}}
 finally{remoteLoaded=true;remoteBusy=false;if(fields.open)devices()}
}
function supportInfo(){
 const box=$('#support')
 box.replaceChildren()
 settingText(box,'h3',L.supportTitle)
 const list=document.createElement('ul')
 list.className='supportList'
 const supported=[['Orca',L.supportOrca],['Codex Desktop',L.supportCodex],['OpenCode',L.supportOpenCode],['DSH',L.supportDsh],['Antigravity',L.supportAntigravity],['Trae',L.supportTrae],['Qoder',L.supportQoder],['Qoder CN',L.supportQoder]]
 const names={'DSH':'DeepSeek Harness (DSH)','Antigravity':'Antigravity Desktop','Trae':'Trae CLI','Qoder':'Qoder CLI','Qoder CN':'Qoder CLI CN'}
 for(const [key,detail] of supported){
  const li=document.createElement('li'),icon=document.createElement('img'),text=document.createElement('div'),name=document.createElement('b'),desc=document.createElement('span')
  icon.className='appIcon';icon.src=appAsset(apps[key]);icon.alt=''
  name.textContent=names[key]||key
  desc.textContent=detail
  if(key==='DSH'){
   const bridge=document.createElement('div')
   bridge.id='dshBridge'
   text.append(name,desc,bridge)
  }else text.append(name,desc)
  li.append(icon,text)
  list.append(li)
 }
 box.append(list)
 settingText(box,'p',L.supportPr)
 const links=document.createElement('div')
 links.className='supportLinks'
 for(const [label,url] of [[L.supportRepo,'https://github.com/yekz/orca-agent-tree'],[L.supportGuide,'https://github.com/yekz/orca-agent-tree/blob/main/CONTRIBUTING.md'],[L.supportPrLink,'https://github.com/yekz/orca-agent-tree/pulls']]){
  const a=document.createElement('a')
  a.href=url;a.target='_blank';a.rel='noopener noreferrer';a.textContent=label
  links.append(a)
 }
 box.append(links)
 const repoUrl='https://github.com/yekz/orca-agent-tree'
 const copyRow=document.createElement('div')
 copyRow.className='repoCopy'
 const urlInput=document.createElement('input')
 urlInput.type='text';urlInput.readOnly=true;urlInput.value=repoUrl;urlInput.className='repoUrl'
 urlInput.setAttribute('aria-label',L.supportRepo)
 urlInput.onclick=()=>urlInput.select()
 const copyBtn=document.createElement('button')
 copyBtn.type='button';copyBtn.className='copyBtn';copyBtn.textContent=L.copy
 let copyTimer
 copyBtn.onclick=async()=>{
  let ok=false
  try{
   if(navigator.clipboard?.writeText){await navigator.clipboard.writeText(repoUrl);ok=true}
  }catch{}
  if(!ok){
   try{urlInput.select();urlInput.setSelectionRange(0,repoUrl.length);ok=document.execCommand('copy')}catch{}
  }
  if(ok){
   copyBtn.textContent=L.copied;copyBtn.classList.add('copied')
   clearTimeout(copyTimer)
   copyTimer=setTimeout(()=>{copyBtn.textContent=L.copy;copyBtn.classList.remove('copied')},1600)
  }
 }
 copyRow.append(urlInput,copyBtn)
 box.append(copyRow)
}
function viewOptions(){
 const box=$('#viewOptions')
 box.replaceChildren()
 for(const [id,labelText,get,set] of [
  ['showCurrent',L.showCurrent,()=>showCurrent,v=>{showCurrent=v}],
  ['showDetails',L.showDetails,()=>showDetails,v=>{showDetails=v}]
 ]){
  const label=document.createElement('label'),check=document.createElement('input')
  check.type='checkbox';check.id=id;check.checked=get()
  check.onchange=()=>{
   set(check.checked)
   try{localStorage.setItem(id,check.checked?'1':'0')}catch{}
   applyViewOptions()
  }
  label.append(check,labelText)
  box.append(label)
 }
}
function dshBridgeInfo(){
 const box=$('#dshBridge')
 if(!box)return
 const opened=Array.from(box.querySelectorAll('details[open]'),el=>el.dataset.key)
 box.replaceChildren()
 const info=data?.dshBridge&&typeof data.dshBridge==='object'?data.dshBridge:{}
 const state=['ready','offline','missing','incompatible'].includes(info.state)?info.state:'missing'
 const version=typeof info.version==='string'?info.version.trim():''
 const details=document.createElement('details')
 details.className='dshBridge'
 details.dataset.key='dshBridge'
 const summary=document.createElement('summary')
 const title=document.createElement('span')
 title.className='dshBridgeTitle'
 title.textContent=L.dshBridgeTitle
 const status=document.createElement('b')
 status.className='dshStatus '+state
 status.setAttribute('role','status')
 status.textContent=(L.dshBridgeStates||[])[{ready:0,offline:1,missing:2,incompatible:3}[state]]
 summary.append(title,status)
 if(version&&state!=='missing'){
  const badge=document.createElement('small')
  badge.className='dshVersion'
  badge.textContent=L.dshBridgeVersion+' '+version
  summary.append(badge)
 }
 const body=document.createElement('div')
 body.className='dshBridgeBody'
 settingText(body,'p',L.dshBridgeOptionalHint)
 settingText(body,'p',L.dshBridgeGet)
 const steps=document.createElement('ol')
 steps.className='dshSteps'
 for(const text of L.dshBridgeSteps||[]){
  const li=document.createElement('li')
  li.textContent=text
  steps.append(li)
 }
 body.append(steps)
 const help=document.createElement('details')
 help.className='dshBridgeHelp'
 help.dataset.key='dshBridgeHelp'
 settingText(help,'summary',L.dshBridgeTroubleshootTitle)
 const list=document.createElement('ul')
 list.className='dshBullets'
 for(const text of L.dshBridgeTroubleshoot||[]){
  const li=document.createElement('li')
  li.textContent=text
  list.append(li)
 }
 help.append(list)
 body.append(help)
 const privacy=document.createElement('details')
 privacy.className='dshBridgeHelp'
 privacy.dataset.key='dshBridgePrivacy'
 settingText(privacy,'summary',L.dshBridgePrivacyTitle)
 settingText(privacy,'p',L.dshBridgePrivacy)
 body.append(privacy)
 details.append(summary,body)
 if(opened.includes('dshBridge'))details.open=true
 for(const sub of body.querySelectorAll('details')){
  if(opened.includes(sub.dataset.key))sub.open=true
 }
 box.append(details)
}
function dshBridgeState(){
 const state=data?.dshBridge?.state
 return ['ready','offline','missing','incompatible'].includes(state)?state:'missing'
}
function isDshNode(n){
 return !!n&&n.source==='DSH'
}
function dshBridgeFailure(){
 const list=L.dshBridgeOpenFail||[]
 const index={missing:0,offline:1,incompatible:2}[dshBridgeState()]??3
 return list[index]||list[3]||L.noTab
}
function renderSettings(){
 devices()
 limitSettings()
 supportInfo()
 viewOptions()
 dshBridgeInfo()
 $('#orderHint').textContent=L.reorder
 $('#fieldTitle').textContent=L.fields
 $('#defaults').textContent=L.reset
 $('#options').replaceChildren(...fieldKeys.map(key=>{
  const label=document.createElement('label'),box=document.createElement('input')
  box.type='checkbox';box.checked=enabled(key);box.value=key
  const text=key==='counts'?L.turns+' / '+L.steps:key==='speed'?L.speed+' (tok/s)':key==='channel'?'DSH · '+L.channel:L[key]
  label.append(box,text)
  const row=document.createElement('div'),handle=document.createElement('button')
  row.dataset.field=key
  handle.className='grip'
  handle.type='button'
  handle.setAttribute('aria-label',text)
  handle.setAttribute('aria-describedby','orderHint')
  handle.title=L.reorder
  handle.innerHTML='<svg width="16" height="18" viewBox="0 0 16 18" fill="currentColor" aria-hidden="true">'+[4,9,14].map(y=>'<circle cx="5" cy="'+y+'" r="1.4"/><circle cx="11" cy="'+y+'" r="1.4"/>').join('')+'</svg>'
  row.append(handle,label)
  return row
 }))
}
function updateFields(){
 try{localStorage.setItem('fieldOrder',JSON.stringify(fieldKeys));localStorage.setItem('hiddenFields',JSON.stringify([...hiddenFields]))}catch{}
 draw()
}
$('#settings').onclick=()=>{renderSettings();fields.showModal()}
$('#closeFields').onclick=()=>fields.close()
fields.onclick=e=>{if(e.target===fields)fields.close()}
$('#options').onchange=({target})=>{
 if(target.checked)hiddenFields.delete(target.value)
 else hiddenFields.add(target.value)
 updateFields()
}
$('#defaults').onclick=()=>{fieldKeys=[...defaultOrder];hiddenFields.clear();Object.assign(limits,initialLimits);showCurrent=true;showDetails=true;currentOpen=true;try{localStorage.removeItem("limits");localStorage.removeItem("showCurrent");localStorage.removeItem("showDetails");localStorage.removeItem("currentOpen")}catch{};applyViewOptions();renderSettings();updateFields()}
const options=$('#options')
let drag
function commitOrder(){
 fieldKeys=Array.from(options.children,row=>row.dataset.field)
 updateFields()
}
options.onkeydown=e=>{
 if(drag||!e.target.matches('.grip')||!['ArrowUp','ArrowDown'].includes(e.key))return
 e.preventDefault()
 const row=e.target.parentElement
 if(e.key==='ArrowUp'&&row.previousElementSibling)options.insertBefore(row,row.previousElementSibling)
 else if(e.key==='ArrowDown'&&row.nextElementSibling)row.nextElementSibling.after(row)
 else return
 e.target.focus()
 commitOrder()
}
options.onpointerdown=e=>{
 const grip=e.target.closest('.grip')
 if(!grip||drag||!e.isPrimary||e.button!==0)return
 e.preventDefault()
 const row=grip.parentElement
 options.setPointerCapture(e.pointerId)
 drag={id:e.pointerId,row,offset:e.clientY-row.getBoundingClientRect().top}
 row.classList.add('moving')
}
options.onpointermove=e=>{
 if(!drag||drag.id!==e.pointerId)return
 const {row,offset}=drag
 const edge=fields.getBoundingClientRect()
 if(e.clientY<edge.top+32)fields.scrollTop-=12
 if(e.clientY>edge.bottom-32)fields.scrollTop+=12
 const top=e.clientY-offset
 const center=top+row.offsetHeight/2
 const siblings=Array.from(options.children)
 const index=siblings.indexOf(row)
 const hit=siblings.findIndex(el=>{
  const rect=el.getBoundingClientRect()
  return el!==row&&center>=rect.top&&center<rect.bottom
 })
 if(hit>=0)options.insertBefore(row,hit<index?siblings[hit]:siblings[hit].nextElementSibling)
 else if(center<=options.getBoundingClientRect().top)options.prepend(row)
 else if(center>=options.getBoundingClientRect().bottom)options.append(row)
 row.style.transform=''
 row.style.transform='translateY('+(top-row.getBoundingClientRect().top)+'px)'
}
function endDrag(save){
 if(!drag)return
 const {row,id}=drag
 drag=null
 row.classList.remove('moving')
 row.style.transform=''
 if(options.hasPointerCapture(id))options.releasePointerCapture(id)
 if(save)commitOrder()
 else renderSettings()
}
options.onpointerup=e=>{if(drag?.id===e.pointerId)endDrag(true)}
options.onlostpointercapture=options.onpointercancel=e=>{if(drag?.id===e.pointerId)endDrag(false)}
fields.onclose=()=>endDrag(false)
function secondary(n){
 const parts={}
 if(enabled('branch')&&n.branch){
  parts.branch=('<span class="ref" title="'+esc(L.branch+' · '+n.branch)+'"><svg width="12" height="12" viewBox="0 0 16 16" stroke="currentColor" fill="none" stroke-width="1.5"><circle cx="4" cy="3" r="2"/><circle cx="4" cy="13" r="2"/><circle cx="12" cy="4" r="2"/><path d="M4 5v6M12 6c0 4-8 2-8 5"/></svg><bdi>'+esc(n.branch)+'</bdi></span>')
 }
 if(enabled('counts')){
  const gap=locale==='zh'?'':' '
  const counts=[[n.turns,L.turns],[n.steps,L.steps]].filter(([x])=>Number.isInteger(x)).map(([x,label])=>x+gap+label)
  if(counts.length)parts.counts=('<span class="counts">'+counts.join(' ')+'</span>')
 }
 if(enabled('speed')&&Number.isFinite(n.tps)&&n.tps>0){
  const rate=n.tps.toLocaleString(locale,{maximumFractionDigits:n.tps>=10?0:1})
  parts.speed=('<span class="speed" dir="ltr" title="'+L.speed+'">'+rate+' tok/s</span>')
 }
 return parts
}
function elapsedText(start){
 const seconds=Math.max(0,Math.floor((Date.now()-start)/1000))
 const h=Math.floor(seconds/3600),m=Math.floor(seconds/60)%60,s=seconds%60
 const pad=x=>String(x).padStart(2,'0')
 return h?h+':'+pad(m)+':'+pad(s):m?m+':'+pad(s):s+'s'
}
function updateTimers(){
 for(const el of document.querySelectorAll('time[data-start]')){
  const value=elapsedText(Number(el.dataset.start))
  if(el.textContent!==value)el.textContent=value
 }
}
function modelBadge(n){

 const full=n.model||'',raw=full.includes(' / ')?full.split(' / ').pop():full,short=raw.split('/').pop().trim(),id=short.toLowerCase()
 const brands={openai:/^(gpt|o[134]|codex)/,deepseek:/^deepseek/,tencent:/^(hy[0-9]|hunyuan|tencent)/,sensenova:/^(sn-|sensenova)/,claude:/^(claude|anthropic)/,gemini:/^gemini/,qwen:/^qwen/,kimi:/^kimi/,xai:/^grok/,minimax:/^minimax/,zai:/^glm/,bytedance:/^doubao/,stepfun:/^stepfun/}
 const brand=Object.keys(brands).find(k=>brands[k].test(id))
 const qoder=n.source==='Qoder'||n.source==='Qoder CN'||n.engine==='Qoder'||n.engine==='Qoder CN'
 const label=(qoder?short:id.replace(/^(deepseek|gpt|tencent|hunyuan|claude|gemini|qwen|kimi|grok|glm|doubao|stepfun|sn-sensenova)-/,'').replace(/^v(?=[0-9])/,'').replace(/flash/g,'f').replace(/[- ]/g,'').replace(/astra$/,'a'))||'—'
 const icon=brand?'<img alt="" src="icons/'+brand+'.svg" class="'+brand+'">':''
 const dshModel=n.source==='DSH'||n.engine==='DSH'
 const provider=(dshModel&&full.includes('/')||n.source==='Orca'&&full.includes(' / '))?full.split('/',1)[0].trim():''
 const channel=({'dsh-opencode-go':'OC Go','dsh-opencode-free':'OC Free','workbuddy':'WorkBuddy','workbuddy-global':'WB Global','trae':'Trae','qoder':'Qoder','qoder-cn':'Qoder CN','qoderclicn':'Qoder CN','qodercn':'Qoder CN'})[provider]||provider
 const prefix=channel?'<span class="channel">'+esc(channel)+'</span>':''
 const level=String(n.effort??'').trim().toLowerCase()
 const effort=/^(default|none|off|minimal|low|medium|high|xhigh|extra[_-]?high|max|auto|adaptive|enabled|disabled|ultra|persistent|very[_-]?high|on)$/.test(level)?effortBadge(level,n,id):''
 const elapsed=n.status==='running'&&Number.isFinite(n.turnStart)&&n.turnStart>0?
  '<time class="elapsed" dir="ltr" data-start="'+n.turnStart+'" title="'+esc(L.elapsed)+'">'+elapsedText(n.turnStart)+'</time>':''
 const columns={...signals(n),...secondary(n),elapsed,channel:prefix,icon,model:n.terminal&&!n.model?'':'<span class="modelName">'+esc(label)+'</span>',effort,context:contextRing(n)}
 const parts=fieldKeys.filter(enabled).map(key=>columns[key]).join('')
 return parts?'<small class="model" title="'+esc(full||L.unknownModel)+'">'+parts+'</small>':''

}
const waiting=new Set(),previousLive=new Set()
try{
 const saved=JSON.parse(localStorage.getItem('trackedSessions')||'{}')
 for(const id of saved.waiting||[])waiting.add(id)
 for(const id of saved.running||[])previousLive.add(id)
}catch{}
function saveTracked(){
 try{
  const running=(data?.nodes||[]).filter(n=>['running','blocked','waiting'].includes(n.status)).map(n=>n.id)
  localStorage.setItem('trackedSessions',JSON.stringify({running,waiting:[...waiting]}))
 }catch{}
}
function trackChanges(next){
 const changed=new Map()
 const previous=new Map((data?.nodes||[]).map(n=>[n.id,n]))
 const keys=new Set(next.nodes.map(n=>n.id))
 for(const key of waiting)if(!keys.has(key)&&!(key.startsWith('Remote:')&&remoteBusy&&remoteIds.some(id=>key.startsWith('Remote:'+id+':'))))waiting.delete(key)
 for(const n of next.nodes){
  const before=previous.get(n.id)

  if(['running','blocked','waiting'].includes(n.status))waiting.delete(n.id)
  else if((before?.active||previousLive.has(n.id))&&['completed','failed','interrupted','idle'].includes(n.status))waiting.add(n.id)
  const sameTurn=before&&before.total===n.total&&before.rounds[0]?.start===n.rounds[0]?.start
  if(sameTurn&&n.source!=='Orca'&&waiting.has(n.id)&&!n.preview)n.preview=before.preview
  if(before&&n.preview&&n.preview!==before.preview)changed.set(n.id,before.preview||'')
 }
 return changed
}
function outcomeClass(n){
 if(n.status==='failed')return ' outcome-failed'
 if(n.status==='completed'&&waiting.has(n.id)&&!n.live)return ' outcome-unread'
 return ''
}
function acknowledge(n){
 if(!n)return
 waiting.delete(n.id)
 for(const child of n.kids||[])acknowledge(child)
}
const readIssues=new Map()
let shownClearable=[],seedIssues=false,seedRemoteIssues=false
try{
 seedIssues=localStorage.getItem('readIssues')===null&&localStorage.getItem('trackedSessions')===null
 seedRemoteIssues=seedIssues
 for(const [id,value] of JSON.parse(localStorage.getItem('readIssues')||'[]'))readIssues.set(id,value)
}catch{}
function clearableIssue(n){
 return !!n?.ownIssue
}
function markIssueRead(n){
 if(!clearableIssue(n))return false
 readIssues.delete(n.id)
 readIssues.set(n.id,{key:n.issueKey,history:n.issueHistory})
 while(readIssues.size>1500)readIssues.delete(readIssues.keys().next().value)
 return true
}
function saveReadIssues(){
 try{localStorage.setItem('readIssues',JSON.stringify([...readIssues]))}catch{}
}
function seedHistoricalIssues(nodes){
 for(const n of nodes||[]){
  n.kids=[]
  indexIssue(n)
  markIssueRead(n)
 }
 saveReadIssues()
}
function clearableIssues(nodes){
 const result=[],seen=new Set()
 function visit(n){
  if(!n||seen.has(n.id))return
  seen.add(n.id)
  if(clearableIssue(n))result.push(n)
  for(const child of n.kids||[])visit(child)
 }
 for(const n of nodes||[])visit(n)
 return result
}
function indexIssue(n){
 const current=['failed','interrupted','unknown','idle','blocked'].includes(n.status)
 const history=n.failedAt||n.rounds.find(r=>r.status==='failed')?.start||0
 const token=current?[n.status,n.rounds[0]?.start||n.start,n.total,history].join('/'):history?'failed/'+history:''
 const read=readIssues.get(n.id)
 n.issueKey=token
 n.ownIssue=!!token&&n.nativeUnread!==false&&
  (current?read?.key!==token:read?.history!==history)
 n.issueHistory=history
 n.issue=(current&&n.ownIssue)||n.kids.some(c=>c.issue)
 n.past=(!!history&&n.ownIssue)||n.kids.some(c=>c.past)
}
function issueButton(n){
 if(mode!==2||!clearableIssue(n))return ''
 return '<button class="readIssue" data-read="'+esc(n.id)+'" title="'+esc(L.markRead)+'" aria-label="'+esc(L.markRead)+'"><svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="m2 12 5 5 10-10M12 15l2 2 8-9"/></svg></button>'
}
function broomButton(id,label){
 return '<button id="'+id+'" title="'+esc(label)+'" aria-label="'+esc(label)+'"><svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M21 3l-9 9m-3-1 5 5 2-2-5-5-2 2ZM9 11c-1 2-3 4-6 5 2 3 6 5 12 5-1-2-1-4-1-5m-7 3 2-2m2 3 1-2"/></svg></button>'
}
function broom(){
 return waiting.size?broomButton('clearEnded',L.clear):''
}
function launchButton(n){
 const action=L.jump
 return n.canOpen?'<button class="launch'+(n.desktopLink?' appLaunch':'')+'" title="'+action+'" aria-label="'+action+'" data-open="'+esc(n.id)+'"><svg viewBox="0 0 16 16" width="15" height="15" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><path d="M4 12l8-8M4 4h8v8"/></svg></button>':''
}
let opening=0,noticeUntil=0,refreshAfterOpen
async function openSession(id){
 const ticket=++opening
 clearTimeout(refreshAfterOpen)
 try{
  const answer=await window.orca.plugin.request('openSession',{id},{timeoutMs:26000})
  if(ticket!==opening||answer?.cancelled)return
  if(!answer?.opened)throw Error()
  noticeUntil=0
  if(id.startsWith('Remote:')){
   remoteData.focus=id
   remoteNext=0
  }
  refreshAfterOpen=setTimeout(sync,80)
 }catch{
  if(ticket!==opening)return
  noticeUntil=Date.now()+5000
  $('#notice').textContent=isDshNode(data?.nodes.find(node=>node.id===id))?dshBridgeFailure():L.noTab
  if(selected===id){
   info.hidden=false
   $('#toggle').ariaExpanded='true'
   draw()
  }
 }
}
// Only allow markup generated here. No raw HTML, remote resources or navigation.
function markdown(text){
 const render=tokens=>tokens.map(item).join('')
 const cell=c=>render(c.tokens)
 function item(t){
  const body=()=>t.tokens?render(t.tokens):esc(t.text||'')
  switch(t.type){
   case 'space':return ''
   case 'heading':return '<div class="heading">'+body()+'</div>'
   case 'paragraph':return '<div>'+body()+'</div>'
   case 'strong':return '<strong>'+body()+'</strong>'
   case 'em':return '<em>'+body()+'</em>'
   case 'del':return '<del>'+body()+'</del>'
   case 'br':return '<br>'
   case 'code':return '<pre><code>'+esc(t.text)+'</code></pre>'
   case 'codespan':return '<code>'+esc(t.text)+'</code>'
   case 'blockquote':return '<blockquote>'+body()+'</blockquote>'
   case 'hr':return '<hr>'
   case 'list':{
    const tag=t.ordered?'ol':'ul'
    return '<'+tag+'>'+t.items.map(i=>'<li>'+(i.task?(i.checked?'☑ ':'☐ '):'')+render(i.tokens)+'</li>').join('')+'</'+tag+'>'
   }
   case 'table':return '<table><thead><tr>'+t.header.map(c=>'<th>'+cell(c)+'</th>').join('')+'</tr></thead><tbody>'+t.rows.map(r=>'<tr>'+r.map(c=>'<td>'+cell(c)+'</td>').join('')+'</tr>').join('')+'</tbody></table>'
   case 'checkbox':return ''
   default:return body()
  }
 }
 try{return render(lexer(text,{gfm:true,breaks:true}))}catch{return esc(text)}
}
const graphemes=new Intl.Segmenter(undefined,{granularity:'grapheme'})
const reduceMotion=matchMedia('(prefers-reduced-motion: reduce)')
function workerLine(n){
 const a=n.workerActivity
 if(!a||n.status!=='running'||!enabled('activity'))return ''
 const labels=L.workerCounts
 const counts=['thinking','tools','reads','searches','failed'].map((key,i)=>a[key]?a[key]+' '+labels[i]:'').filter(Boolean).join(' · ')
 const hint=counts+'　'+(a.latest||'')
 const lastFailed=n.logs?.[0]?.state==='failed'
 const last=(n.activity||[]).reduce((t,e)=>Math.max(t,Number(e?.[0])||0),(n.logs||[]).reduce((t,l)=>Math.max(t,Number(l?.time)||0),0))
 const sinceText=last?elapsedText(last):''
 const since=last?'<time class="since" dir="ltr" data-start="'+last+'" title="'+esc(L.sinceAction||L.activity)+'" aria-label="'+esc(L.sinceAction||L.activity)+'">'+esc(sinceText)+'</time>':''
 return '<div class="workerLine'+(rowApp(n)?' hasVia':'')+'" title="'+esc(hint)+'"><svg viewBox="0 0 24 24" width="14" height="14" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><path d="M21 6.5a6 6 0 0 1-7.6 7.6L6 21.5a2.5 2.5 0 0 1-3.5-3.5l7.4-7.4A6 6 0 0 1 17.5 3L14 6.5l3.5 3.5z"/></svg>'+since+'<span>'+esc(counts)+'</span><bdi'+(lastFailed?' class="failedCommand"':'')+'>'+esc(a.latest||'')+'</bdi></div>'
}
function conversation(turn,text,previous){
 const parts=text?text.split('\n\n---\n\n'):[]
 const prompts=turn?.followups||[]
 let body=bubble(turn?.userText)
  if(!prompts.length)body+=previewHtml(text,previous)
 else for(let i=0;i<=parts.length;i++){
  for(const [after,msg] of prompts)if(Math.max(0,parts.length-after)===i)body+=bubble(msg)
  if(i<parts.length)body+=previewHtml(parts[i])
 }
 if(!text&&turn?.reasoning)body+='<div class="reasoning" dir="auto" title="'+esc(L.workerCounts[0])+'"><div class="copy">'+markdown(turn.reasoning)+'</div></div>'
 return body?'<div class="conversation">'+body+'</div>':''
}
function bubble(text){
 return text?'<div class="userBubble" dir="auto">'+esc(text)+'</div>':''
}
function previewHtml(text,previous){
 if(!text)return ''
 const html='<div class="copy">'+markdown(text)+'</div>'
 if(previous===undefined||reduceMotion.matches)return html
 const shell=document.createElement('div')
 shell.innerHTML=markdown(previous)
 const old=shell.textContent
 shell.innerHTML=html
 const current=shell.textContent
 let start=0
 while(start<current.length&&current[start]===old[start])start++
 if(current.startsWith('…')){
  for(let n=Math.min(old.length,current.length-1);n>0;n--){
   if(old.endsWith(current.slice(1,n+1))){start=n+1;break}
  }
 }
 // Bound DOM work on long pastes. Never split a grapheme or animate Markdown syntax.
 start=Math.max(start,current.length-200)
 const walker=document.createTreeWalker(shell,NodeFilter.SHOW_TEXT)
 const nodes=[]
 let offset=0
 for(let node;node=walker.nextNode();){
  if(offset+node.length>start)nodes.push([node,offset])
  offset+=node.length
 }
 const delay=Math.min(7,120/Math.max(1,current.length-start-1))
 let index=0
 for(const [node,base] of nodes){
  const fragment=document.createDocumentFragment()
  let prefix=''
  for(const part of graphemes.segment(node.data)){
   if(base+part.index<start){prefix+=part.segment;continue}
   if(prefix){fragment.append(prefix);prefix=''}
   const span=document.createElement('span')
   span.className='reveal'
   span.style.animationDelay=Math.round(index++*delay)+'ms'
   span.textContent=part.segment
   fragment.append(span)
  }
  if(prefix)fragment.append(prefix)
  node.replaceWith(fragment)
 }
 return shell.innerHTML
}

function previewHeights(){
 const heights=new Map()
 for(const el of tree.querySelectorAll('[data-preview]')){
  if(el.getClientRects().length)heights.set(el.dataset.preview,el.getBoundingClientRect().height)
 }
 return heights
}
function fitPreviews(previous){
 const items=[]
 for(const el of tree.querySelectorAll('.preview:not(:empty)')){
  if(!el.getClientRects().length)continue
  const height=el.getBoundingClientRect().height
  const needed=Math.ceil(el.firstElementChild.getBoundingClientRect().height)
  items.push({el,height,needed})
 }
 if(!items.length)return
 const bottom=tree.lastElementChild.getBoundingClientRect().bottom-tree.getBoundingClientRect().top+tree.scrollTop
 const line=parseFloat(getComputedStyle(items[0].el).lineHeight)
 const minimum=Math.ceil(3*line) // Let the tree scroll before clipping a preview below three lines.
 let room=Math.floor(tree.clientHeight-bottom-parseFloat(getComputedStyle(tree).paddingBottom)+items.reduce((a,b)=>a+b.height,0))
 // Share spare space equally, redistributing the unused share of shorter messages.
 const replacing=items.some(({el,height,needed})=>needed+1<(previous?.get(el.dataset.preview)??height))
 items.sort((a,b)=>a.needed-b.needed)
 for(const [i,item] of items.entries()){
  const {el,height,needed}=item
  const share=room/(items.length-i)
  const target=Math.min(needed,Math.max(minimum,Math.floor(share/line)*line))
  room-=target
  const from=previous?previous.get(el.dataset.preview)??0:el.style.height?height:0
  if(!previous&&Math.abs(parseFloat(el.style.height)-target)<.5)continue
  for(const animation of el.getAnimations())animation.cancel()
  el.style.height=target+'px'
  if(!reduceMotion.matches&&from>0&&Math.abs(from-target)>1){
   const shrink=target<from
   el.animate([{height:from+'px'},{height:target+'px'}],{
    duration:replacing||shrink?290:230,delay:replacing?360:0,
    easing:'cubic-bezier(.22,.68,.28,1)',fill:'backwards'
   })
  }
 }
}
let frame=0
function scheduleFit(){
 if(!frame)frame=requestAnimationFrame(()=>{frame=0;fitPreviews()})
}
new ResizeObserver(scheduleFit).observe(tree)
tree.addEventListener('toggle',scheduleFit,true)
document.fonts.ready.then(scheduleFit)

function draw(changed){
 if(!data)return
 const q=$('#query').value.trim().toLowerCase(),all=data.nodes,map=new Map(all.map(n=>[n.id,n]))
 for(const n of all)n.kids=[]
 for(const n of all)map.get(n.parent)?.kids.push(n)
 const roots=all.filter(n=>!map.has(n.parent))
 function index(n){
  n.kids.forEach(index)
  n.waiting=waiting.has(n.id)||n.kids.some(c=>c.waiting)
  n.active=['running','blocked','waiting'].includes(n.status)
  n.live=n.active||!!n.botLive||n.kids.some(c=>c.live)
  indexIssue(n)
  n.hit=[n.title,n.engine,n.bot?.name,n.workspace,n.hostName,n.platform,n.harness,n.project,n.model,n.source].join(' ').toLowerCase().includes(q)||n.kids.some(c=>c.hit)
  n.kids.sort(order)
 }
 const order=(a,b)=>b.start-a.start||a.id.localeCompare(b.id)
 roots.forEach(index);roots.sort(order)
 const filters=[()=>true,n=>n.live||n.waiting,n=>n.issue||n.past]
 const found=roots.filter(n=>n.hit),visible=found.filter(filters[mode])
 shownClearable=clearableIssues(found)
 $('nav').innerHTML=[L.sessions,L.running,L.issues].map((x,i)=>{
  const count=found.filter(filters[i]).length
  const badge=i===2&&count?'<span class="issueCount">'+count+'</span>':count
  const tab='<button data-filter="'+i+'" aria-pressed="'+(mode===i)+'">'+x+' '+badge+'</button>'
  if(i===1)return '<span class="runningTab">'+tab+broom()+'</span>'
  if(i===2)return '<span class="runningTab">'+tab+(shownClearable.length?broomButton('clearIssues',L.clearIssues):'')+'</span>'
  return tab
 }).join('')
 function group(key,cls,title,body,def){
  const opened=openMap[key]??(mode||q?def:(initial[key]??=def))
  return '<details class="'+cls+'" data-key="'+esc(key)+'" '+(opened?'open':'')+'><summary>'+title+'</summary>'+body+'</details>'
 }
 function row(n){
  const shown=visibleKids(n)
  const status=n.active?n.status:n.botLive&&n.botLive!=='running'?'waiting':n.live?'running':waiting.has(n.id)?n.status:n.issue&&n.status==='completed'?'unknown':n.status
  const note=!n.active&&n.botLive?taskNames()[n.botLive]:status==='completed'?(n.past?L.failed:n.total>1?n.total+` ${L.turns}`:L.done):state(status)
  const agent=modelBadge(n)
  const name=(n.terminal?'<span class="termMark">&gt;_ '+esc(n.agent)+'</span> ':'')+botLabel(n)
  const marker='<span class="marker">'+indicator(status)+'</span>'
  let out='<div class="row '+(n.motion||'')+' '+(n.parent?'agent ':'')+(n.id===data.focus?'selected':'')+outcomeClass(n)+'">'+marker+'<button class="pick" data-id="'+esc(n.id)+'" title="'+esc(n.title)+' · '+esc(note)+' · '+esc([n.engine,n.model||L.unknownModel].filter(Boolean).join(' · '))+'"><span class="title">'+name+'</span>'+agent+'</button>'+issueButton(n)+launchButton(n)+'</div>'
  const progress=progressRow(n)
  if(shown.length){
   out+='<div class="branchStem">'+progress+'</div><div class="stack agents">'
   for(const child of shown)out+='<div class="twig">'+row(child)+'</div>'
   out+='</div>'
  }else out+=progress
  if(n.status==='running'||((n.preview||n.rounds[0]?.reasoning)&&waiting.has(n.id))||(!n.preview&&n.rounds[0]?.reasoning))out+='<div class="preview" data-preview="'+esc(n.id)+'">'+conversation(n.rounds[0],n.preview||'',changed?.get(n.id))+'</div>'
  out+=workerLine(n)
  return out
 }
 const buckets=new Map()
 for(const n of visible){
  if(!buckets.has(n.harness))buckets.set(n.harness,new Map())
  const b=buckets.get(n.harness)
  if(!b.has(n.wid))b.set(n.wid,[])
  b.get(n.wid).push(n)
 }
 renderCurrent(map.get(data.focus))
 if(live.open)paintLive()
 renderCredits(data.credits)
 if(fields.open)dshBridgeInfo()
 const prev=tree.scrollTop
 const top=tree.getBoundingClientRect().top
 const anchor=prev>0&&Array.from(tree.querySelectorAll('.pick')).find(el=>el.getBoundingClientRect().bottom>top)
 const offset=anchor&&anchor.getBoundingClientRect().top
 const ranks=['Orca','DSH','OpenCode','Codex Desktop','Antigravity','Trae','Qoder','Qoder CN']
 renderReport()
 let html=mode===1?attentionList(all.filter(n=>n.hit)):''
 for(const [h,projects] of [...buckets].sort(([a],[b])=>ranks.indexOf(a)-ranks.indexOf(b))){
  let content='',live=false
  const groups=new Map()
  for(const [id,ns] of [...projects].sort(([a,x],[b,y])=>x[0].project.localeCompare(y[0].project,locale)||Number(!!x[0].remote)-Number(!!y[0].remote)||[x[0].hostName,x[0].workspace].join().localeCompare([y[0].hostName,y[0].workspace].join(),locale)||a.localeCompare(b))){
   const running=ns.filter(x=>x.live).length
   live||=!!running
   const n=ns[0],nested=h==='Orca'&&!!n.workspace
   const body='<div class="stack">'+ns.map(row).join('')+'</div>'
   const opened=!!running||!!q||!!mode||['Antigravity','Trae','Qoder','Qoder CN'].includes(h)
   if(!nested){
    content+=group(h+id,'project',projectHeading(h,esc(n.project)),body,opened)
    continue
   }
   if(!groups.has(n.project))groups.set(n.project,{html:'',opened:false})
   const g=groups.get(n.project)
   g.opened||=opened
   const label=[n.hostName,n.workspace].filter(Boolean).join(' · ')
   g.html+=group(h+id,'project workspace','<span class="title" title="'+esc(label)+'">'+projectLabel(n)+'</span>',body,opened)
  }
  for(const [name,g] of groups)content+=group('project:'+h+':'+name,'project rootProject',projectHeading(h,esc(name)),g.html,g.opened)
  html+=group(h,'harness',appHeading(h),content,live||!!q||!!mode||['Orca','DSH','Antigravity','Trae','Qoder','Qoder CN'].includes(h))
 }
 const heights=previewHeights()
 tree.innerHTML=html?html+'<div aria-hidden="true"></div>':'<p class="hint">'+(mode===1&&!q?L.empty:L.noMatch)+'</p>'
 for(const n of all)delete n.motion
 fitPreviews(heights)
 tree.scrollTop=prev
 if(anchor){
  const same=Array.from(tree.querySelectorAll('.pick')).find(el=>el.dataset.id===anchor.dataset.id)
  if(same&&same.getClientRects().length)tree.scrollTop+=same.getBoundingClientRect().top-offset
 }
 for(const d of tree.querySelectorAll('details')){
  const before=d.open
  d.ontoggle=()=>{if(d.isConnected&&d.classList.contains('harness'))updateFold();if(d.isConnected&&(openMap[d.dataset.key]??before)!==d.open){openMap[d.dataset.key]=d.open;save()}}
 }
 updateFold()
 let picked=map.get(selected),root=picked
 while(root?.parent)root=map.get(root.parent)
 if(!visible.includes(root)&&!(info.hidden===false&&picked&&picked.id===reviewed))picked=visible[0]
 if(picked&&selected!==picked.id){
  selected=picked.id
 }
 show(picked)
}
function show(n){
 if(!n){info.innerHTML='';return}
 if((n.terminal||n.remote)&&!n.rounds.length){
  info.innerHTML='<div class="line"><b class="title">'+esc(n.title)+'</b><small>'+esc(state(n.status))+'</small></div><div class="hint">'+(n.remote?'Orca':'Terminal')+' · '+esc(n.agent)+' · '+esc(n.project)+' · '+stamp(n.last)+'</div>'
  info.dataset.id=n.id
  return
 }
 const savedSections=[...info.querySelectorAll('.tasks')].map(d=>d.open);const pos=lastSelected===n.id?info.scrollTop:0,expanded=lastSelected===n.id&&info.querySelector('.history')?.open
 lastSelected=n.id
 const all=n.activity?.length?n.activity:n.logs.map(l=>[l.time,'tool',l.state])
 const samples=all.filter(e=>e[1]!=='thinking'),times=all.map(e=>e[0])
 const end=times.length?Math.max(...times):0,width=times.length?Math.max(60000,end-Math.min(...times)):60000
 const bins=Array(36).fill(0),fails=Array(36).fill(0),thinks=Array(36).fill(0)
 const slot=t=>Math.max(0,35-Math.floor(36*(end-t)/width))
 for(const [t,kind,state] of all)if(kind==='thinking')thinks[slot(t)]++
 for(const [t,kind,state] of samples){const i=slot(t);bins[i]++;if(state==='failed')fails[i]++}
 const maxBin=Math.max(1,...bins)
 const graph=times.length?'<div class="bars">'+bins.map((x,i)=>'<i class="'+[x?'':'off',thinks[i]?'think':'',fails[i]?'fail':''].filter(Boolean).join(' ')+'" style="height:'+(thinks[i]?29:Math.max(1,x*29/maxBin))+'px"></i>').join('')+`</div><div class="line hint">${L.activity} · `+samples.length+` ${L.calls}<small>`+clock(end)+'</small></div>':''
 const history=n.messages?.length?n.messages.map(([role,text])=>role==='user'?bubble(text):previewHtml(text)).join(''):n.rounds.map((r,i)=>'<div class="turn"><div class="line">'+(n.total>1?'#'+(n.total-i)+` ${L.turns}`:L.history)+'<small>'+esc(state(r.status))+' · '+esc(r.count)+` ${L.calls}</small></div><time>`+stamp(r.start)+'</time><div class="hint">'+esc(r.model)+'</div>'+(r.reply!==undefined?conversation(r,r.reply):'<p>'+esc(r.detail)+'</p>')+'</div>').join('')
 const opened=info.dataset.id===n.id?new Set(Array.from(info.querySelectorAll('.command[open]'),e=>e.dataset.log)):new Set()
 const logs=n.logs.map(l=>{
  const label=esc(l.name)+(l.command?' · '+esc(l.command):'')
  const line='<time>'+clock(l.time)+'</time><span class="title">'+label+'</span><small>'+esc(l.state==='completed'?L.done:state(l.state))+'</small>'
  const failed=l.state==='failed'||l.state==='error'
  if(!l.command)return '<div class="line'+(failed?' failedLine':'')+'">'+line+'</div>'
  const key=String(l.time)
  return '<details class="command'+(failed?' failedLine':'')+'" data-log="'+esc(key)+'" '+(opened.has(key)?'open':'')+'><summary class="line">'+line+'</summary><code>'+esc(l.command)+'</code></details>'
 }).join('')
 const extra=progressRow(n,true)+taskList(n.tasks,L.assignments)
 info.innerHTML='<div class="line"><b class="title" title="'+esc(n.title)+'">'+esc(n.title)+'</b><small>'+esc(state(n.status))+'</small></div><div class="hint">'+esc(n.model||n.source)+' · '+esc(n.count)+` ${L.calls} · `+stamp(n.last)+'</div>'+(n.status==='running'&&enabled("alerts")&&limits.idle&&metricsStore.describe(n,data.time).quiet>=limits.idle*60000?`<p>${L.idle} ≥ ${limits.idle} ${L.minutes}</p>`:'')+graph+extra+'<details class=history '+(expanded?'open':'')+'><summary>'+L.history+(n.total>1?'（'+esc(n.total)+` ${L.turns}）`:'')+'</summary>'+history+'</details>'+logs
 if(info.dataset.id===n.id)info.querySelectorAll('.tasks').forEach((x,i)=>x.open=!!savedSections[i]);info.dataset.id=n.id;info.scrollTop=pos
}
let reviewed
function settleRows(){
 if(!mode||matchMedia('(prefers-reduced-motion: reduce)').matches)return draw()
 const positions=new Map([...tree.querySelectorAll('.pick')].map(el=>[el.dataset.id,el.getBoundingClientRect().top]))
 draw()
 for(const el of tree.querySelectorAll('.pick')){
  const dy=positions.get(el.dataset.id)-el.getBoundingClientRect().top
  if(dy&&el.offsetWidth)el.parentElement.animate([{transform:'translateY('+Math.min(30,Math.max(-30,dy))+'px)',opacity:.65},{transform:'none',opacity:1}],{duration:180,easing:'ease-out'})
 }
}
function chooseSession(id,external=false,detailsOnly=false){
 const n=data?.nodes.find(node=>node.id===id)
 if(!n)return
 selected=id
 reviewed=n.waiting?id:null
 acknowledge(n);saveTracked()
 if(!detailsOnly&&(external||n.terminal||n.source==='Orca'))openSession(id)
 else{
  info.hidden=false
  $('#toggle').ariaExpanded='true'
  $('#toggle').textContent=L.details
 }
 save();reviewed?settleRows():draw()
}
tree.onclick=e=>{
 const btn=e.target.closest('button')
 if(btn?.dataset.attend){chooseSession(btn.dataset.attend,btn.dataset.jump==='true');return}
 if(btn?.dataset.read){
  const n=data.nodes.find(x=>x.id===btn.dataset.read)
  if(!markIssueRead(n))return
  saveReadIssues()
  draw()
  return
 }
 if(btn?.dataset.open)chooseSession(btn.dataset.open,true)
 else if(btn?.dataset.id)chooseSession(btn.dataset.id,false,e.shiftKey)
}
$('#toggle').onclick=e=>{info.hidden=!info.hidden;e.target.ariaExpanded=String(!info.hidden);e.target.textContent=L.details}
function updateFold(){
 const button=$('#fold'),groups=tree.querySelectorAll('.harness')
 button.disabled=!groups.length
 collapsed=groups.length>0&&Array.from(groups).every(d=>!d.open)
 button.title=collapsed?L.expand:L.collapse
 button.setAttribute('aria-label',button.title)
 button.querySelector('path').setAttribute('d',collapsed?'m7 9 5-5 5 5M7 15l5 5 5-5':'m7 5 5 5 5-5M7 19l5-5 5 5')
}
$('#fold').onclick=()=>{
 for(const group of tree.querySelectorAll('details[data-key]'))openMap[group.dataset.key]=collapsed
 save();draw()
}
$('nav').onclick=e=>{
 if(e.target.closest('#clearEnded')){
  waiting.clear();saveTracked();reviewed=null;settleRows();return
 }
 if(e.target.closest('#clearIssues')){
  let changed=false
  for(const n of shownClearable)changed=markIssueRead(n)||changed
  shownClearable=[]
  if(changed){saveReadIssues();settleRows()}
  return
 }
 if(e.target.dataset.filter){reviewed=null;mode=+e.target.dataset.filter;filterChanged()}
}
function filterChanged(){
 if(mode||$('#query').value.trim()){
   stored??=openMap
   openMap={}
 }else if(stored){openMap=stored;stored=null}
 tree.scrollTop=0;draw()
}
$('#query').oninput=filterChanged
let lastSync=0
function syncAge(){
 if(!lastSync)return
 const elapsed=Math.max(0,Date.now()-lastSync)
 const seconds=elapsed<=10000?0:Math.floor(elapsed/1000)
 const [unit,scale]=seconds<60?['second',1]:seconds<3600?['minute',60]:seconds<86400?['hour',3600]:['day',86400]
 const count=Math.floor(seconds/scale)
 const age=locale==='zh'?(seconds===0?'刚刚':count+' '+({second:'秒',minute:'分',hour:'小时',day:'天'})[unit]+'前'):
  new Intl.RelativeTimeFormat(locale,{numeric:'auto'}).format(count===0?0:-count,unit)
 $('#sync').textContent=L.synced+' '+age
 $('#sync').title=stamp(lastSync)
}
let polling=false
async function pollPreviews(){
 if(polling||busy||document.hidden||!data)return
 const current=data
 const running=new Map(current.nodes.filter(n=>n.source==='Orca'&&!n.remote&&!n.terminal&&n.status==='running').map(n=>[n.id,n]))
 if(!running.size)return
 polling=true
 try{
  const result=await window.orca.plugin.request('previews',{}, {timeoutMs:2000})
  if(busy||current!==data||!result)return
  if(result['@reset']?.length){
   for(const id of result['@reset'])if(running.has(id))running.get(id).preview=''
   draw()
   void sync()
   return
  }
  if(Object.hasOwn(result,'@focus')&&result['@focus']!==current.focus){
   current.localFocus=result['@focus']
   current.focus=remoteFocus(current.nodes,result['@focus'])
   for(const b of tree.querySelectorAll('.pick'))b.parentElement.classList.toggle('selected',b.dataset.id===current.focus)
   renderCurrent(current.nodes.find(n=>n.id===current.focus))
  }
  let updated=false
  for(const el of tree.querySelectorAll('[data-preview]')){
   const n=running.get(el.dataset.preview)
   if(!n)continue
   const text=result[n.id]
   if(typeof text!=='string'||!text||text===n.preview)continue
   el.innerHTML=conversation(n.rounds[0],text,n.preview||'')
   metricsStore.output(n,Date.now())
   n.preview=text
   updated=true
  }
  if(updated)fitPreviews()
 }catch{/* The regular snapshot also refreshes previews. */}
 finally{polling=false}
}
async function sync(initial=false){
 if(busy)return
 busy=true
 let refresh=false
 try{
  if(initial!==true&&initial!==false)remoteNext=0
  void pollRemote()
  const result=await window.orca.plugin.request('snapshot',{initial:initial===true}, {timeoutMs:26000})
  if(result.error)throw Error(result.error==='python'?L.python:L.readError)
  result.nodes.push(...remoteData.nodes.map(n=>({...n})))
  result.localFocus=result.focus
  result.focus=remoteFocus(result.nodes,result.focus)
  result.warnings.push(...remoteData.warnings.map(name=>name+' · '+L.readError))
  const localize=value=>value.replace(/@(activity|history|readError|assignments)\b/g,(_,key)=>L[key])
  for(const n of result.nodes){
   if(n.project==='@bots')n.project=L.bots
   if(n.project==='@workspace')n.project=L.workspace
   if(n.title==='@untitled')n.title=L.untitled
   if(n.title==='@agent')n.title=L.agent
   for(const t of n.progress?.trees||[])if(t.title==='@tree')t.title=L.tree
   for(const l of n.logs)if(l.name==='OpenCode · @assignments')l.name=localize(l.name)
   for(const r of n.rounds)if(/^(@agent · |Codex · @readError)/.test(r.detail))r.detail=r.detail.replace('@agent',L.agent).replace('@readError',L.readError)
  }
  result.warnings=result.warnings.map(localize)
  const changed=trackChanges(result)
  if(seedIssues){seedHistoricalIssues(result.nodes);seedIssues=false}
  metricsStore.observe(result)
  markChanges(result)
  previousLive.clear();data=result;saveTracked();draw(changed)
  if(Date.now()>=noticeUntil)$('#notice').textContent=result.warnings.join(' · ')
  lastSync=data.time;syncAge()
  refresh=initial===true&&result.cached===true
 }catch(e){$('#notice').textContent=`${L.retry} · `+e.message;if(!lastSync){
   tree.querySelector('.connecting')?.remove()
   $('#sync').textContent=L.offline
  }}
 finally{busy=false;if(refresh)void sync()}
}
$('#reload').onclick=sync

function taskList(tasks,title){
 if(!tasks?.length)return ''
 const states={done:L.done,completed:L.done,blocked:L.blocked,in_progress:L.running,pending:L.pending,cancelled:L.cancelled,active:L.running}
 return '<details class="tasks"><summary>'+title+'（'+tasks.length+'）</summary>'+tasks.map(t=>'<div class="line"><span>'+esc(t.title)+(t.owner?' / '+esc(t.owner):'')+'</span><small>'+esc(states[t.state]||state(t.state))+'</small></div>').join('')+'</details>'
}
const dock=$('#current'),credits=$('#credits')
function replaceSection(el,html,id){
 const same=el.dataset.id===id,old=el.scrollTop, opened=[...el.querySelectorAll('details[open]')].map(d=>d.dataset.key)
 if(el.dataset.html===html&&same)return
 el.innerHTML=html;el.dataset.html=html;el.dataset.id=id
 if(same){
  for(const d of el.querySelectorAll('details'))d.open=opened.includes(d.dataset.key)
  el.scrollTop=old
 }
}
function renderCurrent(n){
 const head=`<button id="currentToggle" class="line dockHead" aria-controls="currentBody" aria-expanded="${currentOpen}"><b>${L.current}</b>`
 const open=currentOpen?'':' hidden'
 if(!n){replaceSection(dock,head+`<small>${L.noChat}</small></button><div id="currentBody"${open}></div>`,'none');return}
 const item=k=>'<div class="pinnedWrap'+outcomeClass(k)+'"><button class="line pinned" data-pick="'+esc(k.id)+'" title="'+esc(k.title)+' · '+esc(k.count)+` ${L.calls} · `+esc(state(k.status))+'">'+indicator(k.active||!k.botLive?k.status:k.botLive==='running'?'running':'waiting')+'<span class="title">'+botLabel(k)+'</span>'+modelBadge(k)+'</button>'+launchButton(k)+'</div>'
 const node=k=>{
  const kids=visibleKids(k)
  let out='<div class="dockNode">'+item(k)
  if(kids.length)out+='<div class="dockBranchStem">'+progressRow(k)+'</div><div class="dockAgents">'+kids.map(node).join('')+'</div>'
  else out+=progressRow(k)
  return out+workerLine(k)+'</div>'
 }
 const kids=visibleKids(n)
 let body=item(n)
 if(kids.length)body+='<div class="dockBranchStem">'+progressRow(n)+'</div><div class="dockAgents">'+kids.map(node).join('')+'</div>'
 else body+=progressRow(n)
 if(!n.kids.length)body+=`<div class="hint">${L.noAgents}`+(n.logs.length?`　${L.activity} `+esc(n.logs[0].name)+' '+clock(n.logs[0].time):'')+'</div>'
 body+=workerLine(n)
 replaceSection(dock,head+'<small>'+esc([...new Set([n.project,n.hostName,n.workspace].filter(Boolean))].join(' / '))+'</small></button><div id="currentBody"'+open+'>'+body+'</div>',n.id)
}
dock.onclick=e=>{
 const fold=e.target.closest('#currentToggle')
 if(fold){
  currentOpen=!currentOpen
  fold.setAttribute('aria-expanded',String(currentOpen))
  const body=$('#currentBody');if(body)body.hidden=!currentOpen
  try{localStorage.setItem('currentOpen',currentOpen?'1':'0')}catch{}
  return
 }
 const jump=e.target.closest('[data-open]')
 if(jump){chooseSession(jump.dataset.open,true);return}
 const id=e.target.closest('[data-pick]')?.dataset.pick
 if(!id)return
 if(data.nodes.some(n=>n.id===id&&n.source==='Orca')){chooseSession(id,false,e.shiftKey);return}
 acknowledge(data.nodes.find(n=>n.id===id));saveTracked()
 selected=id;mode=0;$('#query').value='';info.hidden=false;$('#toggle').textContent=L.details;$('#toggle').ariaExpanded='true'
 filterChanged();save()
}
function renderCredits(c){
 credits.hidden=!c||(!c.groups.length&&!c.windows.length&&c.total==null)
 if(credits.hidden){replaceSection(credits,'','missing');return}
 const num=x=>Number.isFinite(x)?x.toLocaleString(locale,{maximumFractionDigits:2}):'—'
 const sum=g=>g.accounts.some(a=>Number.isFinite(a.balance))?num(g.accounts.reduce((r,a)=>r+(a.balance||0),0)):'—'
 const age=Math.max(0,Math.floor((data.time-c.at)/60000))
 const soon=x=>x>0?`<span class="soon">${L.expiring} `+num(x)+'</span>':''
 let html=`<details data-key="quota"><summary title="DSH ${L.credits}">DSH `+num(c.total)+soon(c.soon)+`</summary><div class="quotaBody"><div class="hint">${L.balance} `+stamp(c.at)+(age>=10?'　⏱ '+age+` ${L.minutes}`:'')+'</div>'
 for(const g of c.groups){
  const limited=g.accounts.filter(x=>x.limited).length
  const exp=g.accounts.reduce((s,x)=>s+(x.soon||0),0)
  html+='<details data-key="'+esc(g.name)+'"><summary>'+esc(g.name)+soon(exp)+'<small>'+(limited?limited+` ${L.limited}　`:'')+sum(g)+'</small></summary>'
  html+=g.accounts.map((a,i)=>`<div class="line">${L.account} `+(i+1)+(a.current?` · ${L.selected}`:'')+soon(a.soon)+'<small>'+(a.limited?`${L.limited}　`:'')+num(a.balance)+'</small></div>').join('')+'</details>'
 }
 if(c.windows.length)html+=`<b>OpenCode Go · ${L.usage}</b>`+c.windows.map(w=>'<div class="line">'+esc(w.label)+'　'+num(w.percent)+'%<small>'+esc(w.resetText)+'</small></div>').join('')
 replaceSection(credits,html+'</div></details>','quota')
}
function closeQuota(){credits.querySelector('details')?.removeAttribute('open')}
document.addEventListener('pointerdown',e=>{if(!credits.contains(e.target))closeQuota()})
document.addEventListener('keydown',e=>{if(e.key==='Escape')closeQuota()})
const live=$('#live'),liveBody=$('#liveBody')
let liveId,section,treeId,fullGoal=false,fullTeam=false
const marks={
 goal:'<circle cx="10" cy="14" r="8"/><circle cx="10" cy="14" r="4"/><path d="M10 14L20 4M16 8V4l4-3v4h3l-3 3Z"/>',
 team:'<circle cx="9" cy="7" r="4"/><path d="M2 21v-2a7 6 0 0 1 14 0v2M16 3a4 4 0 0 1 0 8m2 3q4 1 4 7"/>',
 plan:'<path d="M21 12v7a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h10M8 10l4 4L22 3"/>',
 shared:'<path d="M4 6h16M4 12h16M4 18h16"/>'
}
const glyph=k=>'<svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linejoin="round" stroke-linecap="round" aria-hidden="true">'+marks[k]+'</svg>'
const taskNames=()=>({waiting:L.botWait,attention:L.attention,cancelled:L.cancelled,unknown:L.unknown,completed:L.done,running:L.running,blocked:L.blocked,pending:L.pending})
const weight=rows=>rows.reduce((sum,t)=>sum+(t.weight||1),0)
function metrics(n,which){
 const p=n.progress||{},g=p.goal,trees=p.trees||[],tr=trees.find(x=>x.id===which)||trees[0]
 const leaves=(tr?.rows||[]).filter(t=>!t.group&&t.state!=='cancelled')
 const done=weight(leaves.filter(t=>t.state==='completed'))
 const members=n.kids||[],working=members.filter(m=>m.live)
 return {g,trees,tr,leaves,done,members,working}
}
function orderedTasks(rows){
 return rows.some(t=>Number.isFinite(t.number))?[...rows].sort((a,b)=>(a.number??Infinity)-(b.number??Infinity)):rows
}
function segments(rows){
 if(!rows.length)return ''
 const ordered=orderedTasks(rows)
 return '<span class="segments '+(ordered.length>14?'continuous':'')+'">'+ordered.map(t=>{
  const width=t.state==='pending'?0:Math.min(1,Math.max(0,t.progress||1))*100
  return '<span class="track" style="flex-grow:'+Number(t.weight||1)+'" title="'+esc(t.title+' · '+taskNames()[t.state])+'"><i class="color-'+t.state+'" style="width:'+width+'%"></i></span>'
 }).join('')+'</span>'
}
function progressRow(n,detail=false){
 const {g,tr,leaves,done,members,working}=metrics(n)
 const btn=(key,label,value,cls)=>'<button class="metric '+cls+'" data-live="'+esc(n.id)+'" data-section="'+key+'" '+(key==='team'?'aria-expanded="'+expandedTeams.has(n.id)+'" ':'')+'title="'+label+' '+esc(value)+'" aria-label="'+label+' '+esc(value)+'">'+glyph(key)+esc(value)+'</button>'
 let html=''
 if(g&&!['complete','paused'].includes(g.state))html+=btn('goal',L.goal,g.limit?Number(g.rounds)+'/'+Number(g.limit):L.goal,g.state==='blocked'?'bad':'good')
 if(members.length)html+=btn('team',detail?L.team:expandedTeams.has(n.id)?`${L.hide} · ${L.running}`:`${L.show} · ${L.running}`,working.length+'/'+members.length,working.length?'busy':'')
 if(!leaves.length&&tr?.rows.length)html+=btn('plan',L.cancelled,L.cancelled+' '+weight(tr.rows),'')
 if(leaves.length)html+=btn('plan',L.progress,done+'/'+weight(leaves),done?'good':'')
 if(!html&&(g||n.tasks?.length))html+=g?btn('goal',L.goal,g.state==='complete'?L.done:L.paused,''):btn('shared',L.shared,n.tasks.length,'')
 if(!html)return ''
 const activeKey=leaves.length?'plan':'shared'
 const actives=(leaves.length?orderedTasks(leaves):n.tasks||[]).filter(t=>(t.state==='running'||t.state==='in_progress'||t.state==='active')&&t.title)
 if(actives.length)html+='<button class="activeTask" data-live="'+esc(n.id)+'" data-section="'+activeKey+'" title="'+esc(actives.map(t=>t.title).join('\n'))+'">'+actives.map(t=>'<bdi>'+esc(t.title)+'</bdi>').join('<span class="taskSep"> · </span>')+'</button>'
 return '<div class="progressRow">'+(leaves.length?'<button class="progressBar" data-live="'+esc(n.id)+`" data-section="plan" aria-label="${L.tree}">`+segments(leaves)+'</button>':'')+'<div class="line">'+html+'</div></div>'
}
function paintLive(){
 const n=data.nodes.find(x=>x.id===liveId)
 if(!n){live.close();return}
 const {g,tr,trees,leaves,done,members,working}=metrics(n,treeId)
 const tabs=[['goal',L.goal,g],['team',L.team,members.length],['plan',L.tree,tr],['shared',L.shared,n.tasks?.length]].filter(t=>t[2])
 if(!tabs.length){live.close();return}
 if(!tabs.some(t=>t[0]===section))section=tabs[0][0]
 $('#liveTitle').textContent=n.title
 let html='<div class="liveTabs">'+tabs.map(([id,label])=>'<button data-tab="'+id+'" aria-pressed="'+(section===id)+'">'+label+'</button>').join('')+'</div>'
 if(section==='goal'){
  const phase={active:L.running,blocked:L.blocked,complete:L.done,paused:L.paused}[g.state]||g.state
  html+='<h3>'+glyph('goal')+esc(phase)+` · ${L.goal}<small>`+(g.limit?'#'+esc(g.rounds)+'/'+esc(g.limit)+` ${L.turns}`:'')+'</small></h3><button class="objective '+(fullGoal?'':'clamp')+'" data-more="goal">'+esc(g.title)+'</button>'
  if(g.reason)html+='<p class="bad">'+esc(g.reason)+'</p>'
 }
 if(section==='team'){
  const shown=fullTeam?members:working.length?working:members.slice(0,4)
  html+='<h3>'+glyph('team')+`${L.team}<small>`+working.length+'/'+members.length+` ${L.running}</small></h3>`
  for(const m of shown){
   const mins=Math.floor(Math.max(0,(m.status==='running'?data.time:m.last)-m.start)/60000)
   html+='<div class="member"><div class="line">'+indicator(m.status)+'<span class="title" title="'+esc(m.title)+'">'+esc(m.title)+'</span>'+modelBadge(m)+'</div><div class="hint">'+esc(state(m.status))+'　'+(mins?mins+` ${L.minutes}`:`&lt;1 ${L.minutes}`)+'　'+esc(m.count)+` ${L.calls}`+(m.progress?.tokens?'　'+Intl.NumberFormat('en',{notation:'compact'}).format(m.progress.tokens)+' tokens':'')+'</div></div>'
  }
  if(fullTeam||shown.length<members.length)html+='<button class="more" data-more="team">'+(fullTeam?L.hide:`${L.show} · `+members.length+'')+'</button>'
 }
 if(section==='plan'){
  if(trees.length>1)html+=`<select aria-label="${L.tree}">`+trees.map((t,i)=>'<option value="'+i+'" '+(t===tr?'selected':'')+'>'+esc(t.title)+'</option>').join('')+'</select>'
  html+='<h3>'+glyph('plan')+esc(trees.length>1?L.progress:tr.title)+'<small>'+(leaves.length?done+'/'+weight(leaves)+' '+L.done:L.cancelled)+'</small></h3>'+segments(leaves)
  for(const t of tr.rows){
   const ratio=t.progress>0&&t.progress<1?Math.round(t.progress*100)+'% ':''
   html+='<div class="task '+(t.group?'groupTask':'')+'" style="padding-inline-start:'+Math.min(t.level,6)*12+'px">'+(t.group?'':'<i class="color-'+t.state+'"></i>')+'<span>'+esc(t.title)+'</span>'+(t.group?'':'<small>'+ratio+taskNames()[t.state]+'</small>')+'</div>'
   if(t.note)html+='<div class="taskNote">'+esc(t.note)+'</div>'
  }
 }
 if(section==='shared')html+=`<h3>${L.shared}</h3>`+n.tasks.map(t=>'<div class="task"><span>'+esc(t.title)+'<div class="hint">'+esc(t.owner)+'</div></span><small>'+esc(({completed:L.done,in_progress:L.running,pending:L.pending,blocked:L.blocked})[t.state]||t.state)+'</small></div>').join('')
 if(liveBody.dataset.html!==html){
  const y=liveBody.scrollTop
  liveBody.innerHTML=html;liveBody.dataset.html=html;liveBody.scrollTop=y
 }
}
document.addEventListener('click',e=>{
 const btn=e.target.closest('[data-live]')
 if(!btn)return
 e.stopPropagation()
 if(btn.dataset.section==='team'&&!btn.closest('#info')){
  const k=btn.dataset.live
  if(expandedTeams.has(k))expandedTeams.delete(k);else expandedTeams.add(k)
  draw();return
 }
 liveId=btn.dataset.live;section=btn.dataset.section;treeId=null;fullGoal=fullTeam=false
 paintLive();live.showModal();liveBody.scrollTop=0
},true)
$('#dismiss').onclick=()=>live.close()
live.onclick=e=>{
 if(e.target===live){live.close();return}
 const b=e.target.closest('button')
 if(!b)return
 if(b.dataset.tab){section=b.dataset.tab;liveBody.scrollTop=0}
 if(b.dataset.more==='team')fullTeam=!fullTeam
 if(b.dataset.more==='goal')fullGoal=!fullGoal
 paintLive()
}
liveBody.onchange=e=>{
 if(e.target.tagName!=='SELECT')return
 treeId=data.nodes.find(n=>n.id===liveId).progress.trees[+e.target.value].id
 paintLive();liveBody.scrollTop=0
}
const picker=$('#language')
picker.add(new Option('Orca',''))
for(const [code,strings] of Object.entries(languages))picker.add(new Option(strings.language,code))
picker.value=preference
function translate(){
 document.documentElement.lang=locale
 document.documentElement.dir=['ar','ur'].includes(locale)?'rtl':'ltr'
 for(const [id,label] of Object.entries({query:L.search,fold:collapsed?L.expand:L.collapse,reload:L.refresh,settings:L.fields,closeFields:L.close,current:L.current,dismiss:L.close,language:L.locale})){
  const el=$('#'+id)
  el.setAttribute('aria-label',label)
  el.title=label
 }
 $('#query').placeholder=L.search
 $('#toggle').textContent=L.details
 const loading=tree.querySelector('.connecting span')
 if(loading)loading.textContent=L.connecting
 else if(lastSync)syncAge()
 else $('#sync').textContent=L.offline
 $('#code').textContent=locale.toUpperCase()
}
picker.onchange=()=>{
 try{localStorage.setItem('language',picker.value)}catch{}
 locale=choose(picker.value||hostLang)
 L=languages[locale]
 translate();draw();sync()
}
translate();applyViewOptions();updateFold();sync(true);setInterval(sync,4000);setInterval(pollPreviews,300);setInterval(()=>{syncAge();updateTimers()},1000)
