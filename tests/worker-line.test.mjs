import {test} from 'node:test'
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {runInNewContext} from 'node:vm'
import {languages} from '../languages.js'

const panel=readFileSync(new URL('../panel.js',import.meta.url),'utf8')
const css=readFileSync(new URL('../panel.css',import.meta.url),'utf8')
const body=panel.slice(panel.indexOf('function workerLine('),panel.indexOf('function conversation('))
function render(node,enabled=true,L=languages.zh){
 return runInNewContext(body+';workerLine(node)',{
  node,esc:x=>String(x??''),L,enabled:()=>enabled,apps:{Orca:'orca',OpenCode:'opencode',DSH:'dsh'},
  rowApp:n=>({Orca:'orca',OpenCode:'opencode',DSH:'dsh'})[n.engine],
  elapsedText:x=>x+''
 })
}
test('activity line includes thinking count and latest operation',()=>{
 const html=render({status:'running',engine:'OpenCode',workerActivity:{tools:77,reads:18,searches:1,failed:3,thinking:12,latest:'pwsh Get-ChildItem'}})
 assert.match(html,/12 次思考 · 77 次工具调用 · 18 次读取 · 1 次搜索 · 3 次失败/)
 assert.match(html,/pwsh Get-ChildItem/)
 assert.match(html,/class="workerLine hasVia"/)
 assert.doesNotMatch(render({status:'running',workerActivity:{tools:1}}),/次思考/)
 assert.equal(render({status:'running',workerActivity:{tools:1}},false),'')
})
test('activity line follows the preview and is shown in the current dock',()=>{
 const row=panel.slice(panel.indexOf('const progress=progressRow(n)'),panel.indexOf('const buckets=new Map()'))
 assert.ok(row.indexOf('class="preview"')>=0&&row.indexOf('class="preview"')<row.indexOf('out+=workerLine(n)'))
 assert.match(css,/#tree \.preview:has\(\+\.workerLine\)/)
 for(const strings of Object.values(languages))assert.equal(strings.workerCounts.length,5)
})

test('sparkline gives thinking its own colour and failed commands red',()=>{
 const signals=panel.slice(panel.indexOf('function signals('),panel.indexOf('const initialLimits='))
 const render=(activity,logs,n={})=>runInNewContext(signals+';signals(node)',{
  node:{status:'running',terminal:false,activity,logs,...n},
  data:{time:100000},metricsStore:{describe:()=>{
   const bins=Array(24).fill(0),thinkBins=Array(24).fill(0),failBins=Array(24).fill(0),failIndex=0
   let tools=0,thinking=0,failed=0
   for(const [time,kind,state] of activity||[]){
    if(kind==='thinking'){thinkBins[2]++;thinking++}
    else{bins[5]++;tools++;if(state==='failed'){failBins[5]++;failed++}}
   }
   return {bins,thinkBins,failBins,tools,thinking,failed,quiet:0,repeated:false,drop:0,delta:0,commandFailed:failed}
  }},
  L:{activity:'Activity',calls:'calls',workerCounts:['thinking','tools','reads','searches','failed'],failed:'Failed',
   idle:'Idle',minutes:'min',repeat:'Repeat',context:'Context',speed:'Speed'},esc:x=>String(x??''),
  enabled:()=>true,limits:{idle:3,repeat:true,speed:true,context:90}
 })
 const html=render([[100000,'thinking','completed'],[99990,'tool','failed']])
 assert.match(html.activity,/class="think"/)
 assert.match(html.activity,/height:15px/)
 assert.match(html.activity,/title="failed ×1"/)
 assert.match(html.activity,/title="thinking ×1"/)
 assert.match(css,/\.pulse i\.think\{[^}]*var\(--think\)/)
  assert.match(css,/\.pulse i\.fail\{[^}]*var\(--fail\)/)
 const plain=render([[100000,'tool','completed']])
 assert.doesNotMatch(plain.activity,/class="think/)
  assert.doesNotMatch(plain.activity,/class="[^"]*fail/)
})

test('worker line marks failed latest command in red without a left rail',()=>{
 const html=render({status:'running',engine:'OpenCode',workerActivity:{tools:2,failed:1,latest:'npm test'},logs:[{state:'failed'}]})
 assert.doesNotMatch(css,/\.workerLine:before\{/)
 assert.match(css,/\.workerLine \.failedCommand\{[^}]*var\(--fail\)/)
 assert.match(html,/class="failedCommand"/)
 const ok=render({status:'running',engine:'OpenCode',workerActivity:{tools:2,failed:0,latest:'npm test'},logs:[{state:'completed'}]})
 assert.doesNotMatch(ok,/class="failedCommand"/)
})

test('worker line shows a live countdown before counts',()=>{
 const since=runInNewContext(body+';workerLine(node)',{
  node:{status:'running',engine:'OpenCode',workerActivity:{thinking:1,tools:2,latest:'shell'},
   activity:[[90000,'tool','completed']],logs:[{time:90000,state:'completed'}]},
  esc:x=>String(x??''),L:languages.zh,enabled:()=>true,rowApp:()=>null,
  elapsedText:x=>x===90000?'10s':'bad'
 })
 assert.match(since,/class="since"/)
 assert.match(since,/data-start="90000"/)
 assert.match(since,/>10s</)
 assert.ok(since.indexOf('class="since"')<since.indexOf('<span>1 次思考'),since)
 assert.match(css,/\.workerLine \.since\{[^}]*font-variant-numeric:tabular-nums/)
 assert.match(css,/\.workerLine\{[^}]*align-items:baseline/)
 assert.match(css,/\.workerLine svg\{[^}]*align-self:center/)
 assert.ok(panel.indexOf('time[data-start]')>=0)
 assert.ok(panel.indexOf('setInterval(()=>{syncAge();updateTimers()},1000)')>=0)
})
test('subagent preview falls back to reasoning when no assistant reply exists',()=>{
 const conversation=panel.slice(panel.indexOf('function conversation('),panel.indexOf('function bubble('))
 const render=(turn,text='')=>runInNewContext(conversation+';conversation(turn,text)',{
  turn,text,esc:x=>String(x??''),markdown:x=>x,
  bubble:x=>x?'<div class="userBubble">'+x+'</div>':'',
  previewHtml:x=>x?'<div class="copy">'+x+'</div>':'',L:languages.zh
 })
 const html=render({reasoning:'checking the next step'})
 assert.match(html,/class="reasoning"/)
 assert.match(html,/checking the next step/)
 assert.doesNotMatch(render({reasoning:'thinking'},'final reply'),/class="reasoning"/)
 assert.equal(render({}),'')
 const row=panel.slice(panel.indexOf('const progress=progressRow(n)'),panel.indexOf('const buckets=new Map()'))
 assert.match(row,/rounds\[0\]\?\.reasoning/)
})
test('progress segments run in task number order left to right',()=>{
 const body=panel.slice(panel.indexOf('const taskNames='),panel.indexOf('function paintLive('))
 const render=rows=>runInNewContext(body+';segments(rows)',{
  rows,esc:x=>String(x??''),L:languages.zh,
  taskNames:()=>({completed:'已完成',pending:'待处理',cancelled:'已取消'})
 })
 const html=render([{title:'#3 c',state:'completed',progress:1,number:3},{title:'#1 a',state:'cancelled',number:1},{title:'#2 b',state:'pending',number:2}])
 assert.ok(html.indexOf('#1 a')<html.indexOf('#2 b')&&html.indexOf('#2 b')<html.indexOf('#3 c'),html)
 assert.match(html,/<i class="color-cancelled" style="width:100%">/)
 assert.match(html,/<i class="color-pending" style="width:0%">/)
 const plain=render([{title:'x',state:'completed',progress:1},{title:'y',state:'completed',progress:1}])
 assert.ok(plain.indexOf('title="x ')<plain.indexOf('title="y '))

 const row=runInNewContext(body+';progressRow(node)',{
  node:{id:'Orca:1',kids:[],progress:{trees:[{id:'t1',rows:[
   {title:'#5 Second active',state:'running',number:5,progress:.2},
   {title:'#2 Done',state:'completed',number:2,progress:1},
   {title:'#3 First active',state:'running',number:3,progress:.5}
  ]}]}},
  esc:x=>String(x??''),L:languages.zh,expandedTeams:new Set(),
  glyph:()=>'',taskNames:()=>({completed:'已完成',running:'进行中'})
 })
 assert.match(row,/class="activeTask"[^>]*title="#3 First active\n#5 Second active"/)
 assert.match(row,/<bdi>#3 First active<\/bdi><span class="taskSep"> · <\/span><bdi>#5 Second active<\/bdi>/)
})

test('current session collapses like execution details and remembers state',()=>{
 assert.match(panel,/localStorage\.getItem\('currentOpen'\)/)
 assert.match(panel,/localStorage\.setItem\('currentOpen'/)
 assert.match(panel,/id="currentToggle" class="line dockHead" aria-controls="currentBody" aria-expanded="\$\{currentOpen\}"/)
 assert.match(panel,/id="currentBody"\$\{open\}/)
 assert.match(panel,/if\(fold\)\{[\s\S]*?body\.hidden=!currentOpen/)
 assert.match(panel,/let body=item\(n\)/)
 assert.match(css,/#currentToggle:before\{/)
 assert.match(css,/#currentBody\[hidden\]\{display:none\}/)
 assert.match(css,/#currentBody>\.workerLine\{--worker-edge:24px/)
})

test('current session renders a nested agent tree with the main activity line at the bottom',()=>{
 const dock=panel.slice(panel.indexOf('function renderCurrent('),panel.indexOf('dock.onclick='))
 assert.ok(dock.indexOf('body+=workerLine(n)')>dock.indexOf('class="dockAgents"'))
 assert.match(dock,/const node=k=>\{[\s\S]*?class="dockNode"/)
 assert.match(dock,/class="dockBranchStem"/)
 assert.match(css,/\.dockNode::before/)
 assert.match(css,/\.dockNode:has\(>\.pinnedWrap \.ctx\)>\.workerLine/)
 assert.match(css,/\.dockNode>\.workerLine\{--worker-edge:calc\(25px \+ 13px/)
})
