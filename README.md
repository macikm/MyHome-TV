# MyHome TV 0.1.0

Samostatný český launcher pro LG webOS TV, zejména LG 60UP80003LR (webOS 6.6.0-21, ARMv7).
Nejde o přepis LG Home, firmware ani Home Helperu. Balíček je webová aplikace bez nativních binárek (Architecture: all), bez rootu, bez externího serveru a bez internetových knihoven. Home Assistant je volitelný.

**Stav:** první testovací vydání. Stav aplikací a volání HA jsou otestovány simulací; fyzická TV, skutečný HA, kompatibilita IPK s konkrétním firmwarem a skutečné ovládání Magic Remote se musí ověřit na zařízení. Nepředpokládejte, že jsou nainstalovány všechny streamovací služby.

## Rychlá instalace

1. V běžícím Developer Mode otevřete webOS Dev Manager na PC.
2. Vyberte televizi a nainstalujte `cz.macikm.myhometv_0.1.0_all.ipk` (Install / lokální soubor). Aplikaci otevřete ze seznamu aplikací.
3. Nejdříve ověřte šipky, OK, návrat, kurzor, MyTuya a Atari 800 v Dalších aplikacích. Ověřte YouTube, Disney+ a Vstupy.
4. V Nastavení → Aplikace zvolte Načíst aplikace z TV. Když skutečně vrátí seznam, doplní jednoznačně nalezené ID u prázdných hlavních dlaždic. Tlačítko Ověřit App ID použije oficiální getAppLoadStatus bez spouštění aplikací.
5. Na webOS 6 může být přístup k seznamu aplikací odmítnut. V **Home Helper Settings** se pod názvy aplikací zobrazují jejich App ID. Zapište je do MyHome TV. Pro Oneplay, SkyShowtime a ČT iVysílání jsou ID úmyslně prázdná, neověřené identifikátory by mohly spouštět něco jiného. YouTube a Disney+ jsou předvyplněné běžné identifikátory; všechny lze opravit. Nastavení umožňuje také import JSON seznamu `[{"name":"Oneplay","id":"SKUTECNE.ID"}]` nebo objektu s `apps` / `launchPoints`. Používejte informace z vlastní TV, nikoli příklad doslovně.
6. Zvolte Uložit. Hlavních služeb lze mít nejvýše pět. Pořadí lze měnit tlačítky Výš / Níž, Další aplikace mají vlastní seznam. Odstranění položky neodinstaluje aplikaci z televize.
7. Až po ověření spouštění přejděte do již funkčního **Home Helper Settings** a jako cíl tlačítka Home nastavte MyHome TV (`cz.macikm.myhometv`). Není nutné přeinstalovat Home Helper. V případě potíží použijte jeho popsaný nouzový návrat (rychlý trojitý Home) nebo jej zastavte v Settings a zvolte původní LG Home. MyHome TV se samo nepokouší přemapovat systémové tlačítko. Developer Mode ponechte aktivní. Vypršení jeho relace může odstranit sideloadované aplikace.

Známé App ID:
- MyTuya: `com.mytuya.dashboard`
- Atari 800: `cz.macikm.atariwebos`
- YouTube: `youtube.leanback.v4` (ověřit)
- Disney+: `com.disney.disneyplus-prod` (ověřit)
- HDMI 1-3: `com.webos.app.hdmi1` až `com.webos.app.hdmi3` (ověřit)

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
- tools/build.py - deterministický IPK packager, pouze standardní Python 3; vytváří appinfo i packageinfo v odpovídajících cestách. Nevytváří postinst skripty ani služby.
- tests/ - jednotkové testy, ověření balíčku a browser smoke test.

Sestavení (Windows: podle instalace může být místo python příkaz py):
```sh
python tools/build.py
node --test tests/core.test.js
python tests/package_test.py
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
Žádné síťové spojení s televizí/HA se v testech neprovádí. Prohlížečový test simuluje PalmServiceBridge a WebSocket. V prostředí přípravy chyběl spustitelný Chromium, proto nebyl tento test vykonán do konce; jednotkové a balíčkové testy běžely. Pro použití vlastního Chromium nastavte proměnnou CHROMIUM_PATH.

## Zdroje a kompatibilita
- LG Web Engine: https://webostv.developer.lge.com/develop/specifications/web-api-and-web-engine (webOS 6.x = Chromium 79). Nepoužíváme optional chaining, nullish coalescing, ES moduly, moderní frameworky ani externí CDN.
- LG Application Manager: https://webostv.developer.lge.com/develop/references/application-manager
- LG CLI: https://webostv.developer.lge.com/develop/tools/webos-tv-cli-dev-guide
- LG app resources: https://webostv.developer.lge.com/develop/getting-started/app-resources
- Home Helper: https://github.com/TheoGal/lg-homehelper
- HA API: https://developers.home-assistant.io/docs/api/websocket a https://developers.home-assistant.io/docs/api/rest/
- HA kalendář: https://www.home-assistant.io/actions/calendar.get_events/
- Formát IPK: https://github.com/webosbrew/webos-packager-plugin/blob/master/src/ipk.ts
- Omezení seznamu aplikací: https://github.com/partridgeworks/webos-launcher

První vydání je samostatná implementace, nikoli kopie LG Home nebo fork jiné aplikace. Textové značky streamovacích služeb slouží pouze k identifikaci cílových aplikací. Neobsahuje jejich loga ani jiné proprietární grafické podklady.
