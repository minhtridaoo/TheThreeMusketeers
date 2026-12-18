# Xuất Slide_CS221.pptx -> Slide_CS221.pdf bằng PowerPoint COM
$here = Split-Path -Parent $MyInvocation.MyCommand.Path
$pptx = Join-Path $here "Slide_CS221.pptx"
$pdf  = Join-Path $here "Slide_CS221.pdf"
$pp = New-Object -ComObject PowerPoint.Application
$p = $pp.Presentations.Open($pptx, $true, $false, $false)
$p.SaveAs($pdf, 32)
$p.Close()
$pp.Quit()
Write-Output "PDF: $pdf"
