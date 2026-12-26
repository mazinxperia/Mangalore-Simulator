# Folding boards in front of the shops: 16 invented offers in English and Kannada -> SourceFiles/Mangalore/tex/T_MG_Boards_D.png (4 x 4, every field drawn 512 x 676 and squeezed to 512 x 512). GDI+ shapes the Kannada letters right.
Add-Type -AssemblyName System.Drawing
$out=Join-Path $PSScriptRoot '..\..\..\SourceFiles\Mangalore\tex\T_MG_Boards_D.png'; $W=512; $H=676
$Boards=Get-Content (Join-Path $PSScriptRoot 'draw_boards.json') -Raw -Encoding UTF8 | ConvertFrom-Json
$Atlas=New-Object Drawing.Bitmap 2048,2048; $ga=[Drawing.Graphics]::FromImage($Atlas); $ga.InterpolationMode='HighQualityBicubic'
function Col($h){ [Drawing.ColorTranslator]::FromHtml($h) }
function Fit($g,$t,$fam,$st,$max,$w,$h){ $s=$max; while($s -gt 12){ $f=New-Object Drawing.Font $fam,$s,$st,([Drawing.GraphicsUnit]::Pixel); $m=$g.MeasureString($t,$f,4000,[Drawing.StringFormat]::GenericTypographic); if($m.Width -le $w -and $m.Height -le $h*1.25){ return $f }; $s=[int]($s*.94) }; $f }
$sf=New-Object Drawing.StringFormat; $sf.Alignment='Center'; $sf.LineAlignment='Center'; $sf.FormatFlags='NoWrap'
for($i=0;$i -lt $Boards.Count;$i++){ $q=$Boards[$i]; $b=New-Object Drawing.Bitmap $W,$H; $g=[Drawing.Graphics]::FromImage($b); $g.SmoothingMode='AntiAlias'; $g.TextRenderingHint='AntiAlias'; $g.Clear((Col $q.bg))
  $g.FillRectangle((New-Object Drawing.SolidBrush (Col $q.band)),0,0,$W,226)
  $f=Fit $g $q.kn 'Nirmala UI' ([Drawing.FontStyle]::Bold) 92 460 96; $g.DrawString($q.kn,$f,(New-Object Drawing.SolidBrush (Col $q.hc)),(New-Object Drawing.RectangleF 0,8,$W,112),$sf)
  $f=Fit $g $q.en $q.font ([Drawing.FontStyle]::Bold) 88 462 92; $g.DrawString($q.en,$f,(New-Object Drawing.SolidBrush (Col $q.hc)),(New-Object Drawing.RectangleF 0,116,$W,104),$sf)
  $n=$q.lines.Count; $lh=[math]::Min(104,(676-226-40)/$n); $y=226+((676-226)-$lh*$n)/2
  foreach($l in $q.lines){ $p=$l.Split('|'); $br=New-Object Drawing.SolidBrush (Col $q.tc)
    if($p.Count -gt 1){ $f=Fit $g $p[0] $q.lf ([Drawing.FontStyle]::Bold) 58 286 ($lh*.8); $l1=New-Object Drawing.StringFormat; $l1.LineAlignment='Center'; $l1.FormatFlags='NoWrap'; $g.DrawString($p[0],$f,$br,(New-Object Drawing.RectangleF 26,$y,345,$lh),$l1); $l2=New-Object Drawing.StringFormat; $l2.Alignment='Far'; $l2.LineAlignment='Center'; $f=Fit $g $p[1] $q.lf ([Drawing.FontStyle]::Bold) 54 122 ($lh*.8); $g.DrawString($p[1],$f,(New-Object Drawing.SolidBrush (Col $q.pc)),(New-Object Drawing.RectangleF 330,$y,160,$lh),$l2) }
    else { $f=Fit $g $l $q.lf ([Drawing.FontStyle]::Bold) 74 456 ($lh*.86); $g.DrawString($l,$f,$br,(New-Object Drawing.RectangleF 0,$y,$W,$lh),$sf) }
    $y+=$lh }
  $pen=New-Object Drawing.Pen (Col $q.band),12; $g.DrawRectangle($pen,6,6,$W-12,$H-12); $g.Dispose(); $ga.DrawImage($b,(New-Object Drawing.Rectangle (($i%4)*512),([math]::Floor($i/4)*512),512,512)); $b.Dispose() }
$ga.Dispose(); $Atlas.Save($out,[Drawing.Imaging.ImageFormat]::Png); "written $($Boards.Count) boards"
