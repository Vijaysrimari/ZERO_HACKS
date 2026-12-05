$ErrorActionPreference = 'Stop'
$projectRoot = Split-Path -Parent $PSScriptRoot
$audioDir = Join-Path $projectRoot 'deliverables\tightening'
$paragraphs = Get-Content -LiteralPath (Join-Path $audioDir 'narration.json') -Raw -Encoding UTF8 | ConvertFrom-Json
$speaker = New-Object -ComObject SAPI.SpVoice
$speaker.Rate = 1
foreach ($voice in $speaker.GetVoices()) {
    if ($voice.GetDescription() -match 'David|Zira') { $speaker.Voice = $voice; break }
}
for ($i = 0; $i -lt $paragraphs.Count; $i++) {
    $stream = New-Object -ComObject SAPI.SpFileStream
    $stream.Open((Join-Path $audioDir "voice_$i.wav"), 3, $false)
    $speaker.AudioOutputStream = $stream
    [void]$speaker.Speak($paragraphs[$i])
    $stream.Close()
}
Write-Output 'Narration written to local WAV files.'
