# Orbit OS — brány před instalací ROM

Cílové zařízení: zatím pouze kandidát Amazfit Pace A1602/A1612 (MIPS, Android 5.1, 320×300). Nejde o nezávisle potvrzené údaje konkrétního kusu.

1. Nabít a použít datovou kolébku. `START-DIAGNOSTIKA.cmd` pouze čte. Ověřit model, API, ABI, verzi systému, bootloader, HOME a oddíly. Neodemykat bootloader naslepo.
2. GitHub Actions musí skutečně úspěšně sestavit oba APK. Ověřit podpis, manifest a kompatibilitu dex. Zkusit Orbit Home do uživatelské části a odinstalaci. Zkontrolovat, zda fyzické tlačítko, uspání, probuzení a originální launcher fungují.
3. Získat přesně odpovídající stock firmware a nezávisle ověřený postup návratu; ověřit původ a SHA-256. Zálohovat dostupná data a neprovádět flash bez ověřené možnosti obnovy. Bootloader a oddíly se mohou mezi firmware lišit.
4. Teprve poté připravit pracovní systémový strom nástrojem `prepare_rom.py`. Zachovat metadata a SELinux kontexty, identitu a podpis aplikací, původní systémové služby a ovladače. Integraci výchozího HOME řešit podle skutečného firmwaru. Nástroj strom pouze kopíruje, NEvytváří obraz.
5. Před vytvořením obrazu rozhodnout formát souborového systému podle originálu, zkontrolovat velikost, způsob podpisu a ověřování bootu. Vyzkoušet obnovu. Univerzální flashovací skript není bezpečný a záměrně není součástí projektu.
6. Až po testu bootu, dotyku, displeje, hodinek, nabíjení a opakovaného návratu vytvořit vydání ROM pro konkrétní model/build. Zachovat originální firmware jako možnost obnovy.

## Akceptační zkoušky (dosud neprovedené)
- Ciferník po startu; rozkliknutí menu, návrat tlačítkem; čas po probuzení a změně zóny.
- Čitelnost chatových bublin, rozložení klávesnice na skutečné ploše, české znaky a emoji podle fontu.
- Odpověď jen na správný individuální kontakt s aktivní notifikací; chybějící akce a odpojení nesmí vypadat jako úspěch. Změna kontaktu, znovupřipojení, restart obou zařízení.
- Hudba: aktivní MediaSession, předchozí/další, play/pause; chybějící přehrávač.
- Doplňkové APK: pouze kompatibilní Android aplikace bez nepodporovaných nativních knihoven; instalátor nemusí být přítomný.
- Spotřeba: porovnat s původním firmware během 24 hodin s ciferníkem, chatem a hudbou. Měřit, neodhadovat výdrž. Bluetooth RFCOMM je ve verzi 0.4 ve zdrojovém kódu, ale jeho funkčnost na hodinkách není ověřena. Zkus spojení po vypnutí/zapnutí Bluetooth, odepření oprávnění, odpojení a opětovném připojení. BLE není implementováno.
- Zabezpečení: ověřit identifikaci WhatsApp kontaktu, včetně stejnojmenných kontaktů/skupin; lokální historie obsahuje soukromá data; zkontrolovat její odstranění a síťový protokol. Není určen pro veřejnou Wi-Fi.
