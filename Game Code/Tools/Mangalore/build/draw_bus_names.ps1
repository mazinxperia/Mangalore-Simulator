# Name strips of the bus shelters (bus_names.json, made by a121_bus_names.py) -> SourceFiles/Mangalore/tex/T_MG_Bus_Names_D.png: 16 rows of 128, left 768 "bus shelter" in Kannada, right the area in Kannada and English
Add-Type -AssemblyName System.Drawing
$out=Join-Path $PSScriptRoot '..\..\..\SourceFiles\Mangalore\tex\T_MG_Bus_Names_D.png'; $Names=Get-Content (Join-Path $PSScriptRoot 'bus_names.json') -Raw -Encoding UTF8 | ConvertFrom-Json; $Word=Get-Content (Join-Path $PSScriptRoot 'bus_word.txt') -Raw -Encoding UTF8
$Atlas=New-Object Drawing.Bitmap 2048,2048; $g=[Drawing.Graphics]::FromImage($Atlas); $g.SmoothingMode='AntiAlias'; $g.TextRenderingHint='AntiAlias'; $g.Clear([Drawing.ColorTranslator]::FromHtml('#E8E5DA'))
$sf=New-Object Drawing.StringFormat; $sf.Alignment='Center'; $sf.LineAlignment='Center'; $sf.FormatFlags='NoWrap'
function Br($h){ New-Object Drawing.SolidBrush ([Drawing.ColorTranslator]::FromHtml($h)) }
for($i=0;$i -lt 16;$i++){ $q=$Names[$i % $Names.Count]; $y=$i*128
  $g.FillRectangle((Br '#123E7C'),0,$y,768,128); $f=New-Object Drawing.Font 'Nirmala UI',78,([Drawing.FontStyle]::Bold),([Drawing.GraphicsUnit]::Pixel); $g.DrawString($Word.Trim(),$f,(Br '#F3F1E8'),(New-Object Drawing.RectangleF 0,($y+6),768,122),$sf)
  $f=New-Object Drawing.Font 'Nirmala UI',84,([Drawing.FontStyle]::Bold),([Drawing.GraphicsUnit]::Pixel); $g.DrawString($q.kn,$f,(Br '#A3151B'),(New-Object Drawing.RectangleF 780,($y+6),600,122),$sf)
  $s=84; do { $f=New-Object Drawing.Font 'Arial Narrow',$s,([Drawing.FontStyle]::Bold),([Drawing.GraphicsUnit]::Pixel); $m=$g.MeasureString($q.en.ToUpper(),$f); $s-=3 } while($m.Width -gt 640); $g.DrawString($q.en.ToUpper(),$f,(Br '#14233F'),(New-Object Drawing.RectangleF 1384,($y+4),660,122),$sf) }
$g.Dispose(); $Atlas.Save($out,[Drawing.Imaging.ImageFormat]::Png); "written $($Names.Count)"
