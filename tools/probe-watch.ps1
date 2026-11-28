$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
$adb = Get-Command adb -ErrorAction SilentlyContinue
if (-not $adb) {
  $candidates = @("$root\platform-tools\adb.exe", "$env:LOCALAPPDATA\Android\Sdk\platform-tools\adb.exe", "$root\..\platform-tools\adb.exe")
  foreach ($p in $candidates) { if (Test-Path $p) { $adb = Get-Item $p; break } }
}
if (-not $adb) { throw 'ADB nebylo nalezeno. Rozbal Google Platform Tools do slozky platform-tools vedle START-DIAGNOSTIKA.cmd.' }
$exe = if ($adb.Source) { $adb.Source } else { $adb.FullName }
$devices = @(& $exe devices | Where-Object { $_ -match '\tdevice$' })
if ($devices.Count -ne 1) { & $exe devices; throw 'Pripoj prave jedny hodinky a povol USB ladeni, pokud se zobrazi vyzva.' }
$props = @('ro.product.model','ro.product.device','ro.product.name','ro.build.huami.model','ro.product.cpu.abi','ro.build.version.release','ro.build.version.sdk','ro.build.display.id','ro.build.fingerprint','ro.boot.flash.locked','ro.boot.verifiedbootstate')
$result = @(foreach ($prop in $props) { "$prop=$((& $exe shell getprop $prop) -join ' ')" })
$result += '--- DISPLAY ---'; $result += & $exe shell wm size; $result += & $exe shell wm density
$result += '--- BLUETOOTH FEATURES ---'; $result += & $exe shell pm list features | Where-Object { $_ -match 'bluetooth' }
$result += '--- BATTERY ---'; $result += & $exe shell dumpsys battery
$result += '--- HOME HANDLERS ---'; $result += & $exe shell dumpsys package preferred-xml
$result += '--- SYSTEM MOUNTS ---'; $result += & $exe shell cat /proc/mounts | Where-Object { $_ -match ' /system | /vendor ' }
$result += '--- PARTITION NAMES ---'; $result += & $exe shell "if [ -d /dev/block/platform/jzmmc_v1.2.0/by-name ]; then ls -l /dev/block/platform/jzmmc_v1.2.0/by-name; fi"
$result | Set-Content -Encoding UTF8 (Join-Path $root 'watch-probe.txt')
$result
Write-Host 'Hotovo: watch-probe.txt. Pred sdilenim zkontroluj obsah. Zadny zapis do hodinek.'
