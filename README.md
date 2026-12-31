# MyHome TV 0.1.5

Samostatný český launcher pro LG webOS TV, zejména LG 60UP80003LR (webOS 6.6.0-21, ARMv7).
Nejde o přepis LG Home, firmware ani Home Helperu. Balíček je webová aplikace bez nativních binárek (Architecture: all), bez rootu, bez externího serveru a bez internetových knihoven. Home Assistant je volitelný.

**Stav:** testovací vydání 0.1.5. Verze 0.1.3 (soukromá sestava s ikonami) a opravené ruční párování 0.1.2 byly ověřeny na cílové TV; nové funkce se musí ověřit na zařízení. Stav aplikací a volání HA jsou otestovány simulací; fyzická TV, skutečný HA, kompatibilita IPK s konkrétním firmwarem a skutečné ovládání Magic Remote se musí ověřit na zařízení. Nepředpokládejte, že jsou nainstalovány všechny streamovací služby.

## Rychlá instalace

1. V běžícím Developer Mode otevřete webOS Dev Manager na PC.
2. Vyberte televizi a nainstalujte `cz.macikm.myhometv_0.1.5_all.ipk` (Install / lokální soubor). Aplikaci otevřete ze seznamu aplikací.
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

## Nové v 0.1.5

- Dlaždice mají název vlevo nahoře, doplňující údaj pod ním a aktuální hodnotu vpravo dole bez zalamování. Stav HA je v Nastavení → Home Assistant, nikoli v záhlaví.
- Osm karet na Domů je nezávislých na až 100 kartách Domácnosti, seskupených podle pole Místnost. Bez nastavených místností se použijí původní karty.
- Typ 3D tiskárna kombinuje senzor průběhu v procentech, volitelný stav tisku, čas a napájení. Při vypnutém napájení nezobrazuje staré procento. Tato dlaždice je pouze informační.
- Přehled místo Kalendáře: volitelné dva senzory odpadu a události vybraných kalendářů na 14 dní.
- Profil domácnosti: soukromá sestava může obsahovat `app/local-profile.js` s kartami, místnostmi, kamerami, kalendáři a senzory odpadu. Nastavení → Entity → Použít připravený profil domácnosti aplikaci potvrdí a uloží. Předtím ukončete PC konfigurátor, aby jeho starý snímek nepřepsal profil. Existující připojení, token, aplikace, ikony, počasí a TV entita zůstanou beze změny. Tlačítko Vrátit předchozí profil vrátí poslední původní výběr. Ve veřejném projektu je jen prázdná šablona.
- PIN z TV má čtyři číslice; ruční režim stále osm. Ukládání nebo přechod na Domů již neukončuje relaci. Ukončení celé aplikace nebo uspání webOS může komunikaci přerušit.

## PC konfigurátor 0.1.5 (Windows / Linux / macOS)

Rozbalte konfigurátor, spusťte `tools/start-configurator.bat` ve Windows nebo `python3 tools/setup.py`. Pro vzdálené spuštění a SSAP inventář nainstalujte volitelnou knihovnu:

```sh
python -m pip install -r tools/requirements.txt
```

1. V místním prohlížeči zadejte IPv4 adresu TV a vyberte Připojit k TV. Volitelně lze adresu uložit do LocalStorage prohlížeče.
2. Pokud LG vyžádá povolení vzdáleného ovládání, potvrďte ho. MyHome TV dostane parametry spuštění a zobrazí čtyřmístný PIN. Kód zadejte na PC. Kód generuje TV a ověřuje jej lokálně; konfiguraci odešle až po správném kódu. Nezadávejte kód nikomu jinému.
3. Pokud SSAP launch nebo předání parametrů firmware nepovolí, klikněte na Odpojit / nový kód, rozbalte Ruční připojení a v TV Nastavení → Počítač zadejte zobrazenou adresu PC a kód. Podporován je přesný Origin 6.6 `file://cz.macikm.myhometv-webos`.
4. Nastavte aplikace, URL HA a případně token. Odešlete konfiguraci; potvrzení skutečného uložení přijde z TV. Editor zůstane otevřený a můžete ukládat opakovaně.
5. Jakmile TV hlásí HA připojeno, klikněte na Načíst entity z Home Assistantu. TV aktualizuje seznam přes existující autentizované WebSocket spojení. Na PC se token z TV nikdy nepřenáší. Tlačítka Vybrat nabízejí hledání podle názvu i ID a filtr domény, současně lze ID psát ručně. Seznam je omezen na 2500 entit; výběr na prvních 250 výsledků dle filtru.
6. Relace zůstává aktivní při přechodu mezi obrazovkami MyHome TV. Odpojte se tlačítkem na TV nebo PC. Relace vyprší po 30 minutách od párování, posledního odeslání konfigurace nebo požadavku na entity; samotné automatické dotazy ji neprodlužují. Ukončete konfigurátor Ctrl+C.

Párování z PC využívá SSAP přes WSS a lokální samopodepsaný certifikát televize bez ověření proti veřejné CA. Čtyřmístný PIN v obráceném režimu platí 5 minut a dovoluje nejvýše 3 chybné pokusy; následná relace používá samostatný náhodný 192bitový klíč a je vázána na IP. Ruční režim používá původní osmimístný kód s desetiminutovou platností. PC UI je přístupné pouze z loopbacku. Konfigurace a nové tokeny jsou v RAM; existující token se neposílá z TV ani při potvrzení uložení. HTTP přenos není šifrovaný, používejte pouze důvěryhodnou lokální síť; citlivý token lze zadat přímo na TV. Žádné změny HA ani Home Helperu nejsou potřeba. Funkce vzdáleného spuštění a vzhled PC editoru ještě vyžadují praktické ověření na cílové TV.

## Opravy pro LG webOS 6 (0.1.2)

Na LG 60UP80003LR bylo ověřeno, že shell v Developer Mode má přístup k seznamu a ikonám Home Helperu, zatímco běžná webová aplikace je odmítána. Ikona Oneplay má pouze cca 5 kB, takže velikost nebyla příčinou.

**Doporučený import ikon přes Dev Manager** (bez rootu, bez PC konfigurátoru):

1. Nainstalujte IPK 0.1.2.
2. V terminálu webOS Dev Manageru spusťte:
   ```sh
   sh /media/developer/apps/usr/palm/applications/cz.macikm.myhometv/import-icons.sh
   ```
   Pokud zápis do adresáře není povolen, zkopírujte skript do /tmp a spusťte jej odtud. Vzniklý /tmp/local-icons.js lze přes Dev Manager stáhnout a soukromě přidat do app/ před sestavením.
3. Skript přečte seznam a skutečné bitmapové ikony z Home Helper Settings, nic neodesílá po síti, nemění Home Helper ani HA. V adresáři MyHome TV atomicky vytvoří pouze local-icons.js. Výchozí cache nesmí být zaměňována za skutečné globální nastavení aplikace.
4. MyHome TV úplně ukončete a znovu spusťte (pouhé Home může vyvolat relaunch bez načtení nových souborů). Aplikace načte místní soubor a uloží ikony do LocalStorage. Pokud skript vypíše odmítnutí oprávnění k zápisu, pošlete chybové hlášení; na konkrétním firmware jsme právo zápisu do adresáře zatím neověřili. Nevyžaduje se root.

Kompatibilní ruční režim používá jednoduchý text/plain JSON požadavek přes XMLHttpRequest, záložní Fetch, server povoluje na TV API jen známé původy webOS včetně přesného ID MyHome TV, a párovací požadavky jsou opakovatelné ze stejné TV. Při chybě televize zobrazí HTTP status nebo síť/CORS diagnostiku. Konzole PC zobrazí metodu, cestu, HTTP status a Origin bez kódu či tokenu. Před testem ukončete starý PC konfigurátor 0.1.1 a spusťte nový; jinak nové TV požadavky text/plain odmítne. Po přenosu konfigurace TV potvrzuje skutečné uložení.

## Ikony a seznam aplikací

Nastavení → Aplikace → Načíst aplikace z TV bez místního importu nejprve zkouší číst inventář již existujícího Home Helper Settings 1.2.2 přes jeho Luna službu. Pokud to firmware umožní, načte i originální bitmapové ikony z cache helperu. Není-li služba přístupná mezi balíčky nebo pokud seznam ještě není připravený, zkouší se původní Luna API. Na webOS 6 může být přístup odmítnut u obou metod. Použijte pak SSAP přes konfigurátor na PC; při první registraci se musí povolit Network / LG Connect Apps a potvrdit dialog na TV. Ikony jsou uloženy do omezené lokální cache (PNG/JPEG/WebP, celkem maximálně cca 1,8 MB dat); neplatné a chybějící ikony mají textovou náhradu. Firmware může odmítnout přístup k některým ikonám. Ve veřejných zdrojích nejsou žádné předem zabalené ikony streamovacích služeb. Soukromá sestava pro vlastní TV může obsahovat vlastní export local-icons.js; při aktualizaci se uložené ikony zachovávají.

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
