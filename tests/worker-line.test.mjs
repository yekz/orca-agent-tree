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
  rowApp:n=>({Orca:'orca',OpenCode:'opencode',DSH:'dsh'})[n.engine]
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
 const body=panel.slice(panel.indexOf('const taskNames='),panel.indexOf('function progressRow('))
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
