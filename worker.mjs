import {remoteReader} from './remote.mjs'
import {workspaceFor,listTerminals,attachTerminals} from './terminal.mjs'
import {spawn} from 'node:child_process'
import {fileURLToPath} from 'node:url'
import {createInterface} from 'node:readline'
import {existsSync} from 'node:fs'
import {join,delimiter,isAbsolute} from 'node:path'
function interpreter(){
 const name=process.platform==='win32'?'python.exe':'python3'
 return (process.env.PATH||'').split(delimiter).filter(isAbsolute)
  .map(dir=>join(dir,name)).find(path=>existsSync(path))
}
let child, sequence=0, refreshing
const pending=new Map()
function disconnect(c,reason='collector'){
 if(c!==child)return
 child=null
 c.kill()
 for(const finish of pending.values())finish({error:reason})
}
function request(key=null,prepare=false){
 if(!child){
  const py=interpreter()
  if(!py)return Promise.resolve({error:'python'})
  const c=child=spawn(py,['-I','-B','-X','utf8',fileURLToPath(new URL('./collect_tree.py',import.meta.url))],{windowsHide:true,stdio:['pipe','pipe','ignore']})
  const fail=()=>disconnect(c)
  c.on('error',()=>disconnect(c,'python'));c.on('exit',fail);c.stdin.on('error',fail)
  createInterface({input:c.stdout}).on('line',line=>{
   if(child!==c)return
   try{
    const [id,result]=JSON.parse(line)
    pending.get(id)?.(result)
   }catch{fail()}
  })
 }
 const id=++sequence,c=child
 return new Promise(resolve=>{
  const timer=setTimeout(()=>{
   pending.get(id)?.({error:'timeout'})
   disconnect(c)
  },key===null?23000:10000)
  pending.set(id,result=>{clearTimeout(timer);pending.delete(id);resolve(result)})
  c.stdin.write(JSON.stringify([id,key,prepare])+'\n')
 })
}
export default function activate(orca){
 const host=orca.host
 const readRemote=remoteReader()
 let remoteRoutes=new Map()
 orca.panels.handle('remoteChats',async input=>{
  const result=await readRemote(input)
  remoteRoutes=new Map(result.nodes.map(n=>[n.id,n]))
  if(process.platform==='win32'&&result.nodes.length){
   const index=await request(null,result.nodes.map(n=>n.title))
   if(Number.isInteger(index)&&index>=0&&index<result.nodes.length)result.focus=result.nodes[index].id
  }
  return result
 })
 let latest=0,lastWorkspace,lastSwitch=0,switching=Promise.resolve()
 let terminals=new Map(),workspaces=[]
 let cached,expires
 const ttl=120000
 async function inventory(){
  const result=await host.call('workspace.list',{includeStatus:true})
  workspaces=result.workspaces
  return listTerminals(host,workspaces)
 }
 async function snapshot(){
  const [data,rows]=await Promise.all([request(),inventory().catch(()=>[])])
  if(data.nodes){
   terminals=attachTerminals(data,rows,terminals)
   if(!data.warnings?.length){
    cached=data
    clearTimeout(expires)
    expires=setTimeout(()=>{cached=undefined},ttl)
    expires.unref?.()
   }
  }
  return data
 }
 orca.panels.handle('previews',()=>request(null,'previews'))
 orca.panels.handle('snapshot',input=>{
  // A recreated panel can paint immediately. Live refreshes always bypass this cache.
  if(input?.initial===true&&cached&&Date.now()-cached.time<ttl)return {...cached,cached:true}
  return refreshing??=snapshot().finally(()=>{refreshing=null})
 })
 orca.panels.handle('openSession',async input=>{
  const key=input?.id
  if(typeof key!=='string'||!/^[A-Za-z0-9 :_.-]{8,300}$/.test(key))return {opened:false}
  const ticket=++latest
  if(key.startsWith('Remote:')){
   const target=remoteRoutes.get(key)
   if(!target||process.platform!=='win32')return {opened:false}
   const {title,hostName,project,workspace}=target
   if([...remoteRoutes.values()].filter(n=>n.title===title&&n.hostName===hostName&&n.project===project&&n.workspace===workspace).length!==1)return {opened:false}
   return request(key,{remote:true,title,hostName,project,workspace,count:1,index:0})
  }
  const terminal=terminals.get(key)
  if(terminal){
   await request(key,true)
   await switching
   if(ticket!==latest)return {opened:false,cancelled:true}
   const result=await host.call('terminal.focus',{terminalId:terminal.terminalId})
   return {opened:result.focused===true}
  }
  if(!key.startsWith('Orca:'))return request(key)
  const route=await request(key,true)
  if(!route.workspaceId)return {opened:false}
  const open=switching.then(async()=>{
   if(ticket!==latest)return
   const switchingBack=Date.now()-lastSwitch<3000&&lastWorkspace!==route.workspaceId
   if(!route.switchProject&&!switchingBack)return
   let match=workspaceFor(workspaces,route.workspaceId)
   if(!match){
    const result=await host.call('workspace.list',{})
    match=workspaceFor(result.workspaces,route.workspaceId)
   }
   if(!match)throw Error('Workspace unavailable')
   const result=await host.call('workspace.open',{workspaceId:match.id})
   if(!result.opened)throw Error('Workspace unavailable')
   lastWorkspace=route.workspaceId
   lastSwitch=Date.now()
  })
  switching=open.catch(()=>{})
  try{await open}catch{return {opened:false}}
  if(ticket!==latest)return {opened:false,cancelled:true}
  return request(key)
 })
}
export function deactivate(){if(child)disconnect(child)}
