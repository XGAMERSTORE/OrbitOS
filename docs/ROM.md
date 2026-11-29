# Orbit OS — brány před instalací ROM

Cílové zařízení: **Amazfit Pace A1612, ROM 2.8.5.0** (potvrzeno na obrazovce hodinek 28. 11. 2026). Předpoklady MIPS, Android 5.x a 320×300 je stále nutné ověřit přes ADB. Stav bootloaderu neznámý. A1602 není cílem tohoto konkrétního sestavení.

## Kandidát původního firmware
Komunitní archiv Paceficator/Saratoga: [popis stock ROM 2.8.5.0](https://www.htcmania.com/archive/index.php/t-1378116.html), [AndroidFileHost](https://www.androidfilehost.com/?fid=4349826312261647553), [MediaFire](https://www.mediafire.com/file/b0gg16t31fyq5fc/Stock_US_2.8.5.0_Firmware_Installer_Amazfit_Pace.zip/file). Dostupnost binárního archivu, jeho obsah, původ a kontrolní součet nejsou ověřeny. Nepoužívat k flashování, dokud nejsou ověřeny. Jde o kandidáta pro obnovu a integraci, nikoli Orbit OS. Sériová čísla a diagnostické výpisy nepublikovat.

Po ADB diagnostice lze samostatně zkontrolovat stav bootloaderu pomocí `adb reboot bootloader`, `fastboot devices`, `fastboot getvar unlocked`, `fastboot reboot` (pokud fastboot zařízení rozpozná). Tyto příkazy nic neflashují ani neodemykají; při nejasném výsledku zastavit. Neprovádět `fastboot oem unlock` ani `fastboot flash` bez ověřeného postupu obnovy.

## Import stock archivu 2.8.5.0
AndroidFileHost uvádí 331,6 MB a MD5 `6a585ccada2e6d673613721ff127243a` (Saratoga, 27. 11. 2019). Stáhni ZIP z odkazu výše na PC, nespouštěj jeho instalátor. Z kořene projektu spusť `python tools/import_stock_a1612.py Stock_US_2.8.5.0_Firmware_Installer_Amazfit_Pace.zip`. Nástroj ověří zveřejněné MD5, rozbalí pouze boot.img a system.img (případně z gzip), identifikuje formát a vytvoří SHA-256 manifest. MD5 není důkaz autenticity; build.prop, kapacita oddílu, integrita filesystemu a možnost obnovy vyžadují kontrolu. Binární ZIP se nepodařilo stáhnout z vývojového prostředí; import na skutečném archivu nebyl proveden. Nástroj nevytváří Orbit ROM ani neflashuje. Originální obrazy uchovávej mimo veřejný repozitář.

## Stock obraz skutečně ověřen (offline)
Dodán komunitní archiv, MD5 odpovídá zveřejněné hodnotě. Vnitřní MD5 obou gzip souborů odpovídají md5s.txt. Rozbalený system.img je raw EXT4, 864026624 bajtů, blok 4096, 210944 bloků, 44325 volných bloků dle superbloku; SHA-256 `567697144bc26eead0f6af5f503f92e3a4fa2deb5d55d19417320491078b4a49`. Přímo z EXT4 přečten build.prop a potvrzeny A1612, huangheUS-2.8.5.0, API 22 a MIPS. Boot a recovery mají Android boot header. Stock /app/MyWatch/MyWatch.apk má root:root, 0644 a security.selinux u:object_r:system_file:s0 s NUL; adresář má 0755 a stejný kontext. Stock instalátor INSTALL_US.bat mimo jiné zapisuje do celého mmcblk0; pro Orbit nepoužívat. Binární firmware není publikován v GitHubu.

Nový nástroj `tools/build_a1612_image.py` připravuje kandidátní raw EXT4 obraz z přesně ověřeného stock system.img a sestaveného watch APK; vyžaduje Linux/WSL, e2fsprogs, aapt a apksigner. Příklad: `python3 tools/build_a1612_image.py --stock stock-A1612-2.8.5.0/system.img --apk watch-debug.apk --out OrbitOS-A1612-system.img`. Zachovává stock launcher, přidává alternativní HOME s odpovídajícími metadaty, kontroluje podpis pro API 22, integritu FS a čte APK zpět. Neprovádí flash, nemění boot/recovery a nezajišťuje automatický výběr HOME. Nástroj zatím nebyl end-to-end spuštěn; chybí sestavené APK a e2fsprogs CLI. Kapacitu skutečného oddílu a obnovu je ještě třeba ověřit. Nevydávat jako hotovou ROM.

## Ověřené údaje z ADB
- A1612 / `huangheUS`, `watch`, build `huangheUS-2.8.5.0`, Android 5.1, API 22, MIPS.
- Displej 320 × 300, density 238; Bluetooth Classic i LE deklarovány systémem (funkčnost bridge není ověřena).
- `/system` je EXT4, připojený read-only; mapování oddílů: boot p1, recovery p2, system p7, data p8 na mmcblk0.
- `ro.boot.flash.locked` a `ro.boot.verifiedbootstate` jsou prázdné: stav bootloaderu není znám. Ověřit `fastboot getvar unlocked` a `fastboot getvar version-bootloader` bez flashování.
- Velikost oddílů, původní obraz, možnost obnovy a funkční boot Orbit OS zatím neověřeny.

1. Nabít a použít datovou kolébku. `START-DIAGNOSTIKA.cmd` pouze čte. Ověřit model, API, ABI, verzi systému, bootloader, HOME a oddíly. Neodemykat bootloader naslepo.
2. GitHub Actions musí skutečně úspěšně sestavit oba APK. Ověřit podpis, manifest a kompatibilitu dex. Zkusit Orbit Home do uživatelské části a odinstalaci. Zkontrolovat, zda fyzické tlačítko, uspání, probuzení a originální launcher fungují.
3. Získat přesně odpovídající stock firmware a nezávisle ověřený postup návratu; ověřit původ a SHA-256. Zálohovat dostupná data a neprovádět flash bez ověřené možnosti obnovy. Bootloader a oddíly se mohou mezi firmware lišit.
4. Teprve poté připravit pracovní systémový strom nástrojem `prepare_rom.py`. Zachovat metadata a SELinux kontexty, identitu a podpis aplikací, původní systémové služby a ovladače. Integraci výchozího HOME řešit podle skutečného firmwaru. Nástroj strom pouze kopíruje, NEvytváří obraz.
5. Před vytvořením obrazu rozhodnout formát souborového systému podle originálu, zkontrolovat velikost, způsob podpisu a ověřování bootu. Vyzkoušet obnovu. Univerzální flashovací skript není bezpečný a záměrně není součástí projektu.
6. Až po testu bootu, dotyku, displeje, hodinek, nabíjení a opakovaného návratu vytvořit vydání ROM pro konkrétní model/build. Zachovat originální firmware jako možnost obnovy.

## Další krok: záloha originálních oddílů
Uživatel hlásí odemčený bootloader; výstup fastboot zatím nebyl nezávisle zkontrolován. V normálně spuštěném Androidu použij `adb shell id`. Pokud je výsledek `uid=0(root)`, spusť `python tools/backup_a1612.py --adb platform-tools/adb.exe` z kořene repozitáře. Nástroj ověřuje přesný build, architekturu, root, mapu a velikosti oddílů, čte pouze boot/recovery/system do počítače a zapisuje SHA-256. Nezálohuje uživatelská data, neflashuje a obnova není ověřena. Pokud root chybí, stáhni kandidátní stock archiv uvedený výše; nespouštěj jeho instalační skripty. Zálohy nepublikovat. Nástroj dosud nebyl spuštěn na skutečném zařízení.

## Akceptační zkoušky (dosud neprovedené)
- Ciferník po startu; rozkliknutí menu, návrat tlačítkem; čas po probuzení a změně zóny.
- Čitelnost chatových bublin, rozložení klávesnice na skutečné ploše, české znaky a emoji podle fontu.
- Odpověď jen na správný individuální kontakt s aktivní notifikací; chybějící akce a odpojení nesmí vypadat jako úspěch. Změna kontaktu, znovupřipojení, restart obou zařízení.
- Hudba: aktivní MediaSession, předchozí/další, play/pause; chybějící přehrávač.
- Doplňkové APK: pouze kompatibilní Android aplikace bez nepodporovaných nativních knihoven; instalátor nemusí být přítomný.
- Spotřeba: porovnat s původním firmware během 24 hodin s ciferníkem, chatem a hudbou. Měřit, neodhadovat výdrž. Bluetooth RFCOMM je ve verzi 0.4 ve zdrojovém kódu, ale jeho funkčnost na hodinkách není ověřena. Zkus spojení po vypnutí/zapnutí Bluetooth, odepření oprávnění, odpojení a opětovném připojení. BLE není implementováno.
- Zabezpečení: ověřit identifikaci WhatsApp kontaktu, včetně stejnojmenných kontaktů/skupin; lokální historie obsahuje soukromá data; zkontrolovat její odstranění a síťový protokol. Není určen pro veřejnou Wi-Fi.
