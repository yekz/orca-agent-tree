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
function Select-OrcaTarget($spec) {
 $windows=@(Get-Process Orca -ErrorAction SilentlyContinue | Where-Object {$_.MainWindowHandle -ne 0})
 if ($windows.Count -ne 1) {return 2}
 $root=[System.Windows.Automation.AutomationElement]::FromHandle($windows[0].MainWindowHandle)
 $matchesFound=@()
 foreach($el in $root.FindAll($deep,$buttons)){
  $item=$el.Cached
  if($item.ClassName -notmatch '(^| )h-pill ' -or $item.ClassName -notmatch 'select-none'){continue}
  if($item.Name.EndsWith(' '+$spec.title) -and $item.Name.Contains($spec.title+' ')){$matchesFound+=$el}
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
