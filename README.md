# MyHome TV 0.1.2

Samostatný český launcher pro LG webOS TV, zejména LG 60UP80003LR (webOS 6.6.0-21, ARMv7).
Nejde o přepis LG Home, firmware ani Home Helperu. Balíček je webová aplikace bez nativních binárek (Architecture: all), bez rootu, bez externího serveru a bez internetových knihoven. Home Assistant je volitelný.

**Stav:** testovací vydání 0.1.2. Verze 0.1.0 a 0.1.1 byly spuštěny na cílové TV; nové funkce se musí ověřit na zařízení. Stav aplikací a volání HA jsou otestovány simulací; fyzická TV, skutečný HA, kompatibilita IPK s konkrétním firmwarem a skutečné ovládání Magic Remote se musí ověřit na zařízení. Nepředpokládejte, že jsou nainstalovány všechny streamovací služby.

## Rychlá instalace

1. V běžícím Developer Mode otevřete webOS Dev Manager na PC.
2. Vyberte televizi a nainstalujte `cz.macikm.myhometv_0.1.2_all.ipk` (Install / lokální soubor). Aplikaci otevřete ze seznamu aplikací.
3. Nejdříve ověřte šipky, OK, návrat, kurzor, MyTuya a Atari 800 v Dalších aplikacích. Ověřte YouTube, Disney+ a Vstupy.
4. V Nastavení → Aplikace zvolte Načíst aplikace z TV. Když skutečně vrátí seznam, doplní jednoznačně nalezené ID u prázdných hlavních dlaždic. Tlačítko Ověřit App ID použije oficiální getAppLoadStatus bez spouštění aplikací.
5. Na webOS 6 může být přístup k seznamu aplikací odmítnut. V **Home Helper Settings** se pod názvy aplikací zobrazují jejich App ID. Zapište je do MyHome TV. V 0.1.1 je všech pět ID předvyplněno podle skutečné TV; všechny lze opravit. Prázdné původní položky se doplní při aktualizaci, vlastní ID se zachovají. Nastavení umožňuje také import JSON seznamu `[{"name":"Oneplay","id":"SKUTECNE.ID"}]` nebo objektu s `apps` / `launchPoints`. Používejte informace z vlastní TV, nikoli příklad doslovně.
6. Zvolte Uložit. Hlavních služeb lze mít nejvýše pět. Pořadí lze měnit tlačítky Výš / Níž, Další aplikace mají vlastní seznam. Odstranění položky neodinstaluje aplikaci z televize.
7. Až po ověření spouštění přejděte do již funkčního **Home Helper Settings** a jako cíl tlačítka Home nastavte MyHome TV (`cz.macikm.myhometv`). Není nutné přeinstalovat Home Helper. V případě potíží použijte jeho popsaný nouzový návrat (rychlý trojitý Home) nebo jej zastavte v Settings a zvolte původní LG Home. MyHome TV se samo nepokouší přemapovat systémové tlačítko. Developer Mode ponechte aktivní. Vypršení jeho relace může odstranit sideloadované aplikace.

Známé App ID:
- MyTuya: `com.mytuya.dashboard`
- Atari 800: `cz.macikm.atariwebos`
- Oneplay: `voyo.cz`
- YouTube: `youtube.leanback.v4`
- SkyShowtime: `com.skyshowtime.tv`
- ČT iVysílání: `ivysilani.tvapp.cz`
- Disney+: `com.disney.disneyplus-prod`
- HDMI 1-3: `com.webos.app.hdmi1` až `com.webos.app.hdmi3` (ověřit)

## Konfigurace z počítače (nové v 0.1.1)

Na PC rozbalte zdrojový ZIP nebo stáhněte repozitář. Není zapotřebí Node.js ani LG SDK. Python 3.9+ stačí pro přenos konfigurace (pro SSAP je potřeba volitelná knihovna websockets).

1. V PowerShellu otevřete složku projektu a spusťte:
   ```powershell
   py tools/setup.py
   ```
   Na Linuxu/macOS: `python3 tools/setup.py`. Případně otevřete v prohlížeči http://127.0.0.1:8765. Pokud Windows Firewall zobrazí dotaz, dovolte přístup pouze pro privátní domácí síť. Není třeba otevírat port na routeru.
2. V TV otevřete Nastavení → Počítač. Zadejte IP adresu **počítače** včetně portu 8765 a osmimístný kód z webové stránky. Pokud je automaticky zobrazená adresa nesprávná (VPN, více rozhraní), použijte IPv4 domácího síťového adaptéru. TV i PC musí být na stejné dostupné LAN.
3. Zvolte Připojit a čekat. V prohlížeči se zobrazí stávající nastavení z TV bez HA tokenu a dostupné entity (je-li HA již připojen). Změňte seznam aplikací, domácnost, HA, kamery nebo kalendář.
4. Volitelně v sekci Aplikace a ikony zadejte IP **televize** a klikněte Načíst aplikace a ikony. Pro tento krok nainstalujte:
   ```powershell
   py -m pip install "websockets>=12"
   ```
   Na TV potvrďte párování síťového ovladače LG. Čte se pouze seznam aplikací a ikon, žádné ovládací příkazy. Ikony vrácené jen jako chráněné lokální cesty může PC cesta nedokázat načíst; v tom případě zůstane textová dlaždice. Není nutné mít HA připojen.
5. Odeslat konfiguraci do TV. TV ji převezme a uloží. PC nyní potvrzuje uložení až po potvrzení ze strany TV. Pokud potvrzení nedorazí, ověřte stav přímo na TV. Pokud jste právě zadávali první token HA, po připojení HA vytvořte nový přenos, aby se v prohlížeči nabídly dostupné entity.
6. Ukončete server Ctrl+C nebo zavřením konzole. Nový kód vyvolá novou relaci.

Server přijímá konfiguraci pouze na loopback rozhraní PC v místním prohlížeči. Přenos do TV má náhodný osmimístný kód, desetiminutovou platnost, limit 8 chybných pokusů a je vázán na IP spárované TV. Konfigurace a nový token jsou jen v RAM a nepíší se do souboru. Existující token se z TV do PC nikdy neposílá; prázdné pole jej ponechá. Volbou Odpojit HA se odstraní token i URL. Přenos přes HTTP je **nešifrovaný**, proto výhradně v důvěryhodné lokální síti; jinak token zadejte přímo na TV. SSAP používá lokální samopodepsaný certifikát TV bez ověření proti veřejné CA, nepřipojuje se na veřejné adresy. Klíč párování se neukládá. Po použití konfigurátor vypněte.

## Opravy pro LG webOS 6 (0.1.2)

Na LG 60UP80003LR bylo ověřeno, že shell v Developer Mode má přístup k seznamu a ikonám Home Helperu, zatímco běžná webová aplikace je odmítána. Ikona Oneplay má pouze cca 5 kB, takže velikost nebyla příčinou.

**Doporučený import ikon přes Dev Manager** (bez rootu, bez PC konfigurátoru):

1. Nainstalujte IPK 0.1.2.
2. V terminálu webOS Dev Manageru spusťte:
   ```sh
   sh /media/developer/apps/usr/palm/applications/cz.macikm.myhometv/import-icons.sh
   ```
3. Skript přečte seznam a skutečné bitmapové ikony z Home Helper Settings, nic neodesílá po síti, nemění Home Helper ani HA. V adresáři MyHome TV atomicky vytvoří pouze local-icons.js. Výchozí cache nesmí být zaměňována za skutečné globální nastavení aplikace.
4. MyHome TV úplně ukončete a znovu spusťte (pouhé Home může vyvolat relaunch bez načtení nových souborů). Aplikace načte místní soubor a uloží ikony do LocalStorage. Pokud skript vypíše odmítnutí oprávnění k zápisu, pošlete chybové hlášení; na konkrétním firmware jsme právo zápisu do adresáře zatím neověřili. Nevyžaduje se root.

PC konfigurátor 0.1.2 používá jednoduchý text/plain JSON požadavek přes XMLHttpRequest, záložní Fetch, server povoluje výhradně původ null / file:// na TV API, a párovací požadavky jsou opakovatelné ze stejné TV. Při chybě televize zobrazí HTTP status nebo síť/CORS diagnostiku. Konzole PC zobrazí metodu, cestu, HTTP status a Origin bez kódu či tokenu. Před testem ukončete starý PC konfigurátor 0.1.1 a spusťte nový; jinak nové TV požadavky text/plain odmítne. Po přenosu konfigurace TV potvrzuje skutečné uložení. Tento nový postup ještě vyžaduje praktický test na TV.

## Ikony a seznam aplikací

Nastavení → Aplikace → Načíst aplikace z TV bez místního importu nejprve zkouší číst inventář již existujícího Home Helper Settings 1.2.2 přes jeho Luna službu. Pokud to firmware umožní, načte i originální bitmapové ikony z cache helperu. Není-li služba přístupná mezi balíčky nebo pokud seznam ještě není připravený, zkouší se původní Luna API. Na webOS 6 může být přístup odmítnut u obou metod. Použijte pak SSAP přes konfigurátor na PC; při první registraci se musí povolit Network / LG Connect Apps a potvrdit dialog na TV. Ikony jsou uloženy do omezené lokální cache (PNG/JPEG/WebP, celkem maximálně cca 1,8 MB dat); neplatné a chybějící ikony mají textovou náhradu. Firmware může odmítnout přístup k některým ikonám. Neobsahujeme žádné předem zabalené ikony streamovacích služeb.

## Připojení Home Assistantu

1. V HA použijte samostatný neadministrátorský účet, pokud to vaše nastavení a dostupné entity dovolují. V profilu účtu vytvořte dlouhodobý přístupový token. Token nevkládejte do GitHubu, screenshotu, chatu ani do instalačního balíčku.
2. V TV otevřete Nastavení → Home Assistant. URL je základní adresa HA bez cesty, např. `https://ha.example.cz` nebo `http://192.168.1.10:8123` (číslo je příklad). Musí být dostupná přímo z TV.
3. Zadejte token do maskovaného pole, Uložit a připojit. Stav HA připojeno znamená úspěšnou WebSocket autentizaci. V případě chyby otevřete záložku Home Assistant, kde je dostupná diagnostika. Akce HA vyžadují odpovídající práva.
4. V Nastavení → Entity nastavte počasí (weather.*), venkovní teploměr (sensor.*), až 8 karet, až 4 kamery (camera.*) a kalendáře (calendar.*). Tlačítko Vybrat otevře filtrovatelný seznam s názvy a ID všech dostupných entit; ID lze také napsat přímo.
5. Při duplicitních zařízeních vyberte Tuya Local, u převedených Zigbee zařízení nové entity Zigbee2MQTT. Launcher nerozhoduje podle názvu entity automaticky. V IPK nejsou žádné skutečné entity ani token, žádná změna HA nebyla provedena.
6. Uložte, vraťte se na Domů.

### Karty
- Teplota: sensor s jednotkou nebo climate, kde se ukazuje aktuální a cílová teplota. Kliknutím na climate lze změnit cílovou teplotu s potvrzovacím tlačítkem, pokud má jednu nastavitelnou cílovou hodnotu.
- Vypínač: light, switch, fan, input_boolean. Tlačítko podle aktuálního stavu posílá turn_on/turn_off. Pokud HA není online nebo je entita nedostupná, příkaz se neposílá.
- Stav: informace o zařízení (např. tepelné čerpadlo, Bambu P1S nebo procenta tisku podle vybrané entity).
- Scéna / skript: scene nebo script, spouští turn_on. Používejte běžné domácí scény.
- Kamery: obnovované snímky po 12 s pouze na aktivní stránce Kamery; výběr kamery zvětší náhled. Nejde o živý stream, PTZ ani kamerový overlay.
- Kalendář: příštích 14 dní, vybrané kalendáře, ruční obnova. Svoz odpadu lze zobrazit z kalendářové entity HA. Pokud jej máte pouze jako senzor, nastavte jej jako stavovou kartu.
- Vstupy: tři HDMI, přejmenovatelné.
- Vzhled: tmavé 1920x1080 rozhraní se škálováním. Lokální ztlumení obrazu po nečinnosti je pouze vizuální překrytí, neříká televizoru, aby změnil jas panelu.

### Síť a bezpečnost

HA WebSocket (/api/websocket) pro autentizaci, stavy, změny, povely a kalendář; při nemožnosti odebírat state_changed se stav čte každých 30 s. Při přerušení se připojení zkouší obnovit s prodlužujícím se intervalem. Karty neuvádějí staré hodnoty jako aktuální, pokud HA není připojen. Multimédia a HDMI nezávisí na HA.

Pro kameru se primárně použije tokenizovaný relativní snímek z entity_picture, případně REST s Bearer tokenem. Pro kalendář se používá calendar.get_events, při chybě REST /api/calendars. Na packaged web app může REST blokovat CORS anebo může TV odmítnout certifikát. Nejprve ověřte síť a důvěryhodný certifikát; nedoporučujeme povolovat CORS pro všechny původy ani vypínat ověřování TLS. HTTP/WS používejte jen na důvěryhodné lokální síti: token se po nešifrovaném spojení přenáší v čitelné podobě. Token je uložen v LocalStorage bez šifrování, chrání jej pouze izolace aplikace a přístup k TV. Vymazat lze v Nastavení → Vzhled / systém, případně odebráním tokenu v profilu HA. Launcher není bezpečnostní hranice HA.

## Sestavení / struktura

- app/ - kompletní HTML, CSS, JS, appinfo.json a PNG ikony.
- app/core.js - validace, formátování, navigace, Luna a HA protokol.
- app/app.js - vykreslení a konfigurace.
- tools/setup.py, setup.html/js/css - dočasný konfigurátor na PC a volitelný SSAP inventář.
- tools/build.py - deterministický IPK packager, pouze standardní Python 3; vytváří appinfo i packageinfo v odpovídajících cestách. Nevytváří postinst skripty ani služby.
- tests/ - jednotkové testy, ověření balíčku a browser smoke test.

Sestavení (Windows: podle instalace může být místo python příkaz py):
```sh
python tools/build.py
node --test tests/core.test.js
python tests/package_test.py
python tests/setup_test.py
python tests/icon_import_test.py
```
Volitelně lze použít oficiální nástroj LG:
```sh
ares-package app
```
V prohlížeči lze otevřít app/index.html. Luna není mimo TV dostupná. Pro integrační test je nutné Python Playwright a jeho Chromium:
```sh
pip install playwright
python -m playwright install chromium
python tests/browser_test.py
```
Žádné síťové spojení s televizí/HA se v testech neprovádí. Prohlížečový test simuluje PalmServiceBridge a WebSocket. V prostředí přípravy chyběl spustitelný Chromium, proto nebyl tento test vykonán do konce; jednotkové, balíčkové a testy lokálního konfiguračního serveru běžely. Pro použití vlastního Chromium nastavte proměnnou CHROMIUM_PATH.

## Zdroje a kompatibilita
- LG Web Engine: https://webostv.developer.lge.com/develop/specifications/web-api-and-web-engine (webOS 6.x = Chromium 79). Nepoužíváme optional chaining, nullish coalescing, ES moduly, moderní frameworky ani externí CDN.
- LG Application Manager: https://webostv.developer.lge.com/develop/references/application-manager
- LG CLI: https://webostv.developer.lge.com/develop/tools/webos-tv-cli-dev-guide
- LG app resources: https://webostv.developer.lge.com/develop/getting-started/app-resources
- Home Helper: https://github.com/TheoGal/lg-homehelper (v1.2.2: app/app-inventory.js, settings-service/service.js)
- HA API: https://developers.home-assistant.io/docs/api/websocket a https://developers.home-assistant.io/docs/api/rest/
- HA kalendář: https://www.home-assistant.io/actions/calendar.get_events/
- Formát IPK: https://github.com/webosbrew/webos-packager-plugin/blob/master/src/ipk.ts
- Omezení seznamu aplikací: https://github.com/partridgeworks/webos-launcher

První vydání je samostatná implementace, nikoli kopie LG Home nebo fork jiné aplikace. Textové značky streamovacích služeb slouží pouze k identifikaci cílových aplikací. Neobsahuje jejich loga ani jiné proprietární grafické podklady.
