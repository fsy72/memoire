[CmdletBinding()]
param(
    [switch]$CheckOnly
)

$ErrorActionPreference = 'Stop'
$projectRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
$requiredDirectories = @('data', 'envs', 'src', 'audio', 'mesures', 'ecoute', 'docs', 'tests')

foreach ($directory in $requiredDirectories) {
    $path = Join-Path $projectRoot $directory
    if (-not (Test-Path -LiteralPath $path -PathType Container)) {
        throw "Repertoire requis absent : $path"
    }
}

Write-Host 'Structure du banc d''essai verifiee.'
if ($CheckOnly) {
    exit 0
}

Write-Host 'Aucune phase de generation ou de mesure n''est encore activee.'
