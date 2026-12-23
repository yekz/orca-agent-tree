import {test} from 'node:test'
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {languages} from '../languages.js'

const read=name=>readFileSync(new URL('../'+name,import.meta.url),'utf8')
const html=read('panel.html'),js=read('panel.js'),css=read('panel.css')

test('settings dialog has two columns and lists supported harnesses with repository links',()=>{
 assert.match(html,/<div id="settingsGrid">.*id="support"/)
 assert.match(css,/#settingsGrid\{display:grid;grid-template-columns:[^}]+\}/)
 assert.match(css,/#fields\{[^}]*width:min\(94vw,660px\)/)
 const block=js.slice(js.indexOf('function supportInfo()'),js.indexOf('function renderSettings()'))
 for(const name of ['Orca','Codex Desktop','OpenCode','DSH','Antigravity'])assert.ok(block.includes("['"+name+"'"),name)
 assert.match(block,/https:\/\/github\.com\/yekz\/orca-agent-tree/)
 assert.match(block,/blob\/main\/CONTRIBUTING\.md/)
 assert.match(block,/\/pulls/)
 assert.match(js,/function renderSettings\(\)\{[\s\S]*supportInfo\(\)/)
})
test('current session dock and execution details can be hidden from settings and persisted',()=>{
 assert.match(html,/id="viewOptions"/)
 assert.match(js,/localStorage\.getItem\('showCurrent'\)/)
 assert.match(js,/localStorage\.setItem\(id,check\.checked\?'1':'0'\)/)
 assert.match(js,/localStorage\.getItem\('showDetails'\)/)
 assert.match(js,/\$\('#current'\)\.hidden=!showCurrent/)
 assert.match(js,/aside\.hidden=!showDetails/)
 assert.match(css,/aside\[hidden\]\{display:none\}/)
 assert.match(js,/function renderSettings\(\)\{[\s\S]*viewOptions\(\)/)
 assert.match(css,/#viewOptions label\{/)
})
test('settings support section shows a one-click copyable GitHub URL',()=>{
 assert.match(js,/className='repoCopy'/)
 assert.match(js,/navigator\.clipboard\.writeText\(repoUrl\)/)
 assert.match(js,/document\.execCommand\('copy'\)/)
 assert.match(css,/\.repoCopy\{/)
})
test('settings checkbox rows align with section headings and keep remote sessions in the right column',()=>{
 assert.doesNotMatch(css,/#limits label,#devices label\{[^}]*padding-inline-start:43px/)
 assert.match(css,/#limits label,#devices label\{[^}]*padding:6px 14px/)
 assert.match(css,/#fields #limits small\{[^}]*padding-inline-start:37px/)
 const cols=html.slice(html.indexOf('id="settingsGrid"'),html.indexOf('</dialog>'))
 const first=cols.indexOf('<div class="settingsCol">'),second=cols.indexOf('<div class="settingsCol">',first+1)
 const left=cols.slice(first,second),right=cols.slice(second)
 assert.match(left,/id="devices"/)
 assert.doesNotMatch(right,/id="devices"/)
 assert.ok(right.indexOf('id="limits"')>=0&&right.indexOf('id="support"')>=0)
})
test('every language translates the settings support section',()=>{
 const keys=['supportTitle','supportOrca','supportCodex','supportOpenCode','supportDsh','supportAntigravity','supportPr','supportRepo','supportGuide','supportPrLink','showCurrent','showDetails','copy','copied']
 for(const [code,strings] of Object.entries(languages))for(const key of keys){
  assert.equal(typeof strings[key],'string',code+' '+key)
  assert.ok(strings[key].trim(),code+' '+key)
 }
})

test('remote sessions show loading until first response and context omits the approx mark',()=>{
 assert.match(js,/if\(!remoteLoaded\)\{[\s\S]*?L\.deviceLoading/)
 assert.match(js,/remoteLoaded=true;remoteBusy=false;if\(fields\.open\)devices\(\)/)
 assert.doesNotMatch(js,/≈/)
 for(const [code,strings] of Object.entries(languages))assert.ok(strings.deviceLoading,code)
})
