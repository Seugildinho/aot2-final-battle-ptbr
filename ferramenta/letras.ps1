param([string]$entrada, [string]$saida)
$ErrorActionPreference = "Stop"
# Desenha cada texto da lista em branco sobre preto e grava os pixels (int32 w, h, bytes).
Add-Type -AssemblyName System.Drawing
$l = Get-Content -Raw -Encoding UTF8 $entrada | ConvertFrom-Json
$f = [IO.File]::Create($saida); $gr = New-Object IO.BinaryWriter $f
$sf = New-Object Drawing.StringFormat ([Drawing.StringFormat]::GenericTypographic); $sf.FormatFlags = $sf.FormatFlags -bor 2048
foreach ($i in $l) {
  $p = New-Object Drawing.Drawing2D.GraphicsPath
  $ff = New-Object Drawing.FontFamily $i.fonte
  $p.AddString($i.t, $ff, [int]$i.estilo, [single]$i.px, (New-Object Drawing.PointF 0, 0), $sf)
  $b = $p.GetBounds(); $W = [int][Math]::Ceiling($b.Right + 8); $H = [int][Math]::Ceiling($i.px * 1.45)
  $m = New-Object Drawing.Bitmap $W, $H, ([Drawing.Imaging.PixelFormat]::Format32bppRgb)
  $g = [Drawing.Graphics]::FromImage($m); $g.SmoothingMode = 'AntiAlias'; $g.Clear([Drawing.Color]::Black)
  $g.TranslateTransform(4, 0); $g.FillPath([Drawing.Brushes]::White, $p)
  $d = $m.LockBits((New-Object Drawing.Rectangle 0, 0, $W, $H), 'ReadOnly', $m.PixelFormat)
  $a = New-Object byte[] ($d.Stride * $H); [Runtime.InteropServices.Marshal]::Copy($d.Scan0, $a, 0, $a.Length); $m.UnlockBits($d)
  $gr.Write([int]$W); $gr.Write([int]$H); $gr.Write($a); $g.Dispose(); $m.Dispose(); $p.Dispose()
}
$gr.Close()
