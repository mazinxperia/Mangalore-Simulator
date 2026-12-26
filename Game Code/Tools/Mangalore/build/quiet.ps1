# keeps the Unreal window minimized and never takes the keyboard away from the user. -secs: how long to watch for the window after a start
param([int]$secs=0)
Add-Type -Namespace W -Name U -MemberDefinition '[DllImport("user32.dll")] public static extern bool ShowWindowAsync(System.IntPtr h,int c); [DllImport("user32.dll")] public static extern bool IsIconic(System.IntPtr h);'
$t=(Get-Date).AddSeconds($secs); $n=0
do{ foreach($p in Get-Process UnrealEditor -ErrorAction SilentlyContinue){ $p.Refresh(); $h=$p.MainWindowHandle; if($h -ne [IntPtr]::Zero -and -not [W.U]::IsIconic($h)){ [void][W.U]::ShowWindowAsync($h,7); $n++ } }; if($secs -gt 0){ Start-Sleep -Milliseconds 250 } } while((Get-Date) -lt $t)
"minimized $n"
