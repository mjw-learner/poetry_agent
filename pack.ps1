# PowerShell 打包脚本：生成不包含依赖与敏感文件的源码压缩包
$timestamp = Get-Date -Format yyyyMMddHHmmss
$pkgName = "poetry_agent-src-$timestamp.zip"
$include = @('app.py','templates','static','tests','README.md','requirements.txt')
$temp = New-Item -ItemType Directory -Path (Join-Path $env:TEMP "poetry_agent_pack_$timestamp")
foreach ($p in $include) {
    if (Test-Path $p) {
        $dest = Join-Path $temp.FullName $p
        $parent = Split-Path $dest -Parent
        if (!(Test-Path $parent)) { New-Item -ItemType Directory -Path $parent | Out-Null }
        Copy-Item -Path $p -Destination $dest -Recurse -Force
    }
}
Compress-Archive -Path (Join-Path $temp.FullName '*') -DestinationPath $pkgName -Force
Remove-Item -Recurse -Force $temp.FullName
Write-Output "Created $pkgName"
