import {test} from 'node:test'
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {runInNewContext} from 'node:vm'
import {languages} from '../languages.js'

const read=name=>readFileSync(new URL('../'+name,import.meta.url),'utf8')
const panel=read('panel.js'),css=read('panel.css')
const slice=panel.slice(panel.indexOf('const readIssues=new Map()'),panel.indexOf('function launchButton('))

function createHarness(initial=null,tracked=null){
 const store=new Map()
 if(initial!==null)store.set('readIssues',JSON.stringify(initial))
 if(tracked!==null)store.set('trackedSessions',JSON.stringify(tracked))
 const localStorage={
  getItem:k=>store.get(k)??null,
  setItem:(k,v)=>store.set(k,String(v))
 }
 const ctx={
  localStorage,
  esc:x=>String(x??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c])),
  L:languages.zh,
  mode:2,
  waiting:new Set()
 }
 runInNewContext(slice,ctx)
 return {ctx,store,run:code=>runInNewContext(code,ctx)}
}

test('clearableIssues collects nested clearable issues and skips nativeUnread false nodes',()=>{
 const {run}=createHarness()
 const tree=[
  {id:'root-ok',status:'completed',start:1,total:1,rounds:[],kids:[
   {id:'kid-fail',status:'failed',start:2,total:1,rounds:[],kids:[]},
   {id:'kid-native',status:'failed',start:3,total:1,nativeUnread:true,rounds:[],kids:[]},
   {id:'kid-native-read',status:'unknown',start:4,total:1,nativeUnread:false,rounds:[],kids:[]}
  ]},
  {id:'root-past',status:'completed',failedAt:99,start:5,total:2,rounds:[],kids:[]},
  {id:'root-interrupted',status:'interrupted',start:6,total:1,rounds:[],kids:[]}
 ]
 const found=run(`
  const tree=${JSON.stringify(tree)};
  function walk(n){n.kids.forEach(walk);indexIssue(n)}
  tree.forEach(walk);
  clearableIssues(tree).map(n=>n.id)
 `)
 assert.deepEqual(Array.from(found),['kid-fail','kid-native','root-past','root-interrupted'])
})

test('markIssueRead clears current, past and nativeUnread true issues while keeping nativeUnread false hidden',()=>{
 const {store,run}=createHarness()
 const result=run(`
  const failed={id:'s1',status:'failed',start:10,total:1,rounds:[],kids:[]};
  const past={id:'s2',status:'completed',failedAt:50,start:20,total:2,rounds:[],kids:[]};
  const native={id:'s3',status:'failed',start:30,total:1,nativeUnread:true,rounds:[],kids:[]};
  const nativeRead={id:'s4',status:'unknown',start:40,total:1,nativeUnread:false,rounds:[],kids:[]};
  [failed,past,native,nativeRead].forEach(indexIssue);
  const changed=[markIssueRead(failed),markIssueRead(past),markIssueRead(native),markIssueRead(nativeRead)];
  saveReadIssues();
  [failed,past,native,nativeRead].forEach(indexIssue);
  const afterClear={failed:failed.ownIssue,past:past.ownIssue,native:native.ownIssue,nativeRead:nativeRead.ownIssue};
  const newer={id:'s1',status:'failed',start:10,total:2,rounds:[],kids:[]};
  indexIssue(newer);
  const newerNative={id:'s3',status:'failed',start:30,total:2,nativeUnread:true,rounds:[],kids:[]};
  indexIssue(newerNative);
  ({changed,afterClear,resurfaced:newer.ownIssue,resurfacedNative:newerNative.ownIssue})
 `)
 assert.deepEqual(Array.from(result.changed),[true,true,true,false])
 assert.deepEqual({...result.afterClear},{failed:false,past:false,native:false,nativeRead:false})
 assert.equal(result.resurfaced,true)
 assert.equal(result.resurfacedNative,true)
 const saved=JSON.parse(store.get('readIssues'))
 assert.deepEqual(saved.map(([id])=>id),['s1','s2','s3'])
})

test('markIssueRead trims readIssues history to 1500 entries',()=>{
 const initial=Array.from({length:1505},(_,i)=>['old-'+i,{key:'failed/'+i,history:0}])
 const {run}=createHarness(initial)
 const size=run(`
  const node={id:'fresh',status:'failed',start:1,total:1,rounds:[],kids:[]};
  indexIssue(node);
  markIssueRead(node);
  readIssues.size
 `)
 assert.equal(size,1500)
})

test('panel wires clearIssues button next to the issues tab with matching CSS and all translations',()=>{
 assert.match(panel,/const badge=i===2&&count\?'<span class="issueCount">'\+count\+'<\/span>':count/)
 assert.match(css,/nav \.issueCount\{color:var\(--fail\)\}/)
 assert.match(panel,/if\(i===2\)return '<span class="runningTab">'\+tab\+\(shownClearable\.length\?broomButton\('clearIssues',L\.clearIssues\):''\)\+'<\/span>'/)
 assert.match(panel,/if\(e\.target\.closest\('#clearIssues'\)\)\{[\s\S]*?markIssueRead\(n\)[\s\S]*?saveReadIssues\(\);settleRows\(\)/)
 assert.match(css,/#clearEnded,#clearIssues\{/)
 assert.match(css,/#clearEnded svg,#clearIssues svg\{/)
 for(const [code,strings] of Object.entries(languages)){
  assert.equal(typeof strings.clearIssues,'string',code)
  assert.ok(strings.clearIssues.trim(),code)
 }
})

test('first install seeds historical issues as read while existing installs keep unread issues',()=>{
 const fresh=createHarness(null,null)
 assert.equal(fresh.run('seedIssues'),true)
 assert.equal(fresh.run('seedRemoteIssues'),true)
 const afterSeed=fresh.run(`
  const nodes=[
   {id:'h1',status:'failed',start:1,total:1,rounds:[],kids:[]},
   {id:'h2',status:'completed',failedAt:9,start:2,total:2,rounds:[],kids:[]},
   {id:'h3',status:'failed',start:3,total:1,nativeUnread:true,rounds:[],kids:[]}
  ];
  seedHistoricalIssues(nodes);
  nodes.forEach(indexIssue);
  const unread=nodes.map(n=>n.ownIssue);
  const freshFail={id:'h4',status:'failed',start:4,total:1,rounds:[],kids:[]};
  indexIssue(freshFail);
  ({unread,freshFail:freshFail.ownIssue})
 `)
 assert.deepEqual(Array.from(afterSeed.unread),[false,false,false])
 assert.equal(afterSeed.freshFail,true)
 assert.deepEqual(JSON.parse(fresh.store.get('readIssues')).map(([id])=>id),['h1','h2','h3'])

 const existingEmpty=createHarness([],null)
 assert.equal(existingEmpty.run('seedIssues'),false)
 assert.equal(existingEmpty.run('seedRemoteIssues'),false)

 const existingTracked=createHarness(null,{running:[],waiting:[]})
 assert.equal(existingTracked.run('seedIssues'),false)
 assert.equal(existingTracked.run('seedRemoteIssues'),false)

 assert.match(panel,/if\(seedIssues\)\{seedHistoricalIssues\(result\.nodes\);seedIssues=false\}/)
 assert.match(panel,/if\(seedRemoteIssues\)\{\s*seedHistoricalIssues\(result\.nodes\)\s*seedRemoteIssues=false\s*\}/)
})
