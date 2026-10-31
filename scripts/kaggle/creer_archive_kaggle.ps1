param(
    [string]$CorpusRoot = (Join-Path $PSScriptRoot '..\corpus_prototype'),
    [string]$OutputPath = (Join-Path $PSScriptRoot 'wolof_tts_corpus_kaggle.zip')
)

$CorpusRoot = (Resolve-Path -LiteralPath $CorpusRoot).Path
$OutputPath = [System.IO.Path]::GetFullPath($OutputPath)
if (Test-Path -LiteralPath $OutputPath) {
    throw "L'archive existe déjà : $OutputPath. Supprimez-la uniquement si vous voulez la recréer."
}

Add-Type -AssemblyName System.IO.Compression
Add-Type -AssemblyName System.IO.Compression.FileSystem
$includedFolders = @('audio', 'fine_tuning', 'manifests')
$files = foreach ($folder in $includedFolders) {
    $folderPath = Join-Path $CorpusRoot $folder
    if (-not (Test-Path -LiteralPath $folderPath)) {
        throw "Dossier attendu introuvable : $folderPath"
    }
    Get-ChildItem -LiteralPath $folderPath -File -Recurse
}

$stream = [System.IO.File]::Open($OutputPath, [System.IO.FileMode]::CreateNew)
try {
    $zip = [System.IO.Compression.ZipArchive]::new($stream, [System.IO.Compression.ZipArchiveMode]::Create, $false)
    try {
        $index = 0
        foreach ($file in $files) {
            $relative = $file.FullName.Substring($CorpusRoot.Length + 1).Replace('\', '/')
            $entry = $zip.CreateEntry($relative, [System.IO.Compression.CompressionLevel]::Optimal)
            $input = [System.IO.File]::OpenRead($file.FullName)
            $output = $entry.Open()
            try { $input.CopyTo($output) } finally { $output.Dispose(); $input.Dispose() }
            $index++
            if ($index % 250 -eq 0) { Write-Output "Ajoutés : $index / $($files.Count)" }
        }
    } finally { $zip.Dispose() }
} catch {
    if (Test-Path -LiteralPath $OutputPath) { Remove-Item -LiteralPath $OutputPath -Force }
    throw
} finally { $stream.Dispose() }

$sizeMb = [math]::Round((Get-Item -LiteralPath $OutputPath).Length / 1MB, 2)
Write-Output "Archive créée : $OutputPath ($sizeMb MB, $($files.Count) fichiers)"
