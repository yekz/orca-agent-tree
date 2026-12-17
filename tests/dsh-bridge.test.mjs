import {test} from 'node:test'
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {runInNewContext} from 'node:vm'
import {languages} from '../languages.js'

const read=name=>readFileSync(new URL('../'+name,import.meta.url),'utf8').replace(/\r\n/g,'\n')
const html=read('panel.html'),js=read('panel.js'),css=read('panel.css')
const bridgeBlock=js.slice(js.indexOf('function dshBridgeInfo('),js.indexOf('function renderSettings()'))

function fakeElement(tag='div'){
 return {
  tagName:tag.toUpperCase(),className:'',dataset:{},children:[],open:false,textContent:'',
  attrs:{},
  append(...nodes){this.children.push(...nodes)},
  replaceChildren(...nodes){this.children=[...nodes]},
  setAttribute(k,v){this.attrs[k]=String(v)},
  querySelectorAll(selector){
   const out=[]
   const visit=el=>{
    for(const child of el.children||[]){
     if(selector==='details'&&child.tagName==='DETAILS')out.push(child)
     else if(selector==='details[open]'&&child.tagName==='DETAILS'&&child.open)out.push(child)
     visit(child)
    }
   }
   visit(this)
   return out
  }
 }
}
function renderBridge(dshBridge,L=languages.zh,opened=false){
 const box=fakeElement()
 const document={
  createElement:tag=>fakeElement(tag),
  querySelector:sel=>sel==='#dshBridge'?box:null
 }
 if(opened){
  const d=fakeElement('details');d.open=true;d.dataset.key='dshBridge'
  const sub=fakeElement('details');sub.open=true;sub.dataset.key='dshBridgeHelp'
  d.children=[sub];box.append(d)
 }
 runInNewContext(bridgeBlock+';dshBridgeInfo()',{data:{dshBridge},L,$:sel=>document.querySelector(sel),settingText:(parent,tag,text)=>{const el=fakeElement(tag);el.textContent=text;parent.append(el)},document})
 return box.children[0]
}
function find(el,fn,out=[]){
 if(fn(el))out.push(el)
 for(const child of el.children||[])find(child,fn,out)
 return out
}

test('companion guidance is optional, collapsible, localized and covers required topics',()=>{
 assert.doesNotMatch(html,/id="dshBridge"/)
 const support=js.slice(js.indexOf('function supportInfo('),js.indexOf('function dshBridgeInfo('))
 assert.match(support,/if\(key==='DSH'\)\{[\s\S]*?bridge\.id='dshBridge'[\s\S]*?text\.append\(name,desc,bridge\)/)
 const block=js.slice(js.indexOf('function renderSettings()'),js.indexOf('function updateFields()'))
 assert.ok(block.indexOf('dshBridgeInfo()')>=0)
 assert.equal(Object.keys(languages).length,15)
 const keys=['dshBridgeTitle','dshBridgeVersion','dshBridgeOptionalHint','dshBridgeGet','dshBridgeSteps','dshBridgeTroubleshootTitle','dshBridgeTroubleshoot','dshBridgePrivacyTitle','dshBridgePrivacy','dshBridgeOpenFail','dshBridgeStates']
 for(const [code,strings] of Object.entries(languages)){
  for(const key of keys){
   assert.ok(key in strings,code+' '+key)
   if(typeof strings[key]==='string')assert.ok(strings[key].trim(),code+' '+key)
  }
  assert.equal(strings.dshBridgeStates.length,4,code)
  assert.equal(strings.dshBridgeSteps.length,5,code)
  assert.equal(strings.dshBridgeTroubleshoot.length,5,code)
  assert.equal(strings.dshBridgeOpenFail.length,4,code)
  assert.match(strings.dshBridgeSteps[0],/dsh plugin --profile web add link:.* -w/,code)
  assert.match(strings.dshBridgeSteps[0],/desktop/,code)
  assert.match(strings.dshBridgeSteps.join(' '),/dsh-agent-tree/,code)
  assert.match(strings.dshBridgeSteps.join(' '),/status\.json/,code)
  assert.match(strings.dshBridgeGet,/npm pack/,code)
  assert.match(strings.dshBridgePrivacy,/dsh-agent-tree/,code)
  assert.match(strings.dshBridgePrivacy,/request\.json/,code)
  assert.match(strings.dshBridgePrivacy,/UTF-8/,code)
  assert.match(strings.dshBridgeTroubleshoot.join(' '),/DSH/,code)
  assert.doesNotMatch(JSON.stringify(strings),/E:[\\/]projects|C:[\\/]Users|\/Users\/Administrator/i,code)
 }
})

test('dynamic status renders all four states, version and collapsible sections',()=>{
 for(const [state,label] of [['ready','在线'],['offline','离线'],['missing','未安装'],['incompatible','不兼容']]){
  const details=renderBridge({state,version:'0.1.0'})
  assert.equal(details.tagName,'DETAILS')
  assert.equal(details.open,false)
  assert.equal(details.dataset.key,'dshBridge')
  const status=find(details,el=>el.className==='dshStatus '+state)[0]
  assert.ok(status)
  assert.equal(status.textContent,label)
  assert.equal(status.attrs.role,'status')
  const version=find(details,el=>el.className==='dshVersion')[0]
  if(state==='missing')assert.equal(version,undefined)
  else assert.match(version.textContent,/0\.1\.0/)
  const body=find(details,el=>el.className==='dshBridgeBody')[0]
  const steps=find(body,el=>el.className==='dshSteps')[0]
  assert.equal(steps.children.length,5)
  const subs=find(body,el=>el.className==='dshBridgeHelp')
  assert.equal(subs.length,2)
  assert.ok(subs.every(el=>el.tagName==='DETAILS'))
  assert.ok(subs[0].children.some(x=>x.tagName==='UL'&&x.children.length===5))
  assert.ok(subs[1].children.some(x=>x.tagName==='P'&&x.textContent.includes('request.json')))
 }
 const fallback=renderBridge({state:'bogus',version:''})
 assert.equal(find(fallback,el=>el.className.startsWith('dshStatus '))[0].className,'dshStatus missing')
 assert.equal(find(fallback,el=>el.className==='dshStatus missing')[0].textContent,'未安装')
 const english=renderBridge({state:'ready',version:'0.2.0'},languages.en)
 assert.equal(find(english,el=>el.className==='dshStatus ready')[0].textContent,'Online')
 assert.match(find(english,el=>el.className==='dshVersion')[0].textContent,/Version 0\.2\.0/)
})

test('open sections survive a dynamic status refresh',()=>{
 const details=renderBridge({state:'offline',version:'0.1.0'},languages.zh,true)
 assert.equal(details.open,true)
 const openedSubs=find(details,el=>el.tagName==='DETAILS'&&el!==details&&el.open)
 assert.equal(openedSubs.length,1)
 assert.equal(openedSubs[0].dataset.key,'dshBridgeHelp')
})

test('DSH uses the canOpen arrow and failures give DSH-specific guidance',async()=>{
 const launch=js.slice(js.indexOf('function launchButton('),js.indexOf('let opening='))
 const open=js.slice(js.indexOf('let opening='),js.indexOf('// Only allow markup generated here'))
 const helpers=bridgeBlock.slice(bridgeBlock.indexOf('function dshBridgeState('))
 const notice={textContent:'',ariaExpanded:'false'}
 const L=languages.zh
 const vm={
  L,esc:x=>String(x??''),data:{nodes:[
   {id:'DSH:dsh:abc12345',source:'DSH',canOpen:true},
   {id:'DSH:dsh:def67890',source:'DSH',canOpen:false},
   {id:'OpenCode:ses_abc12345',source:'OpenCode'},
   {id:'Orca:abc12345',source:'Orca',engine:'DSH'}
  ]},
  selected:undefined,info:{hidden:true},draw(){},
  window:{orca:{plugin:{request:async()=>({opened:false})}}},
  noticeUntil:0,opening:0,refreshAfterOpen:0,clearTimeout,setTimeout,Date,Error
 }
 vm.$=()=>notice
 runInNewContext(launch+open+helpers+';this.launchButton=launchButton;this.openSession=openSession;this.isDshNode=isDshNode',vm)
 assert.match(vm.launchButton(vm.data.nodes[0]),/class="launch"/)
 assert.match(vm.launchButton(vm.data.nodes[0]),/data-open="DSH:dsh:abc12345"/)
 assert.equal(vm.launchButton(vm.data.nodes[1]),'')
 for(const [state,text] of [['missing','尚未安装'],['offline','离线'],['incompatible','版本不兼容'],['ready','确认 DSH 正在运行']]){
  vm.data.dshBridge={state,version:'0.1.0'}
  await vm.openSession('DSH:dsh:abc12345')
  assert.match(notice.textContent,new RegExp(text))
  assert.match(notice.textContent,/DSH/)
 }
 vm.data.dshBridge={state:'missing',version:''}
 await vm.openSession('OpenCode:ses_abc12345')
 assert.equal(notice.textContent,L.noTab)
 await vm.openSession('Orca:abc12345')
 assert.equal(notice.textContent,L.noTab)
 assert.ok(vm.isDshNode({source:'DSH'}))
 assert.ok(!vm.isDshNode({engine:'DSH'}))
 assert.ok(!vm.isDshNode({source:'Orca'}))
 assert.match(js,/renderCredits\(data\.credits\)\n if\(fields\.open\)dshBridgeInfo\(\)/)
 assert.match(css,/\.dshStatus\.ready\{/)
 assert.match(css,/\.dshStatus\.offline,\.dshStatus\.incompatible\{/)
 assert.match(css,/\.dshStatus\.missing\{/)
 assert.match(css,/\.dshBridge>summary\{/)
 assert.match(css,/\.supportList \.dshBridge>summary\{/)
 assert.match(css,/\.supportList \.appIcon\{display:block;flex:0 0 18px/)
 assert.match(css,/@media\(max-width:600px\)\{[\s\S]*\.dshBridge>summary\{padding-inline:9px\}/)
 assert.match(css,/#fields \.dshBridgeBody p\{padding-inline:0/)
 assert.match(css,/-webkit-line-clamp|text-overflow:ellipsis/)
})
