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
let child, pending, release
function read(){
 if(pending)return pending
 if(!child){
  const py=interpreter()
  if(!py)return {error:'python'}
  const c=child=spawn(py,['-I','-B','-X','utf8',fileURLToPath(new URL('./collect_tree.py',import.meta.url))],{windowsHide:true,stdio:['pipe','pipe','ignore']})
  const fail=()=>{if(child===c){child=null;release?.({error:'python'})}}
  c.on('error',fail);c.on('exit',fail);c.stdin.on('error',fail)
  createInterface({input:c.stdout}).on('line',line=>{
   if(child!==c)return
   try{release?.(JSON.parse(line))}catch{release?.({error:'parse'})}
  })
 }
 pending=new Promise(resolve=>{
  const timer=setTimeout(()=>{child?.kill();child=null;release({error:'timeout'})},23000)
  release=x=>{clearTimeout(timer);release=null;resolve(x)}
  child.stdin.write('read\n')
 }).finally(()=>{pending=null})
 return pending
}
export default function activate(orca){orca.panels.handle('snapshot',read)}
export function deactivate(){child?.kill()}
