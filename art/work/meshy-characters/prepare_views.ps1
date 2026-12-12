$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.Drawing

$root = 'c:\Users\trant\Desktop\Source\Blender'
$srcDir = Join-Path $root 'docs\Blender_Master_Character_V3_Complete'
$outRoot = Join-Path $root 'art\work\meshy-characters\inputs'

function Save-CleanViews {
  param(
    [string]$Name,
    [string]$SourceFile,
    [int]$DivY,
    [array]$Views
  )

  $srcPath = Join-Path $srcDir $SourceFile
  $outDir = Join-Path $outRoot $Name
  New-Item -ItemType Directory -Force -Path $outDir | Out-Null

  $bmp = [System.Drawing.Bitmap]::FromFile($srcPath)
  try {
    $canvasSize = 768
    $padY = 36
    $innerH = $canvasSize - 2 * $padY
    $scale = $innerH / [double]$DivY

    $strip = New-Object System.Drawing.Bitmap ($canvasSize * $Views.Count), $canvasSize
    $sg = [System.Drawing.Graphics]::FromImage($strip)
    $sg.InterpolationMode = [System.Drawing.Drawing2D.InterpolationMode]::HighQualityBicubic

    $idx = 0
    foreach ($v in $Views) {
      $x1 = [int]$v.X1
      $x2 = [int]$v.X2
      $w = $x2 - $x1

      # Build clean linear vertical gradient background from top/bottom clean corners (no fingertip/hem tint)
      $topL = $bmp.GetPixel($x1 + 3, 8)
      $topR = $bmp.GetPixel($x2 - 4, 8)
      $botL = $bmp.GetPixel($x1 + 3, $DivY - 8)
      $botR = $bmp.GetPixel($x2 - 4, $DivY - 8)
      $leftBg = New-Object System.Drawing.Color[] $DivY
      $rightBg = New-Object System.Drawing.Color[] $DivY
      for ($y = 0; $y -lt $DivY; $y++) {
        $ty = $y / [double]($DivY - 1)
        $leftBg[$y] = [System.Drawing.Color]::FromArgb(255,
          [int][Math]::Round($topL.R * (1 - $ty) + $botL.R * $ty),
          [int][Math]::Round($topL.G * (1 - $ty) + $botL.G * $ty),
          [int][Math]::Round($topL.B * (1 - $ty) + $botL.B * $ty))
        $rightBg[$y] = [System.Drawing.Color]::FromArgb(255,
          [int][Math]::Round($topR.R * (1 - $ty) + $botR.R * $ty),
          [int][Math]::Round($topR.G * (1 - $ty) + $botR.G * $ty),
          [int][Math]::Round($topR.B * (1 - $ty) + $botR.B * $ty))
      }

      $slice = New-Object System.Drawing.Bitmap $w, $DivY
      for ($y = 0; $y -lt $DivY; $y++) {
        for ($x = 0; $x -lt $w; $x++) {
          $slice.SetPixel($x, $y, $bmp.GetPixel($x1 + $x, $y))
        }
      }

      if ($v.ContainsKey('CleanRects')) {
        foreach ($r in $v.CleanRects) {
          $rx1 = [Math]::Max(0, [int]$r.X1 - $x1)
          $ry1 = [Math]::Max(0, [int]$r.Y1)
          $rx2 = [Math]::Min($w - 1, [int]$r.X2 - $x1)
          $ry2 = [Math]::Min($DivY - 1, [int]$r.Y2)
          for ($y = $ry1; $y -le $ry2; $y++) {
            $bgc = $rightBg[$y]
            for ($x = $rx1; $x -le $rx2; $x++) {
              $slice.SetPixel($x, $y, $bgc)
            }
          }
        }
      }

      $drawW = [int][Math]::Round($w * $scale)
      $drawH = $innerH
      $drawX = [int][Math]::Floor(($canvasSize - $drawW) / 2.0)

      # Fill canvas seamlessly matching left edge on left, right edge on right
      $outBmp = New-Object System.Drawing.Bitmap $canvasSize, $canvasSize
      for ($y = 0; $y -lt $canvasSize; $y++) {
        $srcY = [int][Math]::Round(($y - $padY) / $scale)
        if ($srcY -lt 2) { $srcY = 2 }
        elseif ($srcY -ge $DivY - 3) { $srcY = $DivY - 3 }
        $cL = $leftBg[$srcY]
        $cR = $rightBg[$srcY]
        for ($x = 0; $x -lt $canvasSize; $x++) {
          if ($x -le $drawX) { $outBmp.SetPixel($x, $y, $cL) }
          elseif ($x -ge ($drawX + $drawW - 1)) { $outBmp.SetPixel($x, $y, $cR) }
          else {
            $t = ($x - $drawX) / [double]$drawW
            $rr = [int][Math]::Round($cL.R * (1 - $t) + $cR.R * $t)
            $gg = [int][Math]::Round($cL.G * (1 - $t) + $cR.G * $t)
            $bb = [int][Math]::Round($cL.B * (1 - $t) + $cR.B * $t)
            $outBmp.SetPixel($x, $y, [System.Drawing.Color]::FromArgb(255, $rr, $gg, $bb))
          }
        }
      }

      $g = [System.Drawing.Graphics]::FromImage($outBmp)
      $g.InterpolationMode = [System.Drawing.Drawing2D.InterpolationMode]::HighQualityBicubic
      $g.SmoothingMode = [System.Drawing.Drawing2D.SmoothingMode]::HighQuality
      $g.PixelOffsetMode = [System.Drawing.Drawing2D.PixelOffsetMode]::Half
      $ia = New-Object System.Drawing.Imaging.ImageAttributes
      $ia.SetWrapMode([System.Drawing.Drawing2D.WrapMode]::TileFlipXY)
      $destRect = New-Object System.Drawing.Rectangle $drawX, $padY, $drawW, $drawH
      $g.DrawImage($slice, $destRect, 0, 0, $w, $DivY, [System.Drawing.GraphicsUnit]::Pixel, $ia)
      $ia.Dispose()
      $g.Dispose()

      $outFile = Join-Path $outDir "$($v.Label).png"
      $outBmp.Save($outFile, [System.Drawing.Imaging.ImageFormat]::Png)
      $sg.DrawImage($outBmp, $idx * $canvasSize, 0)

      $outBmp.Dispose()
      $slice.Dispose()
      $idx++
    }

    $stripFile = Join-Path $outDir "${Name}_4views_preview.png"
    $strip.Save($stripFile, [System.Drawing.Imaging.ImageFormat]::Png)
    $sg.Dispose()
    $strip.Dispose()
    Write-Output "Saved $Name views to $outDir"
  } finally {
    $bmp.Dispose()
  }
}

# Male: Bảng tham chiếu người mẫu nam toàn cảnh-2.png (1536x1024, top row y=0..456)
Save-CleanViews -Name 'male' -SourceFile 'Bảng tham chiếu người mẫu nam toàn cảnh-2.png' -DivY 456 -Views @(
  @{ Label = '000_Front'; X1 = 18;   X2 = 258;  CleanRects = @() },
  @{ Label = '090_Left';  X1 = 448;  X2 = 592;  CleanRects = @() },
  @{ Label = '180_Back';  X1 = 746;  X2 = 977;  CleanRects = @() },
  @{ Label = '270_Right'; X1 = 1134; X2 = 1299; CleanRects = @() }
)

# Female: Bảng tham chiếu váy cưới tím lộng lẫy-5.png (1536x1024, top row y=0..492)
Save-CleanViews -Name 'female' -SourceFile 'Bảng tham chiếu váy cưới tím lộng lẫy-5.png' -DivY 492 -Views @(
  @{ Label = '000_Front'; X1 = 5;    X2 = 248;  CleanRects = @(@{X1=238;Y1=420;X2=248;Y2=492}) },
  @{ Label = '090_Left';  X1 = 438;  X2 = 598;  CleanRects = @() },
  @{ Label = '180_Back';  X1 = 766;  X2 = 979;  CleanRects = @() },
  @{ Label = '270_Right'; X1 = 1156; X2 = 1327; CleanRects = @() }
)
