# La parte de PowerPoint de para_powerpoint.py: pone los videos, el fundido entre diapositivas y la letra Play
# incrustada, y guarda el pptx y el PDF.     pwsh -File para_powerpoint.ps1 <previo.pptx> <videos.json> <salida.pptx> <salida.pdf>
param([string]$previo, [string]$lista, [string]$pptx, [string]$pdf)
$ErrorActionPreference = "Stop"
$datos = Get-Content $lista -Raw -Encoding UTF8 | ConvertFrom-Json

# La letra Play, cargada solo por esta vez (no queda instalada): PowerPoint incrusta las letras que tiene a mano.
Add-Type -Namespace Letras -Name Gdi -MemberDefinition @'
[DllImport("gdi32.dll", CharSet = CharSet.Unicode)] public static extern int AddFontResourceEx(string archivo, uint modo, IntPtr reservado);
[DllImport("gdi32.dll", CharSet = CharSet.Unicode)] public static extern bool RemoveFontResourceEx(string archivo, uint modo, IntPtr reservado);
[DllImport("user32.dll")] public static extern IntPtr SendMessageTimeout(IntPtr ventana, uint mensaje, IntPtr w, IntPtr l, uint modo, uint espera, out IntPtr resultado);
'@
function Avisar-Letras { $r = [IntPtr]::Zero; [void][Letras.Gdi]::SendMessageTimeout([IntPtr]0xffff, 0x001D, [IntPtr]::Zero, [IntPtr]::Zero, 2, 1000, [ref]$r) }
foreach ($letra in $datos.letras) { [void][Letras.Gdi]::AddFontResourceEx($letra, 0, [IntPtr]::Zero) }
Avisar-Letras

$abierto = @(Get-Process POWERPNT -ErrorAction SilentlyContinue).Count -gt 0       # si ya estaba abierto, no se lo cierra
$app = New-Object -ComObject PowerPoint.Application
try {
  $p = $app.Presentations.Open($previo, $false, $false, $false)                   # sin ventana
  foreach ($v in $datos.videos) {
    $d = $p.Slides.Item([int]$v.diapositiva)
    $tapa = $d.Shapes.Item([string]$v.forma)
    $z = $tapa.ZOrderPosition
    $video = $d.Shapes.AddMediaObject2($v.video, 0, -1, $tapa.Left, $tapa.Top, $tapa.Width, $tapa.Height)
    $video.MediaFormat.SetDisplayPictureFromFile($v.tapa)
    while ($video.ZOrderPosition -gt $z + 1) { $video.ZOrder(3) }                  # justo encima de la tapa, que se borra
    $pasos = $d.TimeLine.MainSequence
    for ($i = $pasos.Count; $i -ge 1; $i--) { if ($pasos.Item($i).Shape.Name -eq $video.Name) { $pasos.Item($i).Delete() } }   # lo que PowerPoint le pone solo
    $lugar = 0; $como = 2
    for ($i = 1; $i -le $pasos.Count; $i++) { if ($pasos.Item($i).Shape.Name -eq $v.forma) { $lugar = $i; $como = $pasos.Item($i).Timing.TriggerType; break } }
    if ($lugar -gt 0) {                                                            # aparecia con un clic: el video aparece igual y arranca
      $aparece = $pasos.AddEffect($video, 10, 0, $como)                            # 10: fundido
      $aparece.Timing.Duration = 0.4
      $aparece.MoveTo($lugar)
      $arranca = $pasos.AddEffect($video, 83, 0, 2)                                # 83: reproducir; 2: con el anterior
      $arranca.MoveTo($lugar + 1)
    } else {                                                                       # se ve desde el principio: arranca al llegar
      $arranca = $pasos.AddEffect($video, 83, 0, 2)
      $arranca.MoveTo(1)
    }
    $video.AnimationSettings.PlaySettings.LoopUntilStopped = -1                    # se repite
    $tapa.Delete()
    $video.Name = $v.forma
  }
  foreach ($d in $p.Slides) {
    $d.SlideShowTransition.EntryEffect = 3849                                      # fundido suave
    $d.SlideShowTransition.Duration = 0.5
  }
  $p.SlideShowSettings.ShowMediaControls = 0
  $p.SaveAs($pptx, 24, -1)                                                         # pptx, con las letras incrustadas
  $p.SaveAs($pdf, 32)                                                              # PDF
  $p.Close()
} finally {
  if (-not $abierto) { $app.Quit() }
  [void][System.Runtime.InteropServices.Marshal]::ReleaseComObject($app)
  foreach ($letra in $datos.letras) { [void][Letras.Gdi]::RemoveFontResourceEx($letra, 0, [IntPtr]::Zero) }
  Avisar-Letras
}
"listo: $($datos.videos.Count) videos"
