# Draws the three highway hoardings from our own pictures (made-up adverts, no real people or brands)
Add-Type -AssemblyName System.Drawing
$root = Split-Path -Parent $PSScriptRoot; $dir = Join-Path $root 'assets\signs'; $ren = Join-Path $root 'renders\City'
function C($h, $a = 255) { $c = [System.Drawing.ColorTranslator]::FromHtml($h); [System.Drawing.Color]::FromArgb($a, $c.R, $c.G, $c.B) }
function Cover($g, $file, $x, $y, $w, $h, $cy = 0.5) { $i = [System.Drawing.Image]::FromFile($file); $k = [math]::Max($w / $i.Width, $h / $i.Height); $sw = $w / $k; $sh = $h / $k; $src = New-Object System.Drawing.RectangleF (($i.Width - $sw) / 2), (($i.Height - $sh) * $cy), $sw, $sh; $dst = New-Object System.Drawing.RectangleF $x, $y, $w, $h; $g.DrawImage($i, $dst, $src, 'Pixel'); $i.Dispose() }
function Fade($g, $x, $y, $w, $h, $c1, $c2, $ang) { $r = New-Object System.Drawing.RectangleF $x, $y, $w, $h; $b = New-Object System.Drawing.Drawing2D.LinearGradientBrush $r, $c1, $c2, $ang; $g.FillRectangle($b, $r); $b.Dispose() }
function Txt($g, $t, $fam, $px, $x, $y, $w, $col, $style = 'Bold', $al = 'Center', $sh = 5) {
  $s = $px; $f = $null; while ($s -gt 10) { $f = New-Object System.Drawing.Font $fam, $s, ([System.Drawing.FontStyle]$style), 'Pixel'; if ($g.MeasureString($t, $f).Width -le $w) { break }; $s -= 2 }
  $sf = New-Object System.Drawing.StringFormat; $sf.Alignment = $al; $sf.LineAlignment = 'Center'; $sf.FormatFlags = 'NoWrap'; $ax = if ($al -eq 'Center') { $x + $w / 2 } else { $x }
  if ($sh) { $g.DrawString($t, $f, (New-Object System.Drawing.SolidBrush (C '#000000' 120)), ($ax + $sh), ($y + $sh), $sf) }; $g.DrawString($t, $f, (New-Object System.Drawing.SolidBrush (C $col)), $ax, $y, $sf) }
function Board($name, $w, $h, [scriptblock]$draw) { $b = New-Object System.Drawing.Bitmap $w, $h; $g = [System.Drawing.Graphics]::FromImage($b); $g.SmoothingMode = 'AntiAlias'; $g.InterpolationMode = 'HighQualityBicubic'; $g.TextRenderingHint = 'AntiAlias'; & $draw $g $w $h; $g.Dispose(); $e = [System.Drawing.Imaging.ImageCodecInfo]::GetImageEncoders() | Where-Object MimeType -eq 'image/jpeg'; $p = New-Object System.Drawing.Imaging.EncoderParameters 1; $p.Param[0] = New-Object System.Drawing.Imaging.EncoderParameter ([System.Drawing.Imaging.Encoder]::Quality), 93L; $b.Save((Join-Path $dir $name), $e, $p); $b.Dispose(); "made $name" }
$f = { param($n) (Get-ChildItem $ren -Filter "$n*.png" | Select-Object -First 1).FullName }
Board 'hoarding_A.jpg' 2048 796 { param($g, $w, $h)
  Cover $g (& $f '35') 0 0 $w ($h * .74) .35; Fade $g 0 0 $w ($h * .74) (C '#0a4f9c' 215) (C '#35a7e0' 20) 0
  Txt $g 'ನಮ್ಮ ಮಂಗಳೂರು' 'Nirmala UI' 215 40 ($h * .23) ($w * .62) '#ffffff'; Txt $g 'CLEAN CITY  |  GREEN CITY' 'Arial Black' 74 40 ($h * .47) ($w * .62) '#ffe14a'; Txt $g 'Pumpwell Welcomes You' 'Georgia' 72 40 ($h * .62) ($w * .62) '#ffffff'
  $g.FillRectangle((New-Object System.Drawing.SolidBrush (C '#f4f6f2')), 0, ($h * .74), $w, ($h * .26)); $k = 0; foreach ($n in '30', '05', '36', '32', '21') { Cover $g (& $f $n) (14 + $k * 407) ($h * .762) 393 ($h * .218) .55; $k++ } }
Board 'hoarding_B.jpg' 1536 670 { param($g, $w, $h)
  Fade $g 0 0 $w $h (C '#c3121f') (C '#f39a1d') 0; for ($i = 0; $i -lt 26; $i++) { $g.FillPie((New-Object System.Drawing.SolidBrush (C '#ffffff' 20)), [int]($w * .8 - 1400), [int]($h * .45 - 1400), 2800, 2800, $i * 13.85, 6.9) }
  Txt $g 'GRAND ONAM SALE' 'Arial Black' 122 30 ($h * .23) ($w * .62) '#ffffff'; Txt $g 'ಭಾರೀ ರಿಯಾಯಿತಿ' 'Nirmala UI' 118 30 ($h * .49) ($w * .60) '#ffe14a'; Txt $g 'Gold  |  Silks  |  Homes' 'Georgia' 72 30 ($h * .69) ($w * .60) '#ffffff'
  $g.FillEllipse((New-Object System.Drawing.SolidBrush (C '#fff3c4')), [int]($w * .65), [int]($h * .08), [int]($h * .74), [int]($h * .74)); Txt $g '50%' 'Arial Black' 190 ($w * .65) ($h * .37) ($h * .74) '#c3121f' 'Bold' 'Center' 0; Txt $g 'OFF' 'Arial Black' 120 ($w * .65) ($h * .61) ($h * .74) '#c3121f' 'Bold' 'Center' 0
  $g.FillRectangle((New-Object System.Drawing.SolidBrush (C '#6d0a12')), 0, ($h * .86), $w, ($h * .14)); Txt $g 'Opposite Pumpwell Flyover, Mangaluru' 'Arial' 60 20 ($h * .93) ($w - 40) '#ffffff' 'Bold' 'Center' 0 }
Board 'hoarding_C.jpg' 1536 640 { param($g, $w, $h)
  Cover $g (& $f '01') 0 0 $w $h .55; Fade $g 0 0 $w $h (C '#1a0a04' 225) (C '#5a2a08' 30) 0; Txt $g 'ಮಂಗಳೂರು ಕಾಫಿ' 'Nirmala UI' 150 40 ($h * .24) ($w * .62) '#ffd27a'; Txt $g 'MANGALORE FILTER COFFEE' 'Arial Black' 88 40 ($h * .50) ($w * .66) '#ffffff'; Txt $g 'Fresh every morning' 'Georgia' 80 40 ($h * .72) ($w * .60) '#ffe9c4' 'Italic' }
