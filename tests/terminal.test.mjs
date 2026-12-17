import test from 'node:test'
import assert from 'node:assert/strict'
import {mkdtempSync,rmSync} from 'node:fs'
import {tmpdir} from 'node:os'
import {join} from 'node:path'
import {workspaceFor,attachTerminals} from '../terminal.mjs'
import activate,{deactivate} from '../worker.mjs'

const workspaces=['a','b'].map(id=>({id,name:id,path:'/project/'+id,status:{terminalCount:1}}))
test('unique worktree match and exact local session merge',()=>{
 const w=workspaces[0]
 assert.equal(workspaceFor(workspaces,'repo::/project/a'),w)
 assert.equal(workspaceFor([w,{...w,id:'z'}],'repo::/project/a'),undefined)
 const data={nodes:[{id:'Codex:codex:123',model:'demo'}]}
 const row={workspace:w,agent:{agent:'codex',terminalId:'pane',state:'working',sessionId:'123'}}
 const routes=attachTerminals(data,[row,row],new Map())
 assert.equal(data.nodes.length,1)
 assert.equal(data.nodes[0].model,'demo')
 assert.equal(routes.get('Codex:codex:123').terminalId,'pane')
})

test('only live terminal routes may focus, same titles across workspaces',async()=>{
 const dir=mkdtempSync(join(tmpdir(),'agent-tree-'))
 const env={...process.env}
 const handlers={},calls=[]
 let state='working'
 try{
  for(const k of ['USERPROFILE','HOME','CODEX_HOME','DSH_HOME','ORCA_USER_DATA_PATH','APPDATA','XDG_DATA_HOME'])process.env[k]=dir
  activate({panels:{handle:(name,fn)=>handlers[name]=fn},host:{call:async(name,input)=>{
   if(name==='workspace.list')return {workspaces}
   if(name==='agents.list')return {agents:state?[{agent:'codex',terminalId:input.workspaceId,title:'same',state,stateStartedAt:50},{agent:'codex',terminalId:null,state}]:[]}
   assert.equal(name,'terminal.focus')
   calls.push(input.terminalId)
   return {focused:true}
  }}})
  const data=await handlers.snapshot()
  const rows=data.nodes.filter(n=>n.terminal)
  assert.equal(rows.length,2)
  const {id}=rows.find(n=>n.project==='b')
  for(const [next,expected] of [['waiting','waiting'],['blocked','blocked'],['done','completed']]){
   state=next
   assert.equal((await handlers.snapshot()).nodes.find(n=>n.id===id).status,expected)
  }
  assert.equal((await handlers.openSession({id})).opened,true)
  state=null
  await handlers.snapshot()
  assert.equal((await handlers.openSession({id})).opened,false)
  assert.deepEqual(calls,['b'])
 }finally{
  deactivate()
  process.env=env
  rmSync(dir,{recursive:true,force:true,maxRetries:3})
 }
})
import {chats,platformFor} from '../remote.mjs'
test('paired chats have host-scoped ids and no local navigation',()=>{
 const a={kind:'chat',orcaSessionId:'chat',agent:'codex',state:'waiting',title:'Demo',updatedAt:123}
 const one=chats({name:'Mac',id:'a'},[a,{...a,kind:'terminal'}])
 assert.equal(one.length,1)
 assert.equal(one[0].status,'waiting')
 assert.notEqual(one[0].id,chats({name:'Mac',id:'b'},[a])[0].id)
 assert.ok(one[0].remote)
})

test('remote workspace carries the platform, not the project',()=>{
 const a={kind:'chat',orcaSessionId:'chat',agent:'codex',state:'working',repo:'Atlas',workspace:'main',worktreeId:'repo::/Users/demo/atlas'}
 const [n]=chats({id:'a',name:'Studio'},[a])
 assert.equal(n.platform,'macOS')
 assert.equal(n.project,'Atlas')
 assert.equal(n.workspace,'main')
 assert.equal(platformFor({},[{worktreeId:'repo::D:/demo'}]),'Windows')
 assert.equal(platformFor({platform:'darwin'},[]),'macOS')
 assert.equal(platformFor({},[]),'remote')
})

test('paired devices default on, including later additions, respecting exclusions',async()=>{
 const {remoteReader}=await import('../remote.mjs')
 const hosts=[{kind:'local',id:'local'},{kind:'environment',id:'mac'}]
 const calls=[]
 const run=async (cmd,...args)=>{
  if(cmd==='host')return {hosts}
  calls.push(args.at(-1))
  return {agents:[]}
 }
 await remoteReader(run)({excluded:[]})
 assert.deepEqual(calls,['mac'])
 hosts.push({kind:'environment',id:'new'})
 await remoteReader(run)({excluded:['mac']})
 assert.deepEqual(calls,['mac','new'])
 await remoteReader(run)({ids:[]})
 assert.deepEqual(calls,['mac','new'])
})
