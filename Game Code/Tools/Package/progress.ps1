# Small window with the live progress of the exe build. Closing it does not stop the build.
Add-Type -AssemblyName System.Windows.Forms, System.Drawing
[Windows.Forms.Application]::EnableVisualStyles()
$file = Join-Path $PSScriptRoot 'status.json'
$f = New-Object Windows.Forms.Form -Property @{ Text='Mangalore exe'; ClientSize='400,170'; FormBorderStyle='FixedSingle'; MaximizeBox=$false; StartPosition='Manual'; BackColor='#16181d'; ForeColor='White' }
$a = [Windows.Forms.Screen]::PrimaryScreen.WorkingArea; $f.Location = New-Object Drawing.Point(($a.Right-$f.Width-12),($a.Bottom-$f.Height-12))
function Add-Text($y,$h,$size,$style){ $l=New-Object Windows.Forms.Label; $l.SetBounds(16,$y,370,$h); $l.Font=New-Object Drawing.Font('Segoe UI',$size,[Drawing.FontStyle]$style); $f.Controls.Add($l); $l }
$pct = Add-Text 8 46 24 'Bold'; $step = Add-Text 58 22 10 'Regular'
$back = New-Object Windows.Forms.Panel; $back.SetBounds(18,86,364,12); $back.BackColor='#2b2f38'; $f.Controls.Add($back)
$bar = New-Object Windows.Forms.Panel; $bar.SetBounds(0,0,0,12); $bar.BackColor='#f0a93b'; $back.Controls.Add($bar)
$det = Add-Text 104 20 9 'Regular'; $tim = Add-Text 126 36 9 'Regular'
$show = { try {
  $s = Get-Content $file -Raw -ErrorAction Stop | ConvertFrom-Json
  $now = [DateTimeOffset]::UtcNow.ToUnixTimeSeconds(); $end = if($s.state -eq 'running'){$now}else{$s.now}
  $t = [TimeSpan]::FromSeconds([Math]::Max(0,$end-$s.start)); $pct.Text = "$($s.pct)%"; $step.Text = $s.step; $det.Text = $s.detail
  $bar.Width = [int](364*$s.pct/100); $tim.Text = "Time so far: {0}h {1:00}min" -f [int][Math]::Floor($t.TotalHours),$t.Minutes
  if($s.state -eq 'failed'){ $bar.BackColor='#e5484d'; $step.Text='Stopped. Claude is told and fixes it.'; $det.Text=$s.note }
  elseif($s.state -eq 'done'){ $bar.BackColor='#3fb950'; $step.Text='Finished packing. Claude does the last check.' }
  else { $bar.BackColor='#f0a93b'; if($now-$s.now -gt 180){ $tim.Text += '   (no news for a while)' } }
} catch {} }
$t1 = New-Object Windows.Forms.Timer; $t1.Interval=2000; $t1.Add_Tick($show); $t1.Start(); & $show
# started without a console: Windows then hides the first window too, so show it once more, without taking the keyboard
Add-Type -Name NSW -Namespace W -MemberDefinition '[DllImport("user32.dll")] public static extern bool ShowWindow(IntPtr h,int c);'
$f.Add_Shown({ [void][W.NSW]::ShowWindow($f.Handle,4) })
[void]$f.ShowDialog()

