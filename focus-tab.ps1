# One hidden helper per plugin worker. Read only workspace and tab controls.
$ErrorActionPreference='Stop'
Add-Type -AssemblyName UIAutomationClient,UIAutomationTypes
$deep=[System.Windows.Automation.TreeScope]::Descendants
$type=[System.Windows.Automation.AutomationElement]::ControlTypeProperty
$buttons=[System.Windows.Automation.PropertyCondition]::new($type,[System.Windows.Automation.ControlType]::Button)
$cache=[System.Windows.Automation.CacheRequest]::new()
$cache.Add([System.Windows.Automation.AutomationElement]::NameProperty)
$cache.Add([System.Windows.Automation.AutomationElement]::ClassNameProperty)
$cache.Add($type)
function Invoke-OrcaControl($control) {
 $control.GetCurrentPattern([System.Windows.Automation.InvokePattern]::Pattern).Invoke()
}
function Select-RemoteChat($root,$spec) {
 $list=[System.Windows.Automation.PropertyCondition]::new($type,[System.Windows.Automation.ControlType]::ListItem)
 $search=@($root.FindAll($deep,$buttons) | Where-Object {
  ([string]$_.Cached.ClassName).Contains('bg-worktree-sidebar-foreground/5') -and ([string]$_.Cached.ClassName).Contains('tracking-tight')
 })
 if($search.Count -ne 1){return 4}
 Invoke-OrcaControl $search[0]
 $suffix=' '+$spec.project+' '+$spec.workspace
 foreach($delay in @(100,150,250,400)){
  Start-Sleep -Milliseconds $delay
  $hits=@()
  foreach($el in $root.FindAll($deep,$list)){
   $label=[string]$el.Cached.Name -replace '\s+(Ctrl|Alt|Cmd)\s*\+\s*\d+$',''
   if(!$label.StartsWith($spec.title+' ') -or !$label.EndsWith($suffix)){continue}
   $hostLabel=$label.Substring(0,$label.Length-$suffix.Length)
   if(!$hostLabel.EndsWith($spec.hostName)){continue}
   $prefix=$hostLabel.Substring(0,$hostLabel.Length-$spec.hostName.Length)
   if($prefix -notmatch '[:\uFF1A]\s*$'){continue}
   $hits+=$el
  }
  if($hits.Count -gt 1){return 4}
  if($hits.Count -eq 1){
   Invoke-OrcaControl $hits[0]
   return 0
  }
 }
 return 4
}
function Select-AntigravityConversation($spec) {
 if($spec.conversation -notmatch '^[0-9a-f-]{36}$'){return 2}
 $proc=Get-Process -Id $spec.pid -ErrorAction SilentlyContinue
 if(!$proc -or $proc.ProcessName -ne 'Antigravity' -or !$proc.MainWindowHandle.ToInt64()){return 4}
 $root=[System.Windows.Automation.AutomationElement]::FromHandle($proc.MainWindowHandle)
 $value=[System.Windows.Automation.ValuePattern]::ValueProperty
 $docs=[System.Windows.Automation.PropertyCondition]::new($type,[System.Windows.Automation.ControlType]::Document)
 foreach($doc in $root.FindAll($deep,$docs)){
  $url=[string]$doc.GetCurrentPropertyValue($value)
  if($url -notmatch '^(http://127\.0\.0\.1:\d+)/'){continue}
  $target=$Matches[1]+'/c/'+$spec.conversation
  if(($url -split '[?#]')[0] -eq $target){return 5}
  if($spec.probe){continue}
  $links=[System.Windows.Automation.PropertyCondition]::new($type,[System.Windows.Automation.ControlType]::Hyperlink)
  foreach($link in $doc.FindAll($deep,$links)){
   if([string]$link.GetCurrentPropertyValue($value) -eq $target){
    Invoke-OrcaControl $link
    return 0
   }
  }
 }
 return 4
}
function Select-OrcaTarget($spec) {
 if($spec.conversation){return Select-AntigravityConversation $spec}
 $windows=@(Get-Process Orca -ErrorAction SilentlyContinue | Where-Object {$_.MainWindowHandle -ne 0})
 if ($windows.Count -ne 1) {return 2}
 $root=[System.Windows.Automation.AutomationElement]::FromHandle($windows[0].MainWindowHandle)
 if($spec.remote -and !$spec.probe){return Select-RemoteChat $root $spec}
 $matchesFound=@()
 foreach($el in $root.FindAll($deep,$buttons)){
  $item=$el.Cached
  if($item.ClassName -notmatch '(^| )h-pill ' -or $item.ClassName -notmatch 'select-none'){continue}
  if($spec.candidates){
   if($item.ClassName -notmatch '(^| )bg-pill-active-bg( |$)'){continue}
   for($i=0;$i -lt $spec.candidates.Count;$i++){
    $title=$spec.candidates[$i]
    if($item.Name.EndsWith(' '+$title) -and $item.Name.Contains($title+' ')){$matchesFound+=$i}
   }
   continue
  }
  if($item.Name.EndsWith(' '+$spec.title) -and $item.Name.Contains($spec.title+' ')){$matchesFound+=$el}
 }
 if($spec.candidates){
  if($matchesFound.Count -eq 1){return 10+$matchesFound[0]}
  return 4
 }
 if($matchesFound.Count -ne $spec.count -or $spec.index -ge $matchesFound.Count){return 4}
 $tab=$matchesFound[$spec.index]
 if($tab.Cached.ClassName -match '(^| )bg-pill-active-bg( |$)'){return 5}
 if(-not $spec.probe){Invoke-OrcaControl $tab}
 return 0
}
$cache.Push()
try {
 while($null -ne ($line=[Console]::ReadLine())){
  try {
   $spec=[Text.Encoding]::UTF8.GetString([Convert]::FromBase64String($line)) | ConvertFrom-Json
   $code=Select-OrcaTarget $spec
   [Console]::WriteLine([int]$code)
  }catch{[Console]::WriteLine(1)}
 }
}finally{$cache.Pop()}
