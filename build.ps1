param(
    [string]$Python='python',
    [string]$Iscc='ISCC.exe',
    [string]$Zig='zig.exe',
    [switch]$Release,
    [string]$Thumbprint=$env:UNILIPI_SIGNING_THUMBPRINT,
    [string]$SignTool='signtool.exe',
    [string]$TimestampUrl='http://timestamp.digicert.com'
)
$ErrorActionPreference='Stop'
Set-Location $PSScriptRoot

function Assert-UniLipiSignature([string]$Path) {
    $signature=Get-AuthenticodeSignature -LiteralPath $Path
    if ($signature.Status -ne 'Valid' -or $signature.SignerCertificate.Thumbprint -ne $Thumbprint -or !$signature.TimeStamperCertificate) {
        throw "Release verification failed for $Path. Check the publisher, trust chain and timestamp."
    }
}

if ($Release) {
    $Thumbprint=($Thumbprint -replace '\s','').ToUpperInvariant()
    if ($Thumbprint -notmatch '^[0-9A-F]{40}$') {
        throw 'Signed release requires a trusted RSA code-signing certificate. Specify -Thumbprint or UNILIPI_SIGNING_THUMBPRINT.'
    }
    $cert=Get-ChildItem Cert:\CurrentUser\My -CodeSigningCert | Where-Object Thumbprint -eq $Thumbprint | Select-Object -First 1
    if (!$cert -or !$cert.HasPrivateKey -or $cert.PublicKey.Oid.Value -ne '1.2.840.113549.1.1.1' -or !$cert.Verify()) {
        throw 'A valid trusted RSA code-signing certificate with its private key is required in CurrentUser\My.'
    }
    if ($TimestampUrl -notmatch '^https?://[a-zA-Z0-9./:_-]+$') {throw 'Invalid timestamp server URL'}
    $SignTool=(Get-Command $SignTool -CommandType Application).Source
} else {
    Write-Warning 'Development build only. Unsigned executables may be blocked by Windows.'
}

if ($Zig -eq 'zig.exe' -and (Test-Path 'compiler\native-tools\ziglang\zig.exe')) {
    $Zig='compiler\native-tools\ziglang\zig.exe'
}
New-Item -ItemType Directory -Path compiler -Force | Out-Null
$env:ZIG_GLOBAL_CACHE_DIR="$PSScriptRoot\compiler\zig-cache"
& $Zig c++ -target x86_64-windows-gnu -shared -O2 -fno-exceptions -fno-rtti -o compiler\UniLipiProfile.dll profile.cpp -lole32 -luuid
if ($LASTEXITCODE) {throw 'Windows profile build failed'}
& $Python branding.py
if ($LASTEXITCODE) {throw 'Brand artwork failed'}
& $Python tests.py
if ($LASTEXITCODE) {throw 'Tests failed'}
& $Python guide.py
if ($LASTEXITCODE) {throw 'PDF generation failed'}
& $Python -m PyInstaller --clean --noconfirm --noconsole --onefile --uac-admin --icon UniLipi.ico --version-file version.txt --add-data 'UniLipi.ico;.' --add-data 'UniLipi-Logo.png;.' --add-data 'dist/UniLipi-User-Guide.pdf;.' --add-data 'fonts;fonts' --add-data 'LICENSE;.' --add-data 'layouts.json;.' --add-data 'engines.js;.' --add-data 'TypeSetu-LICENSE.txt;.' --collect-data indic_transliteration --name UniLipi_All_In_One main.py
if ($LASTEXITCODE) {throw 'Executable build failed'}
$app='dist\UniLipi_All_In_One.exe'
$setup='dist\UniLipi_Setup.exe'
if ($Release) {
    & $SignTool sign /sha1 $Thumbprint /fd SHA256 /tr $TimestampUrl /td SHA256 $app
    if ($LASTEXITCODE) {throw 'Application signing failed'}
    Assert-UniLipiSignature $app
    & $SignTool sign /sha1 $Thumbprint /fd SHA256 /tr $TimestampUrl /td SHA256 'compiler\UniLipiProfile.dll'
    if ($LASTEXITCODE) {throw 'Profile signing failed'}
    Assert-UniLipiSignature 'compiler\UniLipiProfile.dll'
    $command='/Suni=$q'+$SignTool+'$q sign /sha1 '+$Thumbprint+' /fd SHA256 /tr '+$TimestampUrl+' /td SHA256 $f'
    & $Iscc /Q /DSignedBuild $command installer.iss
} else {
    & $Iscc /Q installer.iss
}
if ($LASTEXITCODE) {throw 'Setup build failed'}
if ($Release) {
    Assert-UniLipiSignature $setup
    Assert-UniLipiSignature $app
}
& $Python package_build.py
if ($LASTEXITCODE) {throw 'Package validation failed'}
if ($Release) {
    $out=Join-Path $PSScriptRoot ('release\'+[guid]::NewGuid().ToString('N'))
    New-Item -ItemType Directory -Path $out -Force | Out-Null
    Copy-Item -LiteralPath $app,$setup,'dist\UniLipi-User-Guide.pdf','dist\UniLipi-Source.zip','dist\SHA256SUMS.txt' -Destination $out
    Write-Output "Verified signed release in $out"
}
