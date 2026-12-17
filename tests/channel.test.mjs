import {test} from 'node:test'
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {runInNewContext} from 'node:vm'

const panel=readFileSync(new URL('../panel.js',import.meta.url),'utf8')
const badge=panel.slice(panel.indexOf('function modelBadge('),panel.indexOf('const waiting=new Set()'))
function render(node,channel=true){
 return runInNewContext(badge+';modelBadge(node)',{
  node,esc:String,signals:()=>({}),secondary:()=>({}),contextRing:()=>'',fieldKeys:['channel','model'],
  enabled:k=>k!=='channel'||channel
 })
}
test('DSH channel survives native and Orca model formats',()=>{
 for(const n of [{source:'DSH'},{source:'Orca',engine:'DSH'}]){
  for(const sep of ['/',' / ']){
   const row={...n,model:'workbuddy'+sep+'deepseek-v4.1-flash'}
   assert.match(render(row),/class="channel">WorkBuddy</)
   assert.doesNotMatch(render(row,false),/class="channel"/)
   assert.match(render({...row,model:'trae'+sep+'deepseek-v4.1-flash'}),/class="channel">Trae</)
  }
 }
 assert.doesNotMatch(render({source:'DSH',model:'deepseek-v4.1-flash'}),/class="channel"/)
 assert.doesNotMatch(render({source:'Orca',engine:'Codex',model:'vendor/name'}),/class="channel"/)
})
test('Qoder rows show friendly model names instead of internal ids',()=>{
 const row=render({source:'Qoder CN',model:'DeepSeek-Flash'})
 assert.match(row,/>DeepSeek-Flash</)
 assert.doesNotMatch(row,/>f</)
 const merged=render({source:'Orca',engine:'Qoder CN',model:'qoder-cn / DeepSeek-Flash'})
 assert.match(merged,/class="channel">Qoder CN</)
 assert.match(merged,/>DeepSeek-Flash</)
 assert.match(render({source:'Qoder',model:'QoDuck'}),/>QoDuck</)
})
