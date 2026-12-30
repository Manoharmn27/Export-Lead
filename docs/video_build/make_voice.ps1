# Build the voice track for the cartoon walkthrough v2.
# Reads voice_lines_v2.txt (index|start_seconds|text) and writes voice_v2/vN.wav.
#   powershell.exe -NoProfile -ExecutionPolicy Bypass -File make_voice.ps1
Add-Type -AssemblyName System.Speech

$root = Split-Path -Parent $MyInvocation.MyCommand.Path
$src  = Join-Path $root 'voice_lines_v2.txt'
$out  = Join-Path $root 'voice_v2'
New-Item -ItemType Directory -Force -Path $out | Out-Null

$synth = New-Object System.Speech.Synthesis.SpeechSynthesizer
$synth.SelectVoice('Microsoft Zira Desktop')
$synth.Rate = 0
$synth.Volume = 100

foreach ($line in (Get-Content -Path $src -Encoding UTF8)) {
    if ($line.Trim() -eq '' -or $line.StartsWith('#')) { continue }
    $p = $line.Split('|')
    if ($p.Count -lt 3) { continue }
    $n = $p[0].Trim()
    $text = $p[2]
    $file = Join-Path $out ('v{0}.wav' -f $n)
    $synth.SetOutputToWaveFile($file)
    $synth.Speak($text)
    $synth.SetOutputToNull()
    Write-Output ('v{0} written' -f $n)
}
$synth.Dispose()
