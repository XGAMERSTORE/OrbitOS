param([switch]$Remove)
$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
$adb = Get-Command adb -ErrorAction SilentlyContinue
if ($adb) { $exe = $adb.Source } else {
  $exe = @("$root\platform-tools\adb.exe", "$env:LOCALAPPDATA\Android\Sdk\platform-tools\adb.exe") | Where-Object { Test-Path $_ } | Select-Object -First 1
}
if (-not $exe) { throw 'Chybi ADB. Viz START-DIAGNOSTIKA.' }
$devices = @(& $exe devices | Where-Object { $_ -match '\tdevice$' })
if ($devices.Count -ne 1) { throw 'Pripoj prave jedny hodinky.' }
$model = ((& $exe shell getprop ro.build.huami.model) -join '').Trim()
$prod = ((& $exe shell getprop ro.product.model) -join '').Trim()
$abi = ((& $exe shell getprop ro.product.cpu.abi) -join '').Trim()
$sdk = ((& $exe shell getprop ro.build.version.sdk) -join '').Trim()
if (($model -notin @('A1602','A1612')) -and ($prod -notin @('A1602','A1612'))) { throw "Model neoveren: $model / $prod. Nejdrive diagnostika." }
if ($model -in @('A1602','A1612') -and $prod -in @('A1602','A1612') -and $model -ne $prod) { throw "Modely jsou v rozporu. Zastavuji." }
if ($abi -notmatch '^mips' -or $sdk -notin @('21','22')) { throw "Neocekavana platforma $abi / API $sdk. Zastavuji." }
if ($Remove) {
  & $exe uninstall cz.orbitos.watch
  if ($LASTEXITCODE -ne 0) { throw 'Odinstalovani se nezdarilo.' }
  exit
}
$apk = @("$root\watch-debug.apk", "$root\watch\build\outputs\apk\debug\watch-debug.apk") | Where-Object { Test-Path $_ } | Select-Object -First 1
if (-not $apk) { throw 'Chybi sestaveny watch-debug.apk. Nejdrive sestav projekt (viz README).' }
if ((Read-Host 'Nainstalovat zkusmo Orbit Home bez zmeny firmwaru? Napis ANO') -cne 'ANO') { exit }
& $exe install -r $apk
if ($LASTEXITCODE -ne 0) { throw 'Instalace selhala; nic neflashuj.' }
& $exe shell am start -n cz.orbitos.watch/.Home
if ($LASTEXITCODE -ne 0) { throw 'Spusteni selhalo.' }
Write-Host 'Testovaci rozhrani spusteno. Puvodni firmware zustava. Pro navrat pouzij ODEBRAT-TEST.cmd.'
