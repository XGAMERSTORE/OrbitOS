# Orbit OS 0.4 — vývojový základ vlastní ROM

Cíl: vlastní ROM s původními ovladači a službami pro kandidátní Amazfit Pace A1602/A1612 (MIPS, Android 5.x, 320×300). Vlastní český HOME launcher má jako první obrazovku ciferník a až po klepnutí menu, konverzace, klávesnici, hudbu a aplikace. **Nejde o hotový flashovatelný firmware.** Konkrétní hodinky nejsou potvrzené. Android SDK a Gradle nejsou v prostředí, kde tento ZIP vznikl; Android aplikace nebyly sestaveny ani otestovány na zařízení. CI je připravena, ale dosud neprovedena.

## Co přináší 0.4
- Bluetooth Classic RFCOMM (zabezpečená služba, společné UUID, předem spárovaná zařízení); výběr telefonu z již spárovaných zařízení. Telefon Android 12+ vyžaduje povolení BLUETOOTH_CONNECT. Přenos není ověřen na Pace; původní Bluetooth firmware může vlastní spojení omezit.
- Wi-Fi je volitelná a na telefonu výchozím nastavením vypnutá. Všechna spojení používají rámce AES-GCM s náhodným nonce, kontrolou velikosti, autentizací směru požadavku/odpovědi a 48znakovým hex klíčem. Verze 0.4 mění drátový protokol, **aktualizuj obě APK současně**. Párovací klíč nikomu neposílej.
- Omezená doba přenosu, odpojení a nový pokus o naslouchání na telefonu. Ciferník bez síťového dotazování, vykreslení po minutách; chat a hudba synchronizují po 10 s pouze v popředí. Nejde o měření spotřeby ani o always-on režim.
- Zprávy jsou zachycené notifikace a odpovědi (posledních 20), nikoliv úplný WhatsApp. Při odpovědi se ověřuje název kontaktu a konkrétní aktivní klíč oznámení, při více shodách se odmítne. Samotné jméno však není spolehlivý identifikátor osoby; nastav unikátní název a otestuj individuální chat. Odpověď jde přes RemoteInput jen při existující podporované notifikaci. Zahájení nové konverzace bez notifikace není implementováno. Předáno telefonu neznamená doručeno příjemci. Při nejistém odeslání je nutná kontrola v telefonu; stav varování je uchován i po restartu hodinek. Žádné automatické opakování odeslání.
- Ovládání aktivní MediaSession, seznam spustitelných aplikací, pokus o otevření instalátoru APK; pokud ho firmware neobsahuje, použij ADB. Aplikace musí podporovat staré Android API a MIPS nebo být bez nativních knihoven. České znaky a emoji závisí na fontu. Historie se ukládá lokálně v aplikačním úložišti, nikoliv dodatečně šifrovaná; vymazání dat obou aplikací ji odstraní. Bez auditu není systém určen pro nedůvěryhodné sítě. Nelze použít iPhone jako bridge.

## 1. Diagnostika (Windows)
Nabij hodinky a připoj datovou kolébku. Stáhni [Google Platform Tools](https://developer.android.com/tools/releases/platform-tools) a rozbal do `platform-tools` vedle `START-DIAGNOSTIKA.cmd`. Odpoj ostatní Android zařízení. Spusť `START-DIAGNOSTIKA.cmd`. Výsledný `watch-probe.txt` před sdílením zkontroluj. Diagnostika pouze čte. Pokud ADB zařízení nevidí, řeš kabel, kolébku, ovladač a povolení ladění. Bez ověření modelu, ABI, API a stock firmware neflashuj.

## 2. GitHub a build
Projekt je určen pro [XGAMERSTORE/OrbitOS](https://github.com/XGAMERSTORE/OrbitOS). Existující repozitář aktualizuj standardním Git commit/push; nevkládej osobní údaje, diagnostiku, firmware, klíče ani zprávy. GitHub Actions po úspěšném běhu nabídne artifact `orbit-os-components` s oběma APK (nikoliv ROM).

Alternativně Android Studio + JDK 17 + Android SDK 35 + Gradle 8.9; `SESTAVIT.cmd` nebo `gradle :watch:assembleDebug :phone:assembleDebug`. Ověř skutečně zelený build. Debug podpis se může lišit mezi stroji/běhy, při konfliktu není možné APK přímo aktualizovat; zálohuj potřebná data před případnou odinstalací.

## 3. Zkušební instalace (až po diagnostice)
1. Rozbal artifact; zkopíruj `watch-debug.apk` do kořene projektu. Spusť `TEST-INSTALACE.cmd`, který kontroluje předpokládaný model, ABI a API a instaluje pouze do uživatelské části. Původní launcher ani firmware nepřepisuje. Pokud systém nabídne výběr HOME, zvol pouze jednou. Návrat: `ODEBRAT-TEST.cmd` (vymaže také data Orbit Home).
2. Na telefonu nainstaluj `phone-debug.apk`, otevři Orbit Bridge, povol přístup k oznámením. Na novém Androidu může být potřeba povolit omezená nastavení u ručně instalované aplikace. Zvol unikátní název kontaktu a zapni Bluetooth oprávnění. Spáruj hodinky s telefonem prostřednictvím systémového nastavení. 
3. Na hodinkách: ciferník → menu → Nastavení → Bluetooth → vyber spárovaný telefon. Zadej 48znakový párovací klíč z telefonu (čísla a a–f jsou v klávesnici 123). Otestuj spojení. Pokud RFCOMM selže, povol Wi-Fi na telefonu, v hodinkách zadej IP telefonu a stejný klíč. Obě zařízení musí být na důvěryhodné síti; port 42871 nesmí být přesměrován na internet. Čas zařízení musí souhlasit v rozmezí dvou minut.
4. Otestuj čtení z individuálního chatu, odpověď na aktuální notifikaci, chybějící notifikaci, ztrátu spojení, přehrávání a návrat na ciferník. Pokud došlo k nejistému odeslání, zkontroluj skutečný WhatsApp před dalším pokusem. Nejde o garantované doručení.

## 4. Integrace do vlastní ROM
Po ověření výše získat přesně odpovídající stock image a ověřený postup návratu. Záloha, model, bootloader, formát oddílů a SELinux musí být ověřeny. Nástroj `python tools/prepare_rom.py --stock stock-system --apk watch/build/outputs/apk/debug/watch-debug.apk --out orbit-system --confirmed-model A1612` (jen pokud potvrzen A1612) zkopíruje rozbalený systémový strom a vloží APK do nové kopie. **Nevytváří obraz a neflashuje.** Po tomto kroku zbývá výchozí HOME integrace, zachování metadat, balení image, boot a test obnovy na konkrétní ROM. Viz `docs/ROM.md`.

## 5. Lokální testy
`python3 -m unittest discover -s tests -v`: 7 testů syntetických ROM stromů. `bash tools/test-layout.sh`: 26 kontrol geometrie klávesnice a časování. `bash tools/test-wire.sh`: 18 kontrol kryptografických rámců, chybných klíčů, poškozených rámců, přetečení a nastavení přenosu. Všechny tyto kontroly prošly v prostředí s JDK; **nejsou testem Android aplikací, Bluetooth hardware ani skutečného bootu**. Skripty Windows zde nebyly spuštěny.

Odkazy pro další integraci: [AmazMod](https://github.com/AmazMod/AmazMod), [PACEfied](https://github.com/dmi3coder/PACEfied_AmazFit), [kernel](https://github.com/amazfitDev/platform_kernel-3.10.14), [Android RFCOMM](https://developer.android.com/develop/connectivity/bluetooth/connect-bluetooth-devices). Cizí firmware není v ZIP přibalen.
