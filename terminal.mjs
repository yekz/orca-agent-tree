import {createHash} from 'node:crypto'
import {normalize} from 'node:path'

function fingerprint(key){
 return createHash('sha256').update(key).digest('hex').slice(0,24)
}
function pathKey(value){
 const key=normalize(value).replaceAll('\\','/').replace(/\/$/,'')
 return process.platform==='win32'?key.toLowerCase():key
}
export function workspaceFor(workspaces,raw){
 const direct=workspaces.find(w=>w.id===raw)
 if(direct)return direct
 const i=raw.indexOf('::')
 if(i<0)return
 const path=pathKey(raw.slice(i+2))
 const matches=workspaces.filter(w=>(!w.hostId||w.hostId==='local')&&w.path&&pathKey(w.path)===path)
 if(matches.length===1)return matches[0]
}
const stateMap={working:'running',waiting:'waiting',blocked:'blocked',done:'completed'}
export async function listTerminals(host,workspaces){
 const rows=[]
 const todo=workspaces.filter(w=>w.status?.terminalCount!==0)
 async function read(){
  while(todo.length){
   const workspace=todo.shift()
   try{
    const {agents}=await host.call('agents.list',{workspaceId:workspace.id})
    for(const a of agents){
     if(!a.terminalId||!a.agent||!Object.hasOwn(stateMap,a.state))continue
     rows.push({workspace,agent:a})
    }
   }catch{/* A workspace can close while reading the list. */}
  }
 }
 await Promise.all(Array.from({length:Math.min(todo.length,4)},read))
 return rows
}
function matchingLocalSession(nodes,workspace,agent){
 if(!agent.sessionId||workspace.hostId&&workspace.hostId!=='local')return
 const source=({codex:'Codex',opencode:'OpenCode',dsh:'DSH'})[agent.agent.toLowerCase()]
 if(!source)return
 const id=source+':'+(source==='Codex'?'codex:':'')+agent.sessionId
 return nodes.find(n=>n.id===id&&!n.parent&&!n.terminal)
}
export function attachTerminals(data,rows,previous){
 const routes=new Map()
 const seen=new Set()
 for(const {workspace:w,agent:a} of rows){
  if(seen.has(a.terminalId))continue
  seen.add(a.terminalId)
  const local=matchingLocalSession(data.nodes,w,a)
  const uid=fingerprint(JSON.stringify([w.id,a.terminalId,a.sessionId||null]))
  const key=local?.id||'Terminal:'+uid
  const start=previous.get(key)?.start||local?.start||a.stateStartedAt||data.time
  const status=stateMap[a.state]
  const title=(a.task?.title||a.title||local?.title||a.agent).slice(0,120)
  const n=local||{id:key,parent:null,source:'Orca',total:0,count:0,rounds:[],tasks:[],logs:[],model:'',progress:{}}
  Object.assign(n,{harness:'Orca',terminal:true,agent:a.agent,canOpen:false,
   project:w.project&&w.project!==w.name?w.project+' / '+w.name:w.name,
   wid:fingerprint(w.id),branch:w.branch||n.branch,title,status,start,last:a.stateStartedAt||start})
  if(status==='running')n.turnStart=local?.turnStart||a.stateStartedAt
  else delete n.turnStart
  if(!local)data.nodes.push(n)
  routes.set(key,{terminalId:a.terminalId,start})
 }
 return routes
}
