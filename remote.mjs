import {execFile} from 'node:child_process'
import {join} from 'node:path'
import {promisify} from 'node:util'
import {createHash} from 'node:crypto'

async function cli(...args){
 const path=join(process.resourcesPath,'bin',process.platform==='win32'?'orca.exe':'orca')
 const {stdout}=await promisify(execFile)(path,[...args,'--json'],{windowsHide:true,timeout:5500,maxBuffer:4194304})
 const response=JSON.parse(stdout)
 if(!response.ok)throw Error('Orca CLI')
 return response.result
}
const states={working:'running',done:'completed',waiting:'waiting',blocked:'blocked'}
export function platformFor(host,agents){
 const platform=String(host.platform||'').toLowerCase()
 if(/^(darwin|macos|mac)$/.test(platform))return 'macOS'
 if(/^(win32|windows|win)$/.test(platform))return 'Windows'
 if(platform==='linux')return 'Linux'
 const paths=agents.map(a=>String(a.worktreeId||'').split('::').pop())
 if(paths.some(p=>/^\/Users\//.test(p)))return 'macOS'
 if(paths.some(p=>/^[a-z]:[\\/]/i.test(p)))return 'Windows'
 if(paths.some(p=>/^\/home\//.test(p)))return 'Linux'
 return 'remote'
}
export function chats(host,agents){
 const platform=platformFor(host,agents)
 return agents.filter(a=>a.kind==='chat'&&a.orcaSessionId&&Object.hasOwn(states,a.state)).map(a=>{
  const project=a.repo||'Orca'
  const wid=createHash('sha256').update(JSON.stringify([host.id,a.worktreeId])).digest('hex').slice(0,20)
  return {id:'Remote:'+host.id+':'+a.orcaSessionId,remote:true,source:'Orca',harness:'Orca',
   project,wid,platform,hostName:host.name,workspace:a.workspace||a.repo||"Orca",parent:null,agent:a.agent,engine:({opencode:'OpenCode',codex:'Codex',dsh:'DSH',antigravity:'Antigravity'})[a.agent]||null,
   title:String(a.title||a.agent||'Orca').slice(0,140),status:states[a.state],last:a.updatedAt,start:0,
   preview:String(a.lastAssistantMessage||'').slice(-2048),
   total:0,model:'',count:0,rounds:[],tasks:[],logs:[],progress:{}}
 })
}
export function remoteReader(run=cli){
 let hosts=[],until=0
 return async input=>{
  if(Date.now()>until){
   hosts=(await run('host','list')).hosts.filter(h=>h.kind==='environment'&&/^[a-zA-Z0-9_-]+$/.test(h.id)).map(({id,name,platform})=>({id,name,platform:platform||''}))
   until=Date.now()+60000
  }
  const selected=hosts.filter(h=>Array.isArray(input?.excluded)?!input.excluded.includes(h.id):input?.ids?.includes(h.id))
  const results=await Promise.all(selected.map(async h=>{
   try{
    const result=await run('agent','list','--environment',h.id)
    return {nodes:chats(h,result.agents),warning:result.truncated?h.name:null}
   }catch{return {nodes:[],warning:h.name}}
  }))
  return {hosts,nodes:results.flatMap(x=>x.nodes),warnings:results.map(x=>x.warning).filter(Boolean)}
 }
}
