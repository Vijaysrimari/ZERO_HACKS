$ErrorActionPreference = 'Stop'
$dir = 'C:/Users/ASUS/OneDrive/Documents/ChatGPT/ZERO_HACKS/deliverables/simulation'
$texts = Get-Content -Raw -Encoding UTF8 (Join-Path $dir 'narration.json') | ConvertFrom-Json
$voice = New-Object -ComObject SAPI.SpVoice
$voice.Rate = 2
for ($i=0; $i -lt $texts.Count; $i++) {
 $stream = New-Object -ComObject SAPI.SpFileStream
 $stream.Open((Join-Path $dir ("voice_" + $i + ".wav")),3,$false)
 $voice.AudioOutputStream = $stream
 [void]$voice.Speak($texts[$i])
 $stream.Close()
}
