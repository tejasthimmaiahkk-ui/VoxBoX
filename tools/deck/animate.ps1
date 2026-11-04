# Adds clean motion to the built deck in PowerPoint (pptxgenjs cannot write animations):
#   * a smooth fade transition on every slide;
#   * on each slide, everything except the title fades in, one visual unit at a time, in reading
#     order. A unit is a card plus every shape that sits inside it, or a standalone shape.
#     Units play automatically (after previous), so the deck needs no extra clicks.
param(
    [string]$Deck = "$PSScriptRoot\..\..\outputs\VoxBox_Presentation.pptx",
    # A slide that marks a change of section gets its own transition, e.g. 7:3896 for a reveal
    # through black (ppEffectRevealBlackLeft) where a light deck turns dark.
    [string]$Feature = ""
)
$ErrorActionPreference = "Stop"
$Deck = [System.IO.Path]::GetFullPath($Deck)

$ppEffectFadeSmoothly = 3849
$msoAnimEffectFade = 10
$msoAnimTriggerWithPrevious = 2
$msoAnimTriggerAfterPrevious = 3
$msoShapeRoundedRectangle = 5

$app = New-Object -ComObject PowerPoint.Application
$pres = $app.Presentations.Open($Deck, $false, $false, $false)
try {
    foreach ($slide in $pres.Slides) {
        $t = $slide.SlideShowTransition
        $t.EntryEffect = $ppEffectFadeSmoothly
        $t.Duration = 0.6
        if ($Feature) {
            $parts = $Feature.Split(":")
            if ([int]$parts[0] -eq $slide.SlideIndex) {
                $t.EntryEffect = [int]$parts[1]
                $t.Duration = 1.6
            }
        }

        $seq = $slide.TimeLine.MainSequence
        for ($k = $seq.Count; $k -ge 1; $k--) { $seq.Item($k).Delete() }

        $shapes = @()
        foreach ($s in $slide.Shapes) { $shapes += $s }
        if ($shapes.Count -le 1) { continue }
        $titleShape = $shapes[0]   # the builder always adds the title first

        $cards = $shapes | Where-Object { $_.Type -eq 1 -and $_.AutoShapeType -eq $msoShapeRoundedRectangle -and $_.Width -gt 100 }
        $claimed = @{}
        $units = @()
        foreach ($c in $cards) {
            $members = @($c)
            $claimed[$c.Name] = $true
            foreach ($s in $shapes) {
                if ($claimed.ContainsKey($s.Name) -or $s.Name -eq $titleShape.Name) { continue }
                $cx = $s.Left + $s.Width / 2; $cy = $s.Top + $s.Height / 2
                if ($cx -ge $c.Left -and $cx -le $c.Left + $c.Width -and $cy -ge $c.Top -and $cy -le $c.Top + $c.Height) {
                    $members += $s; $claimed[$s.Name] = $true
                }
            }
            $units += [pscustomobject]@{ Top = $c.Top; Left = $c.Left; Shapes = $members }
        }
        foreach ($s in $shapes) {
            if ($claimed.ContainsKey($s.Name) -or $s.Name -eq $titleShape.Name) { continue }
            $units += [pscustomobject]@{ Top = $s.Top; Left = $s.Left; Shapes = @($s) }
        }
        # Reading order: rows first (within 20 pt counts as one row), then left to right.
        $units = $units | Sort-Object @{ Expression = { [math]::Round($_.Top / 20) } }, @{ Expression = { $_.Left } }

        $first = $true
        foreach ($u in $units) {
            $lead = $true
            foreach ($s in $u.Shapes) {
                $trigger = if ($lead) { $msoAnimTriggerAfterPrevious } else { $msoAnimTriggerWithPrevious }
                $e = $seq.AddEffect($s, $msoAnimEffectFade, 0, $trigger)
                $e.Timing.Duration = 0.45
                if ($lead -and -not $first) { $e.Timing.TriggerDelayTime = 0.1 }
                $lead = $false
            }
            $first = $false
        }
    }
    $pres.Save()
    "animated $($pres.Slides.Count) slides"
}
finally {
    $pres.Close()
    $app.Quit()
}
