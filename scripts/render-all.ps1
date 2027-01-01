# Renders the four walks through the venue, then the four stills. Safe to run again: finished frames are kept.
# Delete renders/<place>-frames first if the venue or that walk has changed.
Set-Location (Split-Path $PSScriptRoot -Parent)
$blender = "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe"
$env:PYTHONDONTWRITEBYTECODE = "1"

function Invoke-Render($rest) {
    Write-Host "Rendering $rest ..."
    & $blender -b --python-exit-code 1 -P "scripts/blender/world.py" -- @rest |
        Select-String "Saved:|RENDERED|Error"
    if ($LASTEXITCODE -ne 0) { Write-Host "Stopped: $rest failed"; exit 1 }
}

foreach ($place in "path", "haldi", "mehendi", "celebration") { Invoke-Render @("video", $place) }
Invoke-Render @("still", "path,haldi,mehendi,celebration", "100", "200")
Write-Host "All renders finished."
