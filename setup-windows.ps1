# Windows PowerShell 5.1 compatible. Run using setup-windows.cmd.
$ErrorActionPreference = 'Stop'
$ProgressPreference = 'SilentlyContinue'
$root = $PSScriptRoot
$packages = Join-Path $root 'windows-packages'
$runtime = Join-Path $root 'runtime\windows'
$sdk = Join-Path $runtime 'android-sdk'
$pythonDir = Join-Path $runtime 'python'
$javaDir = Join-Path $runtime 'java'
$image = 'system-images;android-35;google_apis_playstore;x86_64'

function Run-Checked {
    param([string]$Program, [string[]]$Arguments)
    & $Program @Arguments
    if ($LASTEXITCODE -ne 0) { throw "Command failed ($LASTEXITCODE): $Program" }
}

function Install-Archive {
    param([string]$Name, [string]$Destination, [string]$Inner, [string]$Check)
    if (Test-Path $Check) { return }
    $stage = Join-Path $runtime ('extract-' + [guid]::NewGuid().ToString('N'))
    try {
        Write-Host "Extracting $Name ..."
        Expand-Archive -LiteralPath (Join-Path $packages $Name) -DestinationPath $stage
        $source = $stage
        if ($Inner) { $source = Join-Path $stage $Inner }
        if (Test-Path $Destination) { Remove-Item -LiteralPath $Destination -Recurse -Force }
        New-Item -ItemType Directory -Path (Split-Path $Destination) -Force | Out-Null
        Move-Item -LiteralPath $source -Destination $Destination
    } finally {
        if (Test-Path $stage) { Remove-Item -LiteralPath $stage -Recurse -Force }
    }
    if (!(Test-Path $Check)) { throw "Extraction incomplete: $Check" }
}

try {
    if ($env:OS -ne 'Windows_NT' -or ![Environment]::Is64BitOperatingSystem) {
        throw 'This setup requires Windows 10/11 x64.'
    }
    if ($env:PROCESSOR_ARCHITECTURE -eq 'ARM64' -or $env:PROCESSOR_ARCHITEW6432 -eq 'ARM64') {
        throw 'This bundle requires an Intel/AMD x64 computer; ARM Windows is not supported.'
    }
    Write-Host 'First setup needs Internet and at least 12 GB free space.'
    Write-Host 'Android SDK license prompts require your own review and acceptance.'
    New-Item -ItemType Directory -Path $runtime -Force | Out-Null
    $manifest = Get-Content -LiteralPath (Join-Path $packages 'manifest.json') -Raw | ConvertFrom-Json
    foreach ($item in $manifest.packages) {
        $file = Join-Path $packages $item.file
        Write-Host "Checking $($item.file) ..."
        if (!(Test-Path $file)) { throw "Missing package: $file" }
        if ((Get-Item $file).Length -ne $item.size -or (Get-FileHash -LiteralPath $file -Algorithm SHA256).Hash -ne $item.sha256) {
            throw "Package checksum failed: $file. Copy the original package again."
        }
    }
    Install-Archive 'python-3.14.9-embed-amd64.zip' $pythonDir '' (Join-Path $pythonDir 'python.exe')
    # The embedded Python distribution must include this project on sys.path.
    @('python314.zip', '.', '..\..\..', 'import site') | Set-Content -LiteralPath (Join-Path $pythonDir 'python314._pth') -Encoding ASCII
    Install-Archive 'microsoft-jdk-21.0.13.1-windows-x64.zip' $javaDir 'jdk-21.0.13.1+2' (Join-Path $javaDir 'bin\java.exe')
    Install-Archive 'commandlinetools-win-17093898_latest.zip' (Join-Path $sdk 'cmdline-tools\latest') 'cmdline-tools' (Join-Path $sdk 'cmdline-tools\latest\bin\sdkmanager.bat')
    Install-Archive 'platform-tools_r37.0.3-win.zip' (Join-Path $sdk 'platform-tools') 'platform-tools' (Join-Path $sdk 'platform-tools\adb.exe')
    Install-Archive 'emulator-windows_x64-16970787.zip' (Join-Path $sdk 'emulator') 'emulator' (Join-Path $sdk 'emulator\emulator.exe')
    $env:JAVA_HOME = $javaDir
    $env:ANDROID_HOME = $sdk
    $env:ANDROID_SDK_ROOT = $sdk
    $env:ANDROID_USER_HOME = Join-Path $runtime 'android-user'
    $env:ANDROID_AVD_HOME = Join-Path $runtime 'android-avd'
    $env:PATH = "$javaDir\bin;$sdk\platform-tools;$sdk\emulator;" + $env:PATH
    New-Item -ItemType Directory -Path $env:ANDROID_USER_HOME,$env:ANDROID_AVD_HOME -Force | Out-Null
    # 避免 Windows PowerShell 调用外部程序时丢失嵌套引号，使用数字确认模块导入成功。
    Run-Checked (Join-Path $pythonDir 'python.exe') @('-c', 'import server; print(1)')
    Run-Checked (Join-Path $javaDir 'bin\java.exe') @('-version')
    # 新版 Android CLI 使用斜杠形式的包名，并分别安装平台与系统镜像。
    $android = Join-Path $sdk 'cmdline-tools\latest\bin\android.exe'
    if (!(Test-Path (Join-Path $sdk 'platforms\android-35\android.jar'))) {
        Run-Checked $android @('--sdk', $sdk, 'sdk', 'install', 'platforms/android-35')
        if (!(Test-Path (Join-Path $sdk 'platforms\android-35\android.jar'))) { throw 'Android platform installation incomplete.' }
    }
    if (!(Test-Path (Join-Path $sdk 'system-images\android-35\google_apis_playstore\x86_64\system.img'))) {
        Write-Host 'Downloading Android 15 system image (about 1.8 GB). Keep this window open.'
        Run-Checked $android @('--sdk', $sdk, 'sdk', 'install', 'system-images/android-35/google_apis_playstore/x86_64')
        if (!(Test-Path (Join-Path $sdk 'system-images\android-35\google_apis_playstore\x86_64\system.img'))) { throw 'Android system image installation incomplete.' }
    }
    $avd = Join-Path $env:ANDROID_AVD_HOME 'queue-xiaoshan.avd'
    if (!(Test-Path (Join-Path $avd 'config.ini')) -or !(Test-Path (Join-Path $env:ANDROID_AVD_HOME 'queue-xiaoshan.ini'))) {
        Write-Host 'Creating Android virtual device ...'
        'no' | & (Join-Path $sdk 'cmdline-tools\latest\bin\avdmanager.bat') create avd --force --name queue-xiaoshan --package $image --device pixel_6 --path $avd
        if ($LASTEXITCODE -ne 0) { throw 'Could not create the Android virtual device.' }
    }
    & (Join-Path $sdk 'emulator\emulator.exe') -accel-check
    if ($LASTEXITCODE -ne 0) {
        Write-Host 'Enable CPU virtualization in BIOS/UEFI and Windows Hypervisor Platform in Windows Features, then reboot.' -ForegroundColor Yellow
        Write-Host 'Setup files are ready. After reboot, double-click launch-windows.cmd.'
        Read-Host 'Press Enter to finish'
        exit 2
    }
    Write-Host 'Setup complete. Opening the local website.' -ForegroundColor Green
    exit 0
} catch {
    Write-Host $_.Exception.Message -ForegroundColor Red
    exit 1
}
