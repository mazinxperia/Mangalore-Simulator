# Draws 64 made-up shop boards (English + Kannada) into assets/signs/shops.png
Add-Type -AssemblyName System.Drawing
$root = Split-Path -Parent $PSScriptRoot
$dir = Join-Path $root 'assets\signs'; New-Item -ItemType Directory -Force $dir | Out-Null
$rows = @(
  @('GANESH STORES', 'ಶ್ರೀ ಗಣೇಶ ಸ್ಟೋರ್ಸ್', 'General & Provision'), @('KARAVALI HOTEL', 'ಕರಾವಳಿ ಹೋಟೆಲ್', 'Pure Veg  |  Meals  |  Tiffin'),
  @('DURGA BAKERY', 'ದುರ್ಗಾ ಬೇಕರಿ', 'Cakes  Puffs  Sweets'), @('CITY MOBILES', 'ಸಿಟಿ ಮೊಬೈಲ್ಸ್', 'Sales  Service  Recharge'),
  @('NEW COAST MEDICALS', 'ಔಷಧಿ ಅಂಗಡಿ', 'Chemist & Druggist  24 Hrs'), @('FRESH VEGETABLES', 'ತರಕಾರಿ ಅಂಗಡಿ', 'Farm Fresh Daily'),
  @('KRISHNA TEA STALL', 'ಕೃಷ್ಣ ಟೀ ಸ್ಟಾಲ್', 'Tea  Coffee  Snacks'), @('LAKSHMI JEWELLERS', 'ಲಕ್ಷ್ಮೀ ಜ್ಯುವೆಲ್ಲರ್ಸ್', 'Gold  Silver  Diamonds'),
  @('SEA PEARL FISH LAND', 'ಮೀನು ಅಂಗಡಿ', 'Fresh Sea Fish'), @('ROYAL TAILORS', 'ರಾಯಲ್ ಟೈಲರ್ಸ್', 'Suits  Shirts  Uniforms'),
  @('GREEN LEAF RESTAURANT', 'ಊಟ ತಿಂಡಿ', 'Family A/C Restaurant'), @('COASTAL HARDWARE', 'ಹಾರ್ಡ್‌ವೇರ್', 'Paints  Pipes  Electricals'),
  @('SUNRISE FURNITURE', 'ಪೀಠೋಪಕರಣ', 'Sofa  Cot  Wardrobe'), @('POOJA TEXTILES', 'ಬಟ್ಟೆ ಅಂಗಡಿ', 'Sarees  Dress Materials'),
  @('SPEED TYRES', 'ಟಯರ್ ಅಂಗಡಿ', 'Wheel Alignment  Puncture'), @('SHANTHI CLINIC', 'ಶಾಂತಿ ಕ್ಲಿನಿಕ್', 'Consultation  9 am - 8 pm'),
  @('MODERN OPTICALS', 'ಕನ್ನಡಕ ಅಂಗಡಿ', 'Eye Testing  Frames'), @('STUDENT BOOK CENTRE', 'ಪುಸ್ತಕ ಅಂಗಡಿ', 'Books  Xerox  Stationery'),
  @('TASTY JUICE & ICE CREAM', 'ಜ್ಯೂಸ್ ಸೆಂಟರ್', 'Fresh Fruit Juice'), @('A TO Z SUPER BAZAR', 'ಸೂಪರ್ ಬಜಾರ್', 'Everything Under One Roof'),
  @('SMART COMPUTERS', 'ಕಂಪ್ಯೂಟರ್ ಸರ್ವಿಸ್', 'Laptop  CCTV  Printer'), @('BEAUTY PARLOUR', 'ಬ್ಯೂಟಿ ಪಾರ್ಲರ್', 'Bridal Makeup  Ladies Only'),
  @('HAIR STYLE SALOON', 'ಸಲೂನ್', 'Gents Hair Dressers'), @('RELAX FOOTWEAR', 'ಪಾದರಕ್ಷೆ ಅಂಗಡಿ', 'Shoes  Chappals  Bags'),
  @('HOME DECOR TILES', 'ಟೈಲ್ಸ್ ಶೋರೂಮ್', 'Tiles  Granite  Sanitary'), @('AUTO WORKS', 'ಆಟೋ ವರ್ಕ್ಸ್', 'Two Wheeler Service'),
  @('CASH LOAN ON GOLD', 'ಚಿನ್ನದ ಸಾಲ', 'Low Interest  Quick'), @('SPICE GARDEN', 'ಮಸಾಲೆ ಅಂಗಡಿ', 'Pepper  Cardamom  Cashew'),
  @('LUCKY CHICKEN CENTRE', 'ಕೋಳಿ ಅಂಗಡಿ', 'Broiler  Country Chicken'), @('TRAVEL POINT', 'ಟ್ರಾವೆಲ್ಸ್', 'Bus  Train  Flight Tickets'),
  @('KIDS WORLD', 'ಮಕ್ಕಳ ಲೋಕ', 'Toys  Clothes  Cycles'), @('WATER & TANK SERVICE', 'ನೀರಿನ ಟ್ಯಾಂಕ್', 'Cleaning  Plumbing'))
$pal = @(@('#d9161c', '#ffffff', '#ffe04a'), @('#0b3f94', '#ffffff', '#ffd21f'), @('#f7c61a', '#b3121a', '#16307a'), @('#0d6b3a', '#ffffff', '#ffe25a'), @('#ffffff', '#c4151c', '#1a3f8f'),
  @('#1c1c1f', '#f3c23c', '#ffffff'), @('#f26a1b', '#ffffff', '#3a1206'), @('#5c1a6e', '#ffffff', '#ffd84d'), @('#e9eef2', '#0f4f8c', '#cf2027'), @('#8e1420', '#ffe9b0', '#ffffff'), @('#0a7f8c', '#ffffff', '#fff08a'))
$fonts = 'Arial Black', 'Impact', 'Segoe UI Black', 'Verdana', 'Bahnschrift', 'Trebuchet MS', 'Georgia', 'Franklin Gothic Medium'
$bmp = New-Object System.Drawing.Bitmap 2048, 2048; $g = [System.Drawing.Graphics]::FromImage($bmp); $g.SmoothingMode = 'AntiAlias'; $g.TextRenderingHint = 'AntiAlias'
$rnd = New-Object System.Random 7; $cf = New-Object System.Drawing.StringFormat; $cf.Alignment = 'Center'; $cf.LineAlignment = 'Center'; $cf.FormatFlags = 'NoWrap'
function C($h) { [System.Drawing.ColorTranslator]::FromHtml($h) }
function Fit($t, $fam, $w, $h, $style) { $s = $h; while ($s -gt 8) { $f = New-Object System.Drawing.Font $fam, $s, $style, 'Pixel'; $m = $g.MeasureString($t, $f); if ($m.Width -le $w -and $m.Height -le $h * 1.5) { return $f }; $s -= 2 }; return $f }
for ($i = 0; $i -lt 64; $i++) {
  $r = $rows[$i % $rows.Count]; $x = ($i % 4) * 512; $y = [math]::Floor($i / 4) * 128; $p = $pal[($i * 7 + [math]::Floor($i / 32) * 3) % $pal.Count]
  $rc = New-Object System.Drawing.Rectangle $x, $y, 512, 128; $a = C $p[0]; $b = [System.Drawing.Color]::FromArgb([int]($a.R * .72), [int]($a.G * .72), [int]($a.B * .72))
  $br = New-Object System.Drawing.Drawing2D.LinearGradientBrush $rc, $a, $b, ([float](60 + $rnd.Next(60))); $g.FillRectangle($br, $rc)
  $pen = New-Object System.Drawing.Pen (C $p[2]), 5; if ($i % 3 -ne 0) { $g.DrawRectangle($pen, $x + 5, $y + 5, 502, 118) }
  $w = 480; $ox = $x + 16
  if ($i % 4 -eq 1) { $g.FillEllipse((New-Object System.Drawing.SolidBrush (C $p[2])), $x + 18, $y + 22, 84, 84); $ft = Fit $r[0].Substring(0, 1) 'Georgia' 80 60 'Bold'; $g.DrawString($r[0].Substring(0, 1), $ft, (New-Object System.Drawing.SolidBrush $a), (New-Object System.Drawing.RectangleF ($x + 18), ($y + 22), 84, 84), $cf); $w = 392; $ox = $x + 108 }
  $k = ($i % 2 -eq 0); $f1 = Fit $r[0] $fonts[$rnd.Next($fonts.Count)] ($w - 8) 46 'Bold'; $f2 = Fit $r[1] 'Nirmala UI' ($w - 60) 34 'Bold'; $f3 = Fit $r[2] 'Segoe UI' ($w - 40) 19 'Bold'
  $c1 = New-Object System.Drawing.SolidBrush (C $p[1]); $c2 = New-Object System.Drawing.SolidBrush (C $p[2]); $sh = New-Object System.Drawing.SolidBrush ([System.Drawing.Color]::FromArgb(110, 0, 0, 0))
  $yk = $(if ($k) { $y + 6 } else { $y + 62 }); $ye = $(if ($k) { $y + 44 } else { $y + 10 })
  $g.DrawString($r[0], $f1, $sh, (New-Object System.Drawing.RectangleF ($ox + 3), ($ye + 3), $w, 52), $cf); $g.DrawString($r[0], $f1, $c1, (New-Object System.Drawing.RectangleF $ox, $ye, $w, 52), $cf)
  $g.DrawString($r[1], $f2, $c2, (New-Object System.Drawing.RectangleF $ox, $yk, $w, 40), $cf); $g.DrawString($r[2], $f3, $c1, (New-Object System.Drawing.RectangleF $ox, ($y + 98), $w, 24), $cf)
}
$bmp.Save((Join-Path $dir 'shops.png'), [System.Drawing.Imaging.ImageFormat]::Png); "saved $dir\shops.png"
