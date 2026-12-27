import {test} from 'node:test'
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {runInNewContext} from 'node:vm'

const panel=readFileSync(new URL('../panel.js',import.meta.url),'utf8')
const badge=panel.slice(panel.indexOf('function effortLabel('),panel.indexOf('const $=s=>'))+panel.slice(panel.indexOf('function modelBadge('),panel.indexOf('const waiting=new Set()'))
function render(node,channel=true){
 return runInNewContext(badge+';modelBadge(node)',{
  node,esc:String,locale:'zh',L:{effort:'思考强度'},signals:()=>({}),secondary:()=>({}),contextRing:()=>'',fieldKeys:['channel','model','effort'],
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
test('effort badge renders vertical tier bars with low green, mid blue, high red',()=>{
 const agyLow=render({source:'Orca',engine:'Antigravity',model:'gemini-helium',effort:'low'})
 assert.match(agyLow,/effortMeter effort-low/)
 assert.equal((agyLow.match(/class="on"/g)||[]).length,1)
 assert.equal((agyLow.match(/<i\b/g)||[]).length,4)
 const agyMid=render({source:'Orca',engine:'Antigravity',model:'gemini-helium',effort:'medium'})
 assert.match(agyMid,/effortMeter effort-mid/)
 assert.equal((agyMid.match(/class="on"/g)||[]).length,2)
 const agyHigh=render({source:'Orca',engine:'Antigravity',model:'gemini-helium',effort:'high'})
 assert.match(agyHigh,/effortMeter effort-high/)
 assert.equal((agyHigh.match(/class="on"/g)||[]).length,3)
 const dshHigh=render({source:'DSH',model:'deepseek-v4',effort:'high'})
 assert.match(dshHigh,/effortMeter effort-high/)
 assert.equal((dshHigh.match(/<i\b/g)||[]).length,3)
 assert.equal((dshHigh.match(/class="on"/g)||[]).length,3)
 const opMax=render({source:'OpenCode',model:'deepseek-v4',effort:'max'})
 assert.match(opMax,/effortMeter effort-high/)
 assert.equal((opMax.match(/<i\b/g)||[]).length,5)
 assert.equal((opMax.match(/class="on"/g)||[]).length,5)
})
test('model scales keep a stable count and fill each tier in catalog order',()=>{
 for(const [engine,model,levels] of [
  ['Antigravity','gemini-4-carbon','low medium high'],
  ['Codex','gpt-6.3-astra','low medium high xhigh max ultra persistent'],
  ['Codex','gpt-6.2-astra','low medium high xhigh max ultra'],
  ['Codex','gpt-6-astra','low medium high xhigh max ultra']
 ]){
  const scale=levels.split(' ')
  for(const [filled,effort] of ['off',...scale].entries()){
   const html=render({source:'Orca',engine,model,effort})
   assert.equal((html.match(/<i\b/g)||[]).length,scale.length)
   assert.equal((html.match(/class="on"/g)||[]).length,filled)
   assert.ok(html.includes('('+filled+'/'+scale.length+')'))
  }
 }
 assert.match(render({source:'Codex',model:'OpenAI / GPT-6.3-Astra',effort:'extra_high'}),/4\/7/)
})
test('Fast highlights only filled tiers and preserves the normal meter',()=>{
 const node={source:'Orca',engine:'Codex',model:'gpt-6.3-astra',effort:'max'}
 assert.doesNotMatch(render(node),/ Fast| fast|animation-delay/)
 const html=render({...node,fast:true})
 assert.match(html,/effort-high fast/)
 assert.match(html,/5\/7\) · Fast/)
 assert.equal(html.match(/animation-delay/g).length,5)
 assert.equal(html.match(/<i\b/g).length,7)
 assert.doesNotMatch(render({...node,fast:true,effort:'off'}),/animation-delay/)
})
