# station name boards (Kannada, Hindi, English) drawn with Windows' own text shaping. arg: signs folder
param([string]$D)
Add-Type -AssemblyName System.Drawing
$B=New-Object System.Drawing.Bitmap 2048,2048
$g=[System.Drawing.Graphics]::FromImage($B)
$g.SmoothingMode='AntiAlias'; $g.TextRenderingHint='AntiAliasGridFit'
$rows=@(@('ಮಂಗಳೂರು ಸೆಂಟ್ರಲ್','मंगलूरु सेंट्रल','MANGALURU CENTRAL'),@('ಮಂಗಳೂರು ಜಂಕ್ಷನ್','मंगलूरु जंक्शन','MANGALURU JUNCTION'),@('ಪಡೀಲ್','पडील','PADIL'))
$fmt=New-Object System.Drawing.StringFormat ([System.Drawing.StringFormat]::GenericTypographic)
$fmt.Alignment='Center'; $fmt.LineAlignment='Center'; $fmt.FormatFlags='NoWrap'
$yellow=New-Object System.Drawing.SolidBrush ([System.Drawing.Color]::FromArgb(245,193,18))
$black=New-Object System.Drawing.SolidBrush ([System.Drawing.Color]::FromArgb(18,16,12))
$pen=New-Object System.Drawing.Pen ([System.Drawing.Color]::FromArgb(18,16,12)),14
$q=New-Object System.Random 7
$rh=2048/3.0
for($i=0;$i -lt 3;$i++){
  $y=$i*$rh
  $g.FillRectangle($yellow,0.0,[single]$y,2048.0,[single]($rh+1))
  $g.DrawRectangle($pen,26.0,[single]($y+26),1996.0,[single]($rh-52))
  $tops=@(($y+48),($y+252),($y+456)); $sizes=@(150,146,156); $fam=@('Nirmala UI','Nirmala UI','Arial')
  for($k=0;$k -lt 3;$k++){
    $s=$sizes[$k]
    do{ $f=New-Object System.Drawing.Font $fam[$k],$s,([System.Drawing.FontStyle]::Bold),([System.Drawing.GraphicsUnit]::Pixel); $w=$g.MeasureString($rows[$i][$k],$f,(New-Object System.Drawing.PointF 0,0),$fmt).Width; $s-=4 } while($w -gt 1800)
    $g.DrawString($rows[$i][$k],$f,$black,(New-Object System.Drawing.RectangleF 40,$tops[$k],1968,180),$fmt); $f.Dispose()
  }
  # dust, rain streaks
  for($n=0;$n -lt 260;$n++){ $br=New-Object System.Drawing.SolidBrush ([System.Drawing.Color]::FromArgb($q.Next(8,30),90,62,34)); $g.FillEllipse($br,$q.Next(0,2040),[int]($y+$q.Next(0,660)),$q.Next(4,50),$q.Next(3,14)); $br.Dispose() }
  for($n=0;$n -lt 40;$n++){ $br=New-Object System.Drawing.SolidBrush ([System.Drawing.Color]::FromArgb($q.Next(10,34),70,52,32)); $g.FillRectangle($br,$q.Next(30,2010),[int]($y+26),$q.Next(3,9),$q.Next(60,520)); $br.Dispose() }
}
$g.Dispose(); $B.Save((Join-Path $D 'T_MG_Sign_Station_D.png'),[System.Drawing.Imaging.ImageFormat]::Png); $B.Dispose()
