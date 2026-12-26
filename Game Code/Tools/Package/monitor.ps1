# Watches the running game from outside, every 2 seconds, changes nothing. Ends when the game has been closed for 90 seconds.
param([string]$Name='NorthernSkyCity-Win64-Shipping',[string]$Out="$PSScriptRoot\playlog",[int]$MaxSeconds=36000,[int]$Gone=90)
$csv="$Out\play.csv"; $top="$Out\others.csv"; Remove-Item "$Out\*" -Force -ErrorAction Ignore
'time,run,cpu,mainthread,ws,private,freeram,commit,gpu,vram,temp,watt,mhz,reasons,readmb' | Set-Content $csv; 'time,name,mb,cpu_s' | Set-Content $top
$cores=[Environment]::ProcessorCount; $t0=Get-Date; $run=0; $id=0; $seen=$null; $n=0; $sav="$env:LOCALAPPDATA\NorthernSkyCity\Saved\SaveGames\mangalore.sav"; $savAt=$null
while(((Get-Date)-$t0).TotalSeconds -lt $MaxSeconds){
  $p=Get-Process -Name $Name -ErrorAction Ignore | Sort-Object WorkingSet64 -Descending | Select-Object -First 1
  if(-not $p){ if($seen -and ((Get-Date)-$seen).TotalSeconds -gt $Gone){break}; Start-Sleep 3; continue }
  $now=Get-Date; $seen=$now
  if($p.Id -ne $id){ $id=$p.Id; $run++; $last=$null; $th=@{}; $io=$null }
  try {
    $c=$p.TotalProcessorTime.TotalSeconds; $new=@{}; $big=0.0
    foreach($x in $p.Threads){ try{ $s=$x.TotalProcessorTime.TotalSeconds; $new[$x.Id]=$s; if($th.ContainsKey($x.Id)){ $big=[Math]::Max($big,$s-$th[$x.Id]) } }catch{} }
    $w=Get-CimInstance Win32_Process -Filter "ProcessId=$id" -Property ReadTransferCount; $o=Get-CimInstance Win32_OperatingSystem -Property FreePhysicalMemory,TotalVirtualMemorySize,FreeVirtualMemory
    $g=(nvidia-smi --query-gpu=utilization.gpu,memory.used,temperature.gpu,power.draw,clocks.gr,clocks_event_reasons.active --format=csv,noheader,nounits) -replace ' ',''
    if($last){ $dt=($now-$last.t).TotalSeconds
      ('{0:HH:mm:ss},{1},{2:n1},{3:n0},{4:n2},{5:n2},{6:n2},{7:n2},{8},{9:n1}' -f $now,$run,(100*($c-$last.c)/$dt/$cores),(100*$big/$dt),($p.WorkingSet64/1GB),($p.PrivateMemorySize64/1GB),($o.FreePhysicalMemory/1MB),(($o.TotalVirtualMemorySize-$o.FreeVirtualMemory)/1MB),$g,(($w.ReadTransferCount-$io)/1MB/$dt)) | Add-Content $csv }
    $last=@{t=$now;c=$c}; $th=$new; $io=$w.ReadTransferCount
    if($n % 30 -eq 0){ Get-Process | Group-Object Name | ForEach-Object { [pscustomobject]@{N=$_.Name;M=($_.Group|Measure-Object WorkingSet64 -Sum).Sum/1MB;C=($_.Group|Measure-Object CPU -Sum).Sum} } | Sort-Object M -Descending | Select-Object -First 9 | ForEach-Object { '{0:HH:mm:ss},{1},{2:0},{3:0}' -f $now,$_.N,$_.M,$_.C } | Add-Content $top }
    $f=Get-Item $sav -ErrorAction Ignore; if($f -and $f.LastWriteTime -ne $savAt){ $savAt=$f.LastWriteTime; Copy-Item $sav ("$Out\place_{0:HHmmss}.sav" -f $now) }
  } catch { }
  $n++; Start-Sleep -Milliseconds ([Math]::Max(200,2000-((Get-Date)-$now).TotalMilliseconds))
}
