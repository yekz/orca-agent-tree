import { test } from 'node:test'
import assert from 'node:assert/strict'
import { monitor,attention } from '../monitor.js'

const t=new Date(2026,11,17,12).getTime()
const n={id:'s',status:'running',start:t-9000,turnStart:t,count:0,project:'demo',logs:[],model:'model',progress:{tokens:100}}
test('only explicit waits and open questions in this turn',()=>{
 assert.equal(attention(n),undefined)
 assert.equal(attention({...n,status:'blocked'}).kind,'blocked')
 const log={time:t,state:'running',name:'request_user_input'}
 assert.equal(attention({...n,logs:[log]}).kind,'waiting')
 for(const l of [{...log,time:t-1},{...log,state:'completed'},{...log,name:'shell'}])
  assert.equal(attention({...n,logs:[l]}),undefined)
})
test('daily report excludes gaps, historical totals and cached data',()=>{
 let saved
 const storage={getItem:()=>saved,setItem:(_,v)=>saved=v}
 const m=monitor(storage)
 m.observe({time:t-100,cached:true,nodes:[n]})
 m.observe({time:t,nodes:[n]})
 m.observe({time:t+4000,nodes:[{...n,progress:{tokens:240},preview:'private text',count:3},{...n,id:'k',parent:'s',start:t+1}]})
 assert.equal(m.stats.ms,4000)
 assert.equal(m.stats.agents,1)
 assert.equal(m.stats.calls,3)
 assert.deepEqual(m.stats.models,[['model',140]])
 assert.ok(!saved.includes('private text'))
 m.observe({time:t+8000,nodes:[{...n,status:'completed',turnStart:undefined}]})
 assert.equal(m.stats.done,1)
 assert.equal(monitor(storage).stats.done,1)
 m.observe({time:t+48000,nodes:[n]})
 assert.equal(m.stats.ms,4000)
 m.observe({time:t+86400000,nodes:[n]})
 assert.equal(m.stats.done,0)
 assert.equal(m.stats.ms,0)
})
test('output breaks silence, repeated commands require three failures',()=>{
 const m=monitor({})
 m.observe({time:t,nodes:[{...n,tps:60}]})
 m.observe({time:t+4000,nodes:[{...n,tps:5}]})
 m.output(n,t+4100)
 const log={name:'shell',command:'build',time:t,state:'failed'}
 const s=m.describe({...n,logs:[log,log,log]},t+4200)
 assert.equal(s.quiet,100)
 assert.equal(s.repeated,true)
 assert.equal(s.drop,60)
 assert.equal(s.bins.reduce((x,y)=>x+y),4)
 assert.ok(!m.describe({...n,logs:[log,log,{...log,state:'completed'}]},t+4200).repeated)
})

test('activity samples separate thinking and failed tool bins from tool bins',()=>{
 const m=monitor({})
 const base=t+15000
 const activity=[
  [base-10000,'thinking','completed'],
  [base-10000,'thinking','completed'],
  [base-5000,'tool','failed'],
  [base-5000,'tool','completed'],
  [base-5000,'tool','completed'],
 ]
 const s=m.describe({...n,activity},base)
  const thinkCount=s.thinkBins.reduce((x,y)=>x+y)
  const toolCount=s.bins.reduce((x,y)=>x+y)
  const failCount=s.failBins.reduce((x,y)=>x+y)
  assert.equal(thinkCount,2)
  assert.equal(toolCount,3)
  assert.equal(failCount,1)
  assert.ok(s.failBins.some((v,i)=>v&&s.bins[i]>=1&&!s.thinkBins[i]))
  assert.ok(s.thinkBins.some((v,i)=>v&&s.bins[i]===0))
  assert.equal(s.tools,3)
  assert.equal(s.thinking,2)
  assert.equal(s.failed,1)
})

test('failed legacy logs remain classified when activity samples are absent',()=>{
 const m=monitor({})
 const log={name:'shell',command:'build',time:t+5000,state:'failed'}
 const s=m.describe({...n,logs:[log]},t+15000)
 assert.equal(s.failed,1)
 assert.equal(s.failBins.reduce((x,y)=>x+y),1)
 assert.equal(s.commandFailed,1)
})
