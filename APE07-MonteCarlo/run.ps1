$ErrorActionPreference = 'Stop'
Set-Location -LiteralPath $PSScriptRoot
$pythonExe = Join-Path $PSScriptRoot '.venv\Scripts\python.exe'
if (-not (Test-Path -LiteralPath $pythonExe)) {
    $pythonCommand = Get-Command python -ErrorAction SilentlyContinue
    if (-not $pythonCommand) { throw 'Instala Python 3.10 o superior o crea .venv.' }
    $pythonExe = $pythonCommand.Source
}
$portableCompiler = Get-ChildItem -Path (Join-Path $PSScriptRoot 'tools\java\*\bin\javac.exe') -ErrorAction SilentlyContinue | Select-Object -First 1
if ($portableCompiler) {
    $javacExe = $portableCompiler.FullName
    $javaExe = Join-Path $portableCompiler.DirectoryName 'java.exe'
} else {
    $compiler = Get-Command javac -ErrorAction SilentlyContinue
    $runtime = Get-Command java -ErrorAction SilentlyContinue
    if (-not $compiler -or -not $runtime) { throw 'Instala JDK 17 o superior y agrega java y javac al PATH.' }
    $javacExe = $compiler.Source
    $javaExe = $runtime.Source
}
New-Item -ItemType Directory -Force -Path build,results | Out-Null
& $pythonExe -B -X utf8 src\python\main.py
if ($LASTEXITCODE -ne 0) { throw 'Fallo Python.' }
$javaSources = @(Get-ChildItem -LiteralPath (Join-Path $PSScriptRoot 'src\java') -Filter '*.java' -Recurse | ForEach-Object { $_.FullName })
& $javacExe -encoding UTF-8 -d build $javaSources
if ($LASTEXITCODE -ne 0) { throw 'Fallo la compilacion.' }
& $javaExe -cp build Main
if ($LASTEXITCODE -ne 0) { throw 'Fallo Java.' }
& $pythonExe -B -X utf8 src\python\comparacion.py
if ($LASTEXITCODE -ne 0) { throw 'Fallo la comparacion. Comprueba que Matplotlib este instalado.' }
Write-Host 'Listo. Resultados y tabla conjunta en results; graficas y tablas en graficas.'
