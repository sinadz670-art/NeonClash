# Run with Docker Desktop using Linux containers on WSL2.
$ErrorActionPreference = 'Stop'
$root = (Resolve-Path -LiteralPath (Join-Path $PSScriptRoot '..')).Path
$out = Join-Path $root 'dist'
New-Item -Path $out -ItemType Directory -Force | Out-Null
$name = 'neonclash-build'
function Invoke-NeonDocker {
    & docker @args
    if ($LASTEXITCODE -ne 0) { throw "Docker command failed with code $LASTEXITCODE" }
}
$existing = Invoke-NeonDocker container ls -a --filter "name=^/$name$" --format '{{.Names}}'
if ($existing -eq $name) {
    $config = (Invoke-NeonDocker inspect $name | ConvertFrom-Json)[0]
    $source = ($config.Mounts | Where-Object Destination -eq '/source').Source
    $linuxPath = '/run/desktop/mnt/host/' + $root.Substring(0,1).ToLower() + $root.Substring(2).Replace('\','/')
    if (($source -ne $root) -and ($source -ne $linuxPath) -and ($source -ne $root.Replace('\','/'))) {
        throw 'Container name is in use by a different workspace.'
    }
    if (-not $config.State.Running) { Invoke-NeonDocker start $name }
} else {
    Invoke-NeonDocker run -d --name $name -v "${root}:/source:ro" -v "${out}:/out" -w /game ubuntu:24.04 sleep infinity
}
Invoke-NeonDocker exec $name bash -ec 'if ! test -x /opt/env/bin/buildozer; then bash /source/tools/setup.sh; fi; bash /source/tools/sdk.sh; source /opt/env/bin/activate; NEON_STAGE=/game NEON_OUT=/out bash /source/tools/android.sh'

