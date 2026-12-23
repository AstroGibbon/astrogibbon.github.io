#!/usr/bin/env python3
"""Builds the website in six languages: index.html (English) and cs/, de/, es/, fr/, pl/index.html.

Edit the texts below and the layout in template.html, then run:  python3 build.py
Each text is plain HTML; {gh}, {changes}, {issues} and {beta} are replaced by the GitHub links.
"""
import html
import json
import os
import re

SITE = "https://astrogibbon.github.io/"
REPO = "https://github.com/AstroGibbon363/panostitch"
# The version the download buttons, the manual and the changelog links point to
# (main may lag behind). The newest stable release stays on the releases page.
TAG = "v0.5.0-beta1"
# The test version the "New in v0.5" section and the FAQ point to.
BETA = "v0.5.0-beta1"
# True until the beta's release page exists: link the list of releases instead.
BETA_LIST = False
# True once the beta is out: the News section announces it.
NEWS_BETA = True

LANGS = ["en", "cs", "de", "es", "fr", "pl"]
NAMES = {"en": "English", "cs": "Česky", "de": "Deutsch", "es": "Español", "fr": "Français", "pl": "Polski"}
LOCALE = {"en": "en_GB", "cs": "cs_CZ", "de": "de_DE", "es": "es_ES", "fr": "fr_FR", "pl": "pl_PL"}

T = {}

T["en"] = dict(
    title="PanoStitch: Milky Way panoramas, star stacking and timelapses",
    meta_desc="A free, open-source program for Windows, macOS and Linux: stitch Milky Way panoramas up to the zenith, stack stars, finish the image and make timelapses, in one window.",
    og_desc="Milky Way panoramas, star stacking, post-processing and timelapses in one free program for Windows, macOS and Linux.",
    nav_label="Sections", lang_label="Language",
    nav_tools="What it does", nav_download="Download", nav_manual="Manual",
    h1="Milky Way panoramas, star stacking and timelapses in one program",
    lead="Everything for landscape astrophotography in one free, open-source program, for Windows, macOS and Linux. Easy to understand: when something goes wrong, it shows you what happened and lets you fix it.",
    btn_download="Download", btn_see="See what it does",
    dl_note="Latest version for Windows, macOS (Apple Silicon and Intel) and Linux.",
    hero_alt="All-sky night panorama in the tunnel view: the Milky Way in the middle, trees around the horizon and the meadow at the edge",
    hero_cap="120 frames near Konice, Czech Republic, stitched from the horizon to the zenith.",
    tools_h2="What it does",
    tools_intro="Panorama, star stacking, post-processing and timelapse, each in its own tab. A switch picks <strong>☀ Day photos</strong> for ordinary landscape photos or <strong>★ Night sky</strong> for the full set of night-sky tools, so you only see what you need.",
    pano_alt="The Panorama tab: an all-sky night panorama in the tunnel view, with the projection, compose and stretch controls",
    pano_tag="Panorama", pano_h3="Stitch photos into a panorama",
    pano_p="Joins overlapping photos into a panorama or mosaic, from day landscapes to Milky Way panoramas up to the zenith. Reads JPEG, TIFF, PNG, camera RAW, FITS and XISF.",
    stack_alt="The Star stacking tab: a stacked Milky Way, the input groups on the left and the post-processing on the right",
    stack_tag="Star stacking", stack_h3="Stack the sky, keep the landscape sharp",
    stack_p="Aligns and stacks star images, or makes star trails. Darks, flats and bias are supported, and the sky and the landscape are handled separately.",
    post_alt="The Post-processing tab: turn and crop, white balance and light sliders, the image and the save options",
    post_tag="Post-processing", post_h3="Finish the image",
    post_p="Crop, stretch, white balance, curves, colour and noise for a panorama, a stack or any photo, then save at the size you need.",
    first_alt="The welcome window: language and the choice between day photos and the night sky",
    first_tag="First start", first_h3="Day photos or the night sky",
    first_p="Pick your language and what you shoot. Day photos shows the tools for landscapes; Night sky adds everything for the stars. You can switch any time.",
    tl_tag="Timelapse", tl_h3="Turn a sequence into a video",
    tl_alt="The Timelapse tab: 48 all-sky fisheye frames, the list of frames and the look on the left, the deflicker and video settings on the right",
    tl_p="Makes a video from a series of frames, with deflicker against flickering light and a gentle camera move. MP4 and WebM need ffmpeg; animated GIF and numbered images work without it. The light and colour can be adjusted for the whole frame, or for the sky and the foreground separately.",
    fact1_b="Free and open source", fact1_s="GPL-3.0, no account, no ads",
    fact2_s="One small program, nothing to install",
    fact3_b="Six languages", fact3_s="English, Czech, German, Spanish, French, Polish",
    fact4_b="Your photos stay yours", fact4_s="It never connects to the internet",
    why_h2="Why it exists",
    why_quote="One free, open-source program for all of landscape astrophotography, on every platform. Easy to understand, it lets you fix the problem and explains what happens behind the scenes.",
    why_p=[
        "I started with astrophotography in 2021. Microsoft Image Composite Editor and Sequator were lovely: when they worked, everything was simple. When they didn't, there was nothing to adjust. They are black boxes.",
        "Hugin and PTGui didn't replace them for me either. Spending hours stitching a night panorama by hand is not what I want to do after a night out.",
        "PanoStitch is the program I wanted instead: panoramas, stacking, finishing and timelapses together, with the settings in plain sight and a manual that explains each step. It is free and open source, so anyone can see how it works and nobody can lock it behind a subscription, and it runs the same on Windows, macOS and Linux.",
    ],
    dl_h2="Download and first start",
    dl_intro="Unzip the download and start the program; there's nothing to install. The downloads are not signed yet, so your system will warn you the first time. Here is how to get past that.",
    win=[
        "Unzip, then double-click <code>panostitch.exe</code>.",
        "If <strong>“Windows protected your PC”</strong> appears, click <strong>More info</strong> and then <strong>Run anyway</strong>.",
        "On Windows 11 with <strong>Smart App Control</strong> switched on, unsigned programs are blocked with no way past it. Signed downloads are being worked on.",
    ],
    mac=[
        "Unzip and open <code>PanoStitch.app</code>. It runs on Apple Silicon and Intel Macs.",
        "The first time, macOS refuses to open it. Open <strong>System Settings → Privacy &amp; Security</strong> and click <strong>Open Anyway</strong>. On macOS 14 and older, right-click the app and choose <strong>Open</strong>.",
        "Or run <code>xattr -dr com.apple.quarantine</code> on the unzipped folder in Terminal.",
    ],
    linux=[
        "Unzip and run <code>panostitch</code> (if needed, <code>chmod +x panostitch</code> first).",
        "File dialogs use zenity, kdialog or yad if one is installed; without them, type paths into the path box.",
        "Camera RAW files are read by the built-in decoder; no extra packages are needed.",
    ],
    btn_all="All downloads",
    manual_h2="Manual",
    manual_p="The whole manual is inside the program, too: <strong>F1</strong> opens the chapter for the tab you are in. It covers each step, the projections, tips for good night panoramas, RAW and FITS files, and troubleshooting.",
    help_h2="Questions, bugs, ideas",
    help_p=[
        "Open an issue on <a href=\"{issues}\">GitHub</a>. A sample of the photos that went wrong helps a lot.",
        "What changed in each version is in the <a href=\"{changes}\">changelog</a>. The source code and how to build it are on <a href=\"{gh}\">GitHub</a>.",
    ],
    privacy_h3="Privacy",
    privacy_p="PanoStitch never connects to the internet: no accounts, no tracking, nothing is sent anywhere. This website uses no cookies and no analytics. It is hosted by GitHub Pages, and the download button asks GitHub for the latest version.",
    foot="PanoStitch is free software under the GNU GPL, version 3 or later.",
    nav_faq='FAQ', faq_h2='Frequently asked questions',
    faq_intro='Click a question for the answer. The answers are for v0.5 (now in the <a href="{beta}">beta</a>); its manual has them too, in chapter 17, and the <a href="{wiki}">wiki</a> has a few more.',
    faq=[
        ['Is it free? Does it send my photos anywhere?',
         'It is free and open source (GNU GPL 3 or later): no account, no ads, no subscription. It never connects to the internet; your photos stay on your computer.'],
        ['Is it only for astrophotography? Is it hard to use?',
         'No, and no. In <strong>☀ Day</strong> mode it is a panorama program for everyday photos: landscapes, cities, interiors, panoramas shot by hand or with a phone (the <strong>handheld / phone / indoors</strong> preset), maps and documents photographed in parts, and day timelapses; the night-sky tools are hidden. With <strong>Simple</strong> on, only the controls most photos need stay in view: add the photos, click <strong>▶ Run all steps</strong>, save. A welcome window and a short tour of each tab (<strong>Tour ▾</strong>) show the way at the start.'],
        ['Windows or macOS warns me when I start it.',
         'The downloads are not signed yet (signing certificates cost money). The warning is about the missing signature, not about anything found in the program. How to start it anyway: <a href="#download">Starting the program</a>.'],
        ['Where is the Star stacking tab (or plate solving, FITS)?',
         'In <strong>☀ Day</strong> mode the tools for the night sky are hidden. Click <strong>★ Night</strong> at the top right. Hiding changes no setting.'],
        ['My result looks black, grey or flat.',
         'Night photos and astronomy frames are <em>linear</em>: the light as measured, which looks dark until it is stretched. Click <strong>Auto stretch</strong> (in the Panorama tab also <strong>Auto exposure</strong>). A file saved as <strong>Linear (for processing)</strong> (FITS, XISF, TIFF) looks dark in ordinary viewers; that is normal, it is meant for further processing. For a picture to look at, save <strong>Stretched (for viewing)</strong>, or JPEG / PNG. <strong>View</strong> → <strong>As saved</strong> shows what the file will hold; see Saving.'],
        ['Some photos stay UNLINKED.',
         'Check that each really overlaps a neighbour (by a third or more). Photos taken by hand or with a phone: choose the <strong>handheld / phone / indoors</strong> preset and <strong>Match</strong> again. Frames with only sky need the RAW files and <strong>all pairs</strong>: they are then matched by their stars. Ground close to the camera shifts between shots (parallax) and may not match at all. Two photos that do not match: <strong>✚ Control points…</strong> (Matching) lets you click the same point in both. More in Troubleshooting; as a last resort, switch on <strong>show unlinked images</strong> and place them with <strong>Ctrl+drag</strong>.'],
        ['My stack shows little coloured streaks or dots.',
         'Hot pixels of the sensor: aligning the frames on the stars smears each one into a short red, green or blue dash. Best: take dark frames (the same exposure, ISO and temperature, with the lens cap on) and add them. Without darks, <strong>Take out hot pixels</strong> (Star stacking, under the light frames) takes them out.'],
        ['It is slow, or runs out of memory.',
         'Turn on <strong>half size</strong> (Panorama: <strong>Advanced</strong> in the left column; Star stacking: <strong>Half size</strong>) before loading: 4× faster, a quarter of the memory. In the Panorama tab RAW files are read again at full size for saving. When saving needs more memory than is free, the message says which <strong>Output size</strong> fits.'],
        ["My camera's RAW files are not read, or come out turned.",
         'Try another converter in <strong>RAW via</strong>; for a camera the built-in decoder does not know, install LibRaw and choose <strong>libraw</strong>. Photos turned the wrong way (shot straight up, mixed orientation tags): <strong>Ignore EXIF orientation</strong>. See RAW files.'],
        ['Which format should I save?',
         'To share or print: JPEG (small) or 16-bit TIFF (best quality). To go on processing in the Post-processing tab, Siril or PixInsight: FITS or XISF, <strong>Linear (for processing)</strong>. See Saving.'],
        ['Can I use it without the window?',
         'Yes: <code>panocli</code> does what the tabs do from a terminal (<code>panocli --help</code>), and <code>panocli run</code> runs a project saved in the window again, e.g. on other photos. See Use without the window.'],
    ],
    nav_new='New', new_h2='New in v0.5',
    new_intro='v0.5 is being tested now: the download buttons give the <a href="{beta}">v0.5.0-beta1 test version</a>; please report what goes wrong on <a href="{issues}">GitHub</a>. The last stable version, v0.4.7, is still on the <a href="{releases}">releases page</a>.',
    new=[
        ['A simpler window',
         '<strong>☀ Day / ★ Night</strong> at the top right: Day hides the tools for the night sky. Rarely needed settings wait under <strong>Advanced ▸</strong>, and a welcome window and a short tour of each tab help at the start.'],
        ['Red night',
         'Everything on screen in red on black, the pictures too, so your eyes stay used to the dark when you work outside at night. Also 8 accent colours, and a choice of colours for the marks (the horizon line, the stars, the grid).'],
        ['Satellite trails and hot pixels',
         'In a panorama, <strong>Find trails</strong> finds the trails of satellites, aircraft and meteors and paints them over with the sky beside them, or takes the place from another photo with the real stars. Hot pixels are taken out, in panoramas and in stacks without darks.'],
        ['Sky grid with constellations',
         'Over the panorama: the RA / Dec grid, an altitude / azimuth grid with the compass, the constellation lines, names and borders, and the names of bright stars and deep-sky objects.'],
        ['New tools for finishing',
         '<strong>Texture</strong>, <strong>Clarity</strong> and <strong>Dehaze</strong>; a sky / foreground mask that works like a layer mask, with three more masks of your own; a mode for circular fisheyes.'],
        ['An even panorama',
         "Exposure and white balance of each photo before stitching (<strong>Pre-edit photos</strong>), and <strong>Even out</strong> evens a day panorama's brightness and colour by itself after matching. A smaller panorama is less noisy, too."],
        ['Filters and narrowband',
         'For mono cameras: lights through L, R, G, B, Hα, OIII and SII are stacked filter by filter and combined in the SHO, HOO, LRGB and other palettes.'],
        ['Faster, and from a terminal',
         'Star stacking and saving a panorama are about twice as fast, and a loaded panorama takes a third less memory. <code>panocli</code> does what each tab does without the window.'],
    ],
    btn_nightly='Nightly build', nightly_p='Nightly builds are made from the newest code after every change that passes the tests: the newest features and fixes first, but nobody has tried them by hand yet. For everyday use, take the stable release.',
    js=dict(dl="Download {v} for {os}", dlv="Download {v}",
            note="Stable release · {mb} MB zip · <a href=\"{url}\">other systems and what's new</a>",
            note_beta="Test version (beta) · {mb} MB zip · <a href=\"{url}\">other systems and what's new</a>",
            nightly="Nightly build for {os}", nightly_note="Nightly build: newest code, built {date}; less tested · <a href=\"{url}\">all systems</a>"),
)

T["cs"] = dict(
    title="PanoStitch: panoramata Mléčné dráhy, skládání hvězd a timelapse",
    meta_desc="Program zdarma a s otevřeným kódem pro Windows, macOS a Linux: panoramata Mléčné dráhy až po zenit, skládání hvězd, dodatečné úpravy a timelapse v jednom okně.",
    og_desc="Panoramata Mléčné dráhy, skládání hvězd, dodatečné úpravy a timelapse v jednom programu zdarma pro Windows, macOS a Linux.",
    nav_label="Části stránky", lang_label="Jazyk",
    nav_tools="Co umí", nav_download="Stáhnout", nav_manual="Návod",
    h1="Panoramata Mléčné dráhy, skládání hvězd a timelapse v jednom programu",
    lead="Vše pro krajinářskou astrofotografii v jednom programu, zdarma a open source, pro Windows, macOS i Linux. Snadno pochopitelný: když se něco pokazí, ukáže vám, co se stalo, a nechá vás to opravit.",
    btn_download="Stáhnout", btn_see="Co umí",
    dl_note="Nejnovější verze pro Windows, macOS (Apple Silicon i Intel) a Linux.",
    hero_alt="Celooblohové noční panorama v tunelovém zobrazení: uprostřed Mléčná dráha, kolem obzoru stromy a na okraji louka",
    hero_cap="120 snímků u Konice, poskládaných od obzoru až po zenit.",
    tools_h2="Co umí",
    tools_intro="Skládání panoramat, skládání hvězd, dodatečné úpravy a timelapse, každé na vlastní kartě. Přepínačem zvolíte <strong>☀ Denní fotky</strong> pro běžné fotky krajiny, nebo <strong>★ Noční obloha</strong> pro všechny nástroje na noční oblohu, takže vidíte jen to, co potřebujete.",
    pano_alt="Karta Skládání panoramat: celooblohové noční panorama v tunelovém zobrazení s ovládáním projekce, kompozice a roztažení",
    pano_tag="Skládání panoramat", pano_h3="Spojte fotky do panoramatu",
    pano_p="Spojí překrývající se fotky do panoramatu nebo mozaiky, od denní krajiny po panoramata Mléčné dráhy až k zenitu. Čte JPEG, TIFF, PNG, RAW z fotoaparátu, FITS a XISF.",
    stack_alt="Karta Skládání hvězd: složená Mléčná dráha, vlevo skupiny vstupních snímků, vpravo dodatečné úpravy",
    stack_tag="Skládání hvězd", stack_h3="Složte oblohu, krajina zůstane ostrá",
    stack_p="Zarovná a složí snímky hvězd, nebo z nich udělá star trails. Podporuje darky, flaty a biasy a oblohu a krajinu zpracuje zvlášť.",
    post_alt="Karta Dodatečné úpravy: otočení a ořez, posuvníky vyvážení bílé a světla, obrázek a volby ukládání",
    post_tag="Dodatečné úpravy", post_h3="Dokončete snímek",
    post_p="Ořez, roztažení, vyvážení bílé, křivky, barvy a šum pro panorama, složený snímek nebo jakoukoli fotku. Pak ho uložíte ve velikosti, jakou potřebujete.",
    first_alt="Uvítací okno: jazyk a volba mezi denními fotkami a noční oblohou",
    first_tag="První spuštění", first_h3="Denní fotky, nebo noční obloha",
    first_p="Vyberte jazyk a to, co fotíte. Denní fotky ukážou nástroje na krajinu, Noční obloha přidá vše pro hvězdy. Přepnout můžete kdykoli.",
    tl_tag="Timelapse", tl_h3="Video ze série snímků",
    tl_alt="Karta Timelapse: 48 celooblohových snímků rybím okem, vlevo seznam snímků a vzhled, vpravo deflicker a nastavení videa",
    tl_p="Vytvoří video ze série snímků, s odstraněním blikání světla (deflicker) a jemným pohybem kamery. MP4 a WebM potřebují ffmpeg; animovaný GIF a číslované obrázky fungují i bez něj. Světlo a barvy upravíte pro celý snímek, nebo zvlášť pro oblohu a popředí.",
    fact1_b="Zdarma a open source", fact1_s="GPL-3.0, bez účtu, bez reklam",
    fact2_s="Jeden malý program, nic se neinstaluje",
    fact3_b="Šest jazyků", fact3_s="Angličtina, čeština, němčina, španělština, francouzština, polština",
    fact4_b="Vaše fotky zůstanou u vás", fact4_s="Nikdy se nepřipojuje k internetu",
    why_h2="Proč vznikl",
    why_quote="Jeden svobodný program zdarma pro celou krajinářskou astrofotografii, na všech systémech. Snadno pochopitelný, nechá vás problém opravit a vysvětlí, co se děje v pozadí.",
    why_p=[
        "S astrofotografií jsem začal v roce 2021. Microsoft Image Composite Editor a Sequator byly skvělé: když fungovaly, bylo všechno jednoduché. Když ne, nedalo se nic nastavit. Jsou to černé skříňky.",
        "Hugin ani PTGui mi je nenahradily. Trávit hodiny ručním skládáním nočního panoramatu není to, co chci dělat po noci venku.",
        "PanoStitch je program, který jsem chtěl místo nich: panoramata, skládání, úpravy a timelapse pohromadě, s nastavením na očích a s návodem, který vysvětlí každý krok. Je svobodný a zdarma, takže každý vidí, jak funguje, a nikdo ho nezavře za předplatné. A běží stejně na Windows, macOS i Linuxu.",
    ],
    dl_h2="Stažení a první spuštění",
    dl_intro="Stažený soubor rozbalte a program spusťte; nic se neinstaluje. Soubory zatím nejsou podepsané, takže vás systém poprvé varuje. Tady je, jak se přes to dostat.",
    win=[
        "Rozbalte a dvakrát klikněte na <code>panostitch.exe</code>.",
        "Když se objeví <strong>„Systém Windows ochránil váš počítač“</strong>, klikněte na <strong>Další informace</strong> a pak na <strong>Přesto spustit</strong>.",
        "Ve Windows 11 se zapnutým <strong>Inteligentním řízením aplikací</strong> (Smart App Control) se nepodepsané programy zablokují a nedá se to obejít. Na podepsaných verzích se pracuje.",
    ],
    mac=[
        "Rozbalte a otevřete <code>PanoStitch.app</code>. Běží na Macích s Apple Silicon i Intel.",
        "Poprvé ho macOS odmítne otevřít. Otevřete <strong>Nastavení systému → Soukromí a zabezpečení</strong> a klikněte na <strong>Přesto otevřít</strong>. V macOS 14 a starších klikněte na aplikaci pravým tlačítkem a zvolte <strong>Otevřít</strong>.",
        "Nebo v Terminálu spusťte <code>xattr -dr com.apple.quarantine</code> na rozbalenou složku.",
    ],
    linux=[
        "Rozbalte a spusťte <code>panostitch</code> (je-li třeba, nejdřív <code>chmod +x panostitch</code>).",
        "Dialogy pro výběr souborů používají zenity, kdialog nebo yad, pokud je některý nainstalovaný; bez nich napište cestu do pole pro cestu.",
        "RAW soubory čte vestavěný dekodér; další balíčky nejsou potřeba.",
    ],
    btn_all="Všechny soubory ke stažení",
    manual_h2="Návod",
    manual_p="Celý návod je i v programu: <strong>F1</strong> otevře kapitolu karty, na které právě jste. Vysvětluje každý krok, projekce, tipy pro dobrá noční panoramata, soubory RAW a FITS a řešení problémů.",
    help_h2="Dotazy, chyby, nápady",
    help_p=[
        "Založte issue na <a href=\"{issues}\">GitHubu</a>. Hodně pomůže pár fotek, se kterými to nefungovalo.",
        "Co se v každé verzi změnilo, je v <a href=\"{changes}\">seznamu změn</a> (anglicky). Zdrojový kód a postup sestavení najdete na <a href=\"{gh}\">GitHubu</a>.",
    ],
    privacy_h3="Soukromí",
    privacy_p="PanoStitch se nikdy nepřipojuje k internetu: žádné účty, žádné sledování, nic se nikam neposílá. Tento web nepoužívá cookies ani analytiku. Hostuje ho GitHub Pages a tlačítko pro stažení se GitHubu ptá na nejnovější verzi.",
    foot="PanoStitch je svobodný software pod licencí GNU GPL verze 3 nebo novější.",
    nav_faq='Otázky', faq_h2='Časté otázky',
    faq_intro='Odpověď se ukáže po kliknutí na otázku. Odpovědi platí pro verzi 0.5 (teď v <a href="{beta}">betaverzi</a>); jsou i v jejím návodu, v kapitole 17, a s několika dalšími na <a href="{wiki}">wiki</a> (anglicky).',
    faq=[
        ['Je zdarma? Posílá moje fotky někam?',
         'Je zdarma a s otevřeným kódem (GNU GPL 3 nebo novější): bez účtu, bez reklam, bez předplatného. Nikdy se nepřipojuje k internetu; fotky zůstávají ve vašem počítači.'],
        ['Je jen pro astrofotografii? Je těžké ho ovládat?',
         'Ne a ne. V režimu <strong>☀ Den</strong> je to program na panoramata z běžných fotek: krajiny, města, interiéry, panoramata focená z ruky nebo mobilem (předvolba <strong>z ruky / mobil / interiér</strong>), mapy a dokumenty nafocené po částech a denní timelapse; nástroje pro noční oblohu jsou skryté. Se zapnutým režimem <strong>Jednoduchý</strong> zůstanou vidět jen ovládací prvky, které většina fotek potřebuje: přidejte fotky, klikněte na <strong>▶ Spustit všechny kroky</strong> a uložte. Na začátku ukáže cestu uvítací okno a krátký průvodce každou kartou (<strong>Průvodce ▾</strong>).'],
        ['Windows nebo macOS při spuštění varuje.',
         'Stažené soubory zatím nejsou podepsané (podpisové certifikáty stojí peníze). Varování se týká chybějícího podpisu, ne něčeho nalezeného v programu. Jak ho přesto spustit: <a href="#download">Spuštění programu</a>.'],
        ['Kde je karta Skládání hvězd (nebo určení polohy na obloze, FITS)?',
         'V režimu <strong>☀ Den</strong> jsou nástroje pro noční oblohu skryté. Klikněte vpravo nahoře na <strong>★ Noc</strong>. Skrytí nemění žádné nastavení.'],
        ['Výsledek je černý, šedý nebo mdlý.',
         'Noční fotky a astronomické snímky jsou <em>lineární</em>: světlo tak, jak bylo naměřeno, a dokud se neroztáhne, vypadá tmavě. Klikněte na <strong>Automatické roztažení</strong> (v kartě Panorama také <strong>Automatická expozice</strong>). Soubor uložený jako <strong>Lineární (ke zpracování)</strong> (FITS, XISF, TIFF) vypadá v běžných prohlížečích tmavě; to je v pořádku, je určený k dalšímu zpracování. Obrázek k prohlížení uložte jako <strong>Roztažené (k prohlížení)</strong> nebo JPEG / PNG. <strong>Pohled</strong> → <strong>Jak se uloží</strong> ukáže, co soubor bude obsahovat; viz Ukládání.'],
        ['Některé fotky zůstávají UNLINKED.',
         'Zkontrolujte, že se každá opravdu překrývá se sousední (o třetinu nebo víc). Fotky z ruky nebo z mobilu: zvolte předvolbu <strong>z ruky / mobil / interiér</strong> a znovu <strong>Spárovat</strong>. Snímky jen s oblohou potřebují soubory RAW a <strong>všechny páry</strong>: pak se spárují podle hvězd. Zem blízko fotoaparátu se mezi snímky posouvá (paralaxa) a spárovat se nemusí vůbec. Dvě fotky, které se nespojí: v <strong>✚ Kontrolní body…</strong> (Párování) klikněte na stejný bod v obou. Víc v Řešení problémů; jako poslední možnost zapněte <strong>ukázat nepropojené obrázky</strong> a umístěte je pomocí <strong>Ctrl+tažení</strong>.'],
        ['Ve složeném snímku jsou malé barevné čárky nebo tečky.',
         'Horké pixely snímače: zarovnání snímků podle hvězd z každého udělá krátkou červenou, zelenou nebo modrou čárku. Nejlepší je nafotit darky (stejná expozice, ISO a teplota, s krytkou na objektivu) a přidat je. Bez darků je odstraní <strong>Odstranit horké pixely</strong> (Skládání hvězd, pod světlými snímky).'],
        ['Je to pomalé, nebo dochází paměť.',
         'Před načtením zapněte <strong>poloviční velikost</strong> (Panorama: <strong>Pokročilé</strong> v levém sloupci; Skládání hvězd: <strong>Poloviční velikost</strong>): 4× rychlejší, čtvrtina paměti. V kartě Panorama se soubory RAW pro uložení načtou znovu v plné velikosti. Když uložení potřebuje víc paměti, než je volné, hlášení řekne, která <strong>Výstupní velikost</strong> se vejde.'],
        ['Soubory RAW z mého fotoaparátu se nenačtou, nebo jsou otočené.',
         'Zkuste jiný převodník v <strong>RAW přes</strong>; pro fotoaparát, který vestavěný dekodér nezná, nainstalujte LibRaw a zvolte <strong>libraw</strong>. Fotky otočené špatně (focené přímo vzhůru, smíšené značky orientace): <strong>Ignorovat orientaci z EXIF</strong>. Viz Soubory RAW.'],
        ['Do jakého formátu ukládat?',
         'Ke sdílení nebo tisku: JPEG (malý) nebo 16bitový TIFF (nejlepší kvalita). K dalšímu zpracování v kartě Dodatečné úpravy, v Sirilu nebo PixInsightu: FITS nebo XISF, <strong>Lineární (ke zpracování)</strong>. Viz Ukládání.'],
        ['Dá se používat bez okna?',
         'Ano: <code>panocli</code> dělá z terminálu to, co karty (<code>panocli --help</code>), a <code>panocli run</code> znovu spustí projekt uložený v okně, třeba na jiných fotkách. Viz Použití bez okna.'],
    ],
    nav_new='Novinky', new_h2='Novinky ve verzi 0.5',
    new_intro='Verze 0.5 se právě testuje: tlačítka ke stažení nabízejí <a href="{beta}">testovací verzi v0.5.0-beta1</a>; co nefunguje, nahlaste prosím na <a href="{issues}">GitHubu</a>. Poslední stabilní verze v0.4.7 je dál na <a href="{releases}">stránce vydání</a>.',
    new=[
        ['Jednodušší okno',
         '<strong>☀ Den / ★ Noc</strong> vpravo nahoře: Den skryje nástroje pro noční oblohu. Málokdy potřebná nastavení čekají pod <strong>Pokročilé ▸</strong> a na začátku pomůže uvítací okno a krátká prohlídka každé karty.'],
        ['Červená noc',
         'Vše na obrazovce červeně na černé, i obrázky, aby si oči při práci venku v noci zachovaly přivyknutí na tmu. K tomu 8 barev zvýraznění a volba barev značek (čára obzoru, hvězdy, mřížka).'],
        ['Stopy satelitů a horké pixely',
         'V panoramatu <strong>Najít stopy</strong> najde stopy satelitů, letadel a meteorů a zakreslí je oblohou vedle nich, nebo to místo vezme z jiné fotky se skutečnými hvězdami. Horké pixely zmizí v panoramatech i ve stacích bez darků.'],
        ['Mřížka oblohy se souhvězdími',
         'Nad panoramatem: mřížka RA / Dec, mřížka výšky a azimutu s kompasem, obrazce, názvy a hranice souhvězdí a názvy jasných hvězd a objektů vzdáleného vesmíru.'],
        ['Nové nástroje na úpravy',
         '<strong>Textura</strong>, <strong>Čistota</strong> a <strong>Odstranit opar</strong>; maska oblohy a popředí, která funguje jako maska vrstvy, a k ní tři další vlastní masky; režim pro kruhové rybí oko.'],
        ['Vyrovnané panorama',
         'Expozice a vyvážení bílé každé fotky před skládáním (<strong>Předúpravy fotek</strong>) a <strong>Vyrovnat</strong> po párování samo vyrovná jas a barvu denního panoramatu. Menší panorama má navíc méně šumu.'],
        ['Filtry a úzkopásmové snímky',
         'Pro monochromatické kamery: snímky přes L, R, G, B, Hα, OIII a SII se složí filtr po filtru a spojí v paletách SHO, HOO, LRGB a dalších.'],
        ['Rychlejší a i z terminálu',
         'Skládání hvězd a ukládání panoramatu jsou zhruba dvakrát rychlejší a načtené panorama zabere o třetinu méně paměti. <code>panocli</code> umí bez okna to, co každá karta.'],
    ],
    btn_nightly='Noční verze', nightly_p='Noční verze vzniká z nejnovějšího kódu po každé změně, která projde testy: novinky a opravy jsou v ní hned, ale ještě je nikdo nevyzkoušel ručně. Na běžnou práci si stáhněte stabilní verzi.',
    js=dict(dl="Stáhnout {v} pro {os}", dlv="Stáhnout {v}",
            note="Stabilní verze · ZIP, {mb} MB · <a href=\"{url}\">další systémy a novinky</a>",
            note_beta="Testovací verze (beta) · ZIP, {mb} MB · <a href=\"{url}\">další systémy a novinky</a>",
            nightly="Noční verze pro {os}", nightly_note="Noční verze: nejnovější kód, sestavená {date}; méně vyzkoušená · <a href=\"{url}\">všechny systémy</a>"),
)

T["de"] = dict(
    title="PanoStitch: Milchstraßen-Panoramen, Sterne stacken und Zeitraffer",
    meta_desc="Ein kostenloses Open-Source-Programm für Windows, macOS und Linux: Milchstraßen-Panoramen bis zum Zenit, Sterne stacken, Nachbearbeitung und Zeitraffer in einem Fenster.",
    og_desc="Milchstraßen-Panoramen, Sterne stacken, Nachbearbeitung und Zeitraffer in einem kostenlosen Programm für Windows, macOS und Linux.",
    nav_label="Abschnitte", lang_label="Sprache",
    nav_tools="Was es kann", nav_download="Download", nav_manual="Handbuch",
    h1="Milchstraßen-Panoramen, Sterne stacken und Zeitraffer in einem Programm",
    lead="Alles für die Landschafts-Astrofotografie in einem kostenlosen Open-Source-Programm, für Windows, macOS und Linux. Leicht verständlich: Wenn etwas schiefgeht, zeigt es Ihnen, was passiert ist, und lässt Sie es beheben.",
    btn_download="Herunterladen", btn_see="Was es kann",
    dl_note="Neueste Version für Windows, macOS (Apple Silicon und Intel) und Linux.",
    hero_alt="Nächtliches Panorama des ganzen Himmels in der Tunnelansicht: in der Mitte die Milchstraße, Bäume rund um den Horizont, am Rand die Wiese",
    hero_cap="120 Aufnahmen bei Konice (Tschechien), vom Horizont bis zum Zenit zusammengesetzt.",
    tools_h2="Was es kann",
    tools_intro="Panorama-Stitcher, Sterne stacken, Nachbearbeitung und Zeitraffer, jeweils in einem eigenen Tab. Ein Schalter wählt <strong>☀ Tagesfotos</strong> für gewöhnliche Landschaftsfotos oder <strong>★ Nachthimmel</strong> für alle Werkzeuge für den Nachthimmel – so sehen Sie nur, was Sie brauchen.",
    pano_alt="Der Tab Panorama-Stitcher: ein nächtliches Panorama des ganzen Himmels in der Tunnelansicht, mit den Reglern für Projektion, Komposition und Streckung",
    pano_tag="Panorama-Stitcher", pano_h3="Fotos zu einem Panorama zusammensetzen",
    pano_p="Fügt überlappende Fotos zu einem Panorama oder Mosaik zusammen, von Landschaften bei Tag bis zu Milchstraßen-Panoramen bis zum Zenit. Liest JPEG, TIFF, PNG, Kamera-RAW, FITS und XISF.",
    stack_alt="Der Tab Sterne stacken: eine gestackte Milchstraße, links die Bildgruppen, rechts die Nachbearbeitung",
    stack_tag="Sterne stacken", stack_h3="Den Himmel stacken, die Landschaft bleibt scharf",
    stack_p="Richtet Sternaufnahmen aus und stackt sie oder erzeugt Strichspuren. Darks, Flats und Bias werden unterstützt, Himmel und Landschaft werden getrennt behandelt.",
    post_alt="Der Tab Nachbearbeitung: Drehen und Zuschneiden, Regler für Weißabgleich und Licht, das Bild und die Speicheroptionen",
    post_tag="Nachbearbeitung", post_h3="Das Bild fertigstellen",
    post_p="Zuschnitt, Streckung, Weißabgleich, Kurven, Farbe und Rauschen für ein Panorama, einen Stack oder ein beliebiges Foto – danach in der gewünschten Größe speichern.",
    first_alt="Das Begrüßungsfenster: Sprache und die Wahl zwischen Tagesfotos und Nachthimmel",
    first_tag="Erster Start", first_h3="Tagesfotos oder Nachthimmel",
    first_p="Wählen Sie die Sprache und was Sie fotografieren. Tagesfotos zeigt die Werkzeuge für Landschaften, Nachthimmel fügt alles für die Sterne hinzu. Umschalten können Sie jederzeit.",
    tl_tag="Zeitraffer", tl_h3="Aus einer Bildserie wird ein Video",
    tl_alt="Der Tab Zeitraffer: 48 Fisheye-Aufnahmen des ganzen Himmels, links die Bildliste und die Bildanpassungen, rechts Deflicker und Videoeinstellungen",
    tl_p="Macht aus einer Bildserie ein Video, mit Deflicker gegen flackerndes Licht und einer sanften Kamerafahrt. MP4 und WebM brauchen ffmpeg; animierte GIFs und nummerierte Einzelbilder gehen auch ohne. Licht und Farbe lassen sich für das ganze Bild oder getrennt für Himmel und Vordergrund anpassen.",
    fact1_b="Kostenlos und Open Source", fact1_s="GPL-3.0, kein Konto, keine Werbung",
    fact2_s="Ein kleines Programm, keine Installation",
    fact3_b="Sechs Sprachen", fact3_s="Englisch, Tschechisch, Deutsch, Spanisch, Französisch, Polnisch",
    fact4_b="Ihre Fotos bleiben bei Ihnen", fact4_s="Es verbindet sich nie mit dem Internet",
    why_h2="Warum es das gibt",
    why_quote="Ein freies, kostenloses Programm für die ganze Landschafts-Astrofotografie, auf jedem System. Leicht verständlich: Man kann Probleme selbst beheben, und es erklärt, was im Hintergrund passiert.",
    why_p=[
        "Mit der Astrofotografie habe ich 2021 angefangen. Microsoft Image Composite Editor und Sequator waren großartig: Wenn sie funktionierten, war alles einfach. Wenn nicht, konnte man nichts einstellen. Es sind Blackboxen.",
        "Hugin und PTGui waren für mich auch kein Ersatz. Stundenlang ein Nachtpanorama von Hand zusammenzusetzen ist nicht das, was ich nach einer Nacht draußen machen will.",
        "PanoStitch ist das Programm, das ich stattdessen wollte: Panoramen, Stacking, Nachbearbeitung und Zeitraffer in einem, mit allen Einstellungen im Blick und einem Handbuch, das jeden Schritt erklärt. Es ist freie Software und kostenlos: Jeder kann nachsehen, wie es funktioniert, und niemand kann es hinter ein Abo sperren. Und es läuft gleich unter Windows, macOS und Linux.",
    ],
    dl_h2="Download und erster Start",
    dl_intro="Entpacken und das Programm starten – es muss nichts installiert werden. Die Downloads sind noch nicht signiert, deshalb warnt Ihr System beim ersten Start. So kommen Sie daran vorbei.",
    win=[
        "Entpacken, dann <code>panostitch.exe</code> doppelklicken.",
        "Erscheint <strong>„Der Computer wurde durch Windows geschützt“</strong>, klicken Sie auf <strong>Weitere Informationen</strong> und dann auf <strong>Trotzdem ausführen</strong>.",
        "Unter Windows 11 mit eingeschalteter <strong>intelligenter App-Steuerung</strong> (Smart App Control) werden unsignierte Programme blockiert, ohne dass man daran vorbeikommt. An signierten Downloads wird gearbeitet.",
    ],
    mac=[
        "Entpacken und <code>PanoStitch.app</code> öffnen. Läuft auf Macs mit Apple Silicon und Intel.",
        "Beim ersten Mal verweigert macOS das Öffnen. Öffnen Sie <strong>Systemeinstellungen → Datenschutz &amp; Sicherheit</strong> und klicken Sie auf <strong>Dennoch öffnen</strong>. Unter macOS 14 und älter: Rechtsklick auf die App und <strong>Öffnen</strong> wählen.",
        "Oder im Terminal <code>xattr -dr com.apple.quarantine</code> auf den entpackten Ordner ausführen.",
    ],
    linux=[
        "Entpacken und <code>panostitch</code> starten (falls nötig vorher <code>chmod +x panostitch</code>).",
        "Dateidialoge nutzen zenity, kdialog oder yad, falls eines davon installiert ist; ohne sie tippen Sie Pfade ins Pfadfeld.",
        "Kamera-RAW-Dateien liest der eingebaute Decoder; zusätzliche Pakete sind nicht nötig.",
    ],
    btn_all="Alle Downloads",
    manual_h2="Handbuch",
    manual_p="Das ganze Handbuch steckt auch im Programm: <strong>F1</strong> öffnet das Kapitel zum Tab, in dem Sie gerade sind. Es erklärt jeden Schritt, die Projektionen, Tipps für gute Nachtpanoramen, RAW- und FITS-Dateien und die Fehlersuche.",
    help_h2="Fragen, Fehler, Ideen",
    help_p=[
        "Eröffnen Sie ein Issue auf <a href=\"{issues}\">GitHub</a>. Ein paar der Fotos, bei denen es schiefging, helfen sehr.",
        "Was sich in jeder Version geändert hat, steht im <a href=\"{changes}\">Changelog</a> (auf Englisch). Der Quellcode und die Anleitung zum Bauen liegen auf <a href=\"{gh}\">GitHub</a>.",
    ],
    privacy_h3="Datenschutz",
    privacy_p="PanoStitch verbindet sich nie mit dem Internet: kein Konto, kein Tracking, nichts wird irgendwohin gesendet. Diese Website verwendet keine Cookies und keine Analyse-Werkzeuge. Sie wird von GitHub Pages bereitgestellt, und der Download-Knopf fragt bei GitHub nach der neuesten Version.",
    foot="PanoStitch ist freie Software unter der GNU GPL, Version 3 oder neuer.",
    nav_faq='FAQ', faq_h2='Häufige Fragen',
    faq_intro='Ein Klick auf eine Frage zeigt die Antwort. Die Antworten gelten für v0.5 (jetzt in der <a href="{beta}">Beta</a>); ihr Handbuch enthält sie auch, in Kapitel 17, und das <a href="{wiki}">Wiki</a> (auf Englisch) noch einige mehr.',
    faq=[
        ['Ist es kostenlos? Schickt es meine Fotos irgendwohin?',
         'Es ist kostenlos und quelloffen (GNU GPL 3 oder neuer): ohne Konto, ohne Werbung, ohne Abo. Es verbindet sich nie mit dem Internet; Ihre Fotos bleiben auf Ihrem Computer.'],
        ['Ist es nur für Astrofotografie? Ist es schwer zu bedienen?',
         'Nein und nein. Im Modus <strong>☀ Tag</strong> ist es ein Panoramaprogramm für alltägliche Fotos: Landschaften, Städte, Innenräume, Panoramen aus der Hand oder mit dem Handy (Vorgabe <strong>aus der Hand / Handy / innen</strong>), Karten und Dokumente in Teilen fotografiert, und Zeitraffer bei Tag; die Werkzeuge für den Nachthimmel sind ausgeblendet. Mit <strong>Einfach</strong> bleiben nur die Bedienelemente sichtbar, die die meisten Fotos brauchen: Fotos hinzufügen, <strong>▶ Alle Schritte ausführen</strong> klicken, speichern. Ein Willkommensfenster und ein kurzer Rundgang durch jeden Tab (<strong>Rundgang ▾</strong>) zeigen am Anfang den Weg.'],
        ['Windows oder macOS warnt beim Start.',
         'Die Downloads sind noch nicht signiert (Signaturzertifikate kosten Geld). Die Warnung betrifft die fehlende Signatur, nicht etwas, das im Programm gefunden wurde. Wie Sie es trotzdem starten: <a href="#download">Programm starten</a>.'],
        ['Wo ist der Tab Sterne stacken (oder die Astrometrie, FITS)?',
         'Im Modus <strong>☀ Tag</strong> sind die Werkzeuge für den Nachthimmel ausgeblendet. Klicken Sie oben rechts auf <strong>★ Nacht</strong>. Das Ausblenden ändert keine Einstellung.'],
        ['Mein Ergebnis ist schwarz, grau oder flau.',
         'Nachtfotos und Astro-Aufnahmen sind <em>linear</em>: das Licht, wie es gemessen wurde, und das sieht dunkel aus, bis es gestreckt wird. Klicken Sie auf <strong>Automatisch strecken</strong> (im Tab Panorama auch <strong>Automatische Belichtung</strong>). Eine Datei, gespeichert als <strong>Linear (zur Bearbeitung)</strong> (FITS, XISF, TIFF), sieht in gewöhnlichen Bildbetrachtern dunkel aus; das ist normal, sie ist für die Weiterbearbeitung gedacht. Für ein Bild zum Ansehen speichern Sie <strong>Gestreckt (zum Ansehen)</strong> oder JPEG / PNG. <strong>Ansicht</strong> → <strong>Wie gespeichert</strong> zeigt, was die Datei enthalten wird; siehe Speichern.'],
        ['Einige Fotos bleiben UNLINKED.',
         'Prüfen Sie, ob sich jedes wirklich mit einem Nachbarn überlappt (um ein Drittel oder mehr). Fotos aus der Hand oder vom Handy: Wählen Sie die Vorgabe <strong>aus der Hand / Handy / innen</strong> und dann erneut <strong>Zuordnen</strong>. Bilder nur mit Himmel brauchen die RAW-Dateien und <strong>alle Paare</strong>: Dann werden sie anhand ihrer Sterne zugeordnet. Boden nahe der Kamera verschiebt sich zwischen den Aufnahmen (Parallaxe) und passt womöglich gar nicht. Mehr unter Fehlerbehebung. Zwei Fotos, die nicht zusammenfinden: Unter <strong>✚ Kontrollpunkte…</strong> (Zuordnen) klicken Sie in beiden auf denselben Punkt. Als letzter Ausweg <strong>nicht verbundene Bilder zeigen</strong> einschalten und die Bilder mit <strong>Strg+Ziehen</strong> platzieren.'],
        ['Mein Stack zeigt kleine farbige Striche oder Punkte.',
         'Hotpixel des Sensors: Das Ausrichten der Bilder an den Sternen zieht jedes zu einem kurzen roten, grünen oder blauen Strich. Am besten nehmen Sie Darks auf (gleiche Belichtung, ISO und Temperatur, mit Objektivdeckel) und fügen sie hinzu. Ohne Darks entfernt sie <strong>Hotpixel entfernen</strong> (Sterne stacken, unter den Light-Bildern).'],
        ['Es ist langsam oder der Speicher reicht nicht.',
         'Schalten Sie vor dem Laden <strong>halbe Größe</strong> ein (Panorama: <strong>Erweitert</strong> in der linken Spalte; Sterne stacken: <strong>Halbe Größe</strong>): 4× schneller, ein Viertel des Speichers. Im Tab Panorama werden RAW-Dateien zum Speichern erneut in voller Größe gelesen. Braucht das Speichern mehr Speicher als frei ist, nennt die Meldung die passende <strong>Ausgabegröße</strong>.'],
        ['Die RAW-Dateien meiner Kamera werden nicht gelesen oder sind gedreht.',
         'Versuchen Sie einen anderen Konverter unter <strong>RAW über</strong>; für eine Kamera, die der eingebaute Decoder nicht kennt, installieren Sie LibRaw und wählen <strong>libraw</strong>. Falsch gedrehte Fotos (senkrecht nach oben aufgenommen, gemischte Ausrichtungs-Tags): <strong>EXIF-Ausrichtung ignorieren</strong>. Siehe RAW-Dateien.'],
        ['In welchem Format soll ich speichern?',
         'Zum Teilen oder Drucken: JPEG (klein) oder 16-Bit-TIFF (beste Qualität). Zur Weiterbearbeitung im Tab Nachbearbeitung, in Siril oder PixInsight: FITS oder XISF, <strong>Linear (zur Bearbeitung)</strong>. Siehe Speichern.'],
        ['Geht es auch ohne Fenster?',
         'Ja: <code>panocli</code> erledigt im Terminal, was die Tabs tun (<code>panocli --help</code>), und <code>panocli run</code> führt ein im Fenster gespeichertes Projekt erneut aus, etwa mit anderen Fotos. Siehe Verwendung ohne Fenster.'],
    ],
    nav_new='Neu', new_h2='Neu in v0.5',
    new_intro='v0.5 wird gerade getestet: Die Download-Buttons führen zur <a href="{beta}">Testversion v0.5.0-beta1</a>; bitte melden Sie, was schiefgeht, auf <a href="{issues}">GitHub</a>. Die letzte stabile Version, v0.4.7, gibt es weiterhin auf der <a href="{releases}">Release-Seite</a>.',
    new=[
        ['Ein einfacheres Fenster',
         '<strong>☀ Tag / ★ Nacht</strong> oben rechts: Tag blendet die Werkzeuge für den Nachthimmel aus. Selten gebrauchte Einstellungen warten unter <strong>Erweitert ▸</strong>, und ein Willkommensfenster und eine kurze Tour durch jeden Tab helfen beim Einstieg.'],
        ['Rote Nacht',
         'Alles auf dem Bildschirm in Rot auf Schwarz, auch die Bilder, damit die Augen bei der Arbeit draußen in der Nacht an die Dunkelheit gewöhnt bleiben. Dazu 8 Akzentfarben und eine Wahl der Farben für die Markierungen (Horizontlinie, Sterne, Gitter).'],
        ['Satellitenspuren und Hotpixel',
         'Im Panorama findet <strong>Spuren finden</strong> die Spuren von Satelliten, Flugzeugen und Meteoren und übermalt sie mit dem Himmel daneben, oder nimmt die Stelle aus einem anderen Foto mit den echten Sternen. Hotpixel werden entfernt, in Panoramen und in Stacks ohne Darks.'],
        ['Himmelsgitter mit Sternbildern',
         'Über dem Panorama: das RA/Dec-Gitter, ein Höhen-/Azimut-Gitter mit Kompass, die Linien, Namen und Grenzen der Sternbilder und die Namen heller Sterne und Deep-Sky-Objekte.'],
        ['Neue Werkzeuge für die Bearbeitung',
         '<strong>Struktur</strong>, <strong>Klarheit</strong> und <strong>Dunst entfernen</strong>; eine Himmel-/Vordergrund-Maske, die wie eine Ebenenmaske arbeitet, dazu drei weitere eigene Masken; ein Modus für Zirkular-Fisheyes.'],
        ['Ein gleichmäßiges Panorama',
         'Belichtung und Weißabgleich jedes Fotos vor dem Zusammenfügen (<strong>Fotos vorbearbeiten</strong>), und <strong>Angleichen</strong> gleicht Helligkeit und Farbe eines Tagespanoramas nach dem Zuordnen von selbst an. Ein kleineres Panorama rauscht außerdem weniger.'],
        ['Filter und Schmalband',
         'Für Monokameras: Lights durch L, R, G, B, Hα, OIII und SII werden Filter für Filter gestackt und in den Paletten SHO, HOO, LRGB und weiteren kombiniert.'],
        ['Schneller, und auch im Terminal',
         'Sterne stacken und ein Panorama speichern gehen etwa doppelt so schnell, und ein geladenes Panorama braucht ein Drittel weniger Speicher. <code>panocli</code> macht ohne Fenster, was jeder Tab macht.'],
    ],
    btn_nightly='Nightly-Build', nightly_p='Nightly-Builds entstehen aus dem neuesten Code nach jeder Änderung, die die Tests besteht: die neuesten Funktionen und Korrekturen zuerst, aber noch von niemandem von Hand ausprobiert. Für die tägliche Arbeit nehmen Sie die stabile Version.',
    js=dict(dl="{v} für {os} herunterladen", dlv="{v} herunterladen",
            note="Stabile Version · ZIP, {mb} MB · <a href=\"{url}\">andere Systeme und Neuigkeiten</a>",
            note_beta="Testversion (Beta) · ZIP, {mb} MB · <a href=\"{url}\">andere Systeme und Neuigkeiten</a>",
            nightly="Nightly-Build für {os}", nightly_note="Nightly-Build: neuester Code, erstellt am {date}; weniger getestet · <a href=\"{url}\">alle Systeme</a>"),
)

T["es"] = dict(
    title="PanoStitch: panorámicas de la Vía Láctea, apilado de estrellas y timelapses",
    meta_desc="Un programa gratuito y de código abierto para Windows, macOS y Linux: panorámicas de la Vía Láctea hasta el cénit, apilado de estrellas, posprocesado y timelapses en una sola ventana.",
    og_desc="Panorámicas de la Vía Láctea, apilado de estrellas, posprocesado y timelapses en un programa gratuito para Windows, macOS y Linux.",
    nav_label="Secciones", lang_label="Idioma",
    nav_tools="Qué hace", nav_download="Descargar", nav_manual="Manual",
    h1="Panorámicas de la Vía Láctea, apilado de estrellas y timelapses en un solo programa",
    lead="Todo para la astrofotografía de paisaje en un solo programa gratuito y de código abierto, para Windows, macOS y Linux. Fácil de entender: cuando algo falla, le muestra qué ha pasado y le deja arreglarlo.",
    btn_download="Descargar", btn_see="Qué hace",
    dl_note="Última versión para Windows, macOS (Apple Silicon e Intel) y Linux.",
    hero_alt="Panorámica nocturna de todo el cielo en la vista de túnel: la Vía Láctea en el centro, árboles alrededor del horizonte y el prado en el borde",
    hero_cap="120 tomas cerca de Konice (Chequia), unidas desde el horizonte hasta el cénit.",
    tools_h2="Qué hace",
    tools_intro="Unión de panorámicas, apilado de estrellas, posprocesado y timelapse, cada uno en su pestaña. Un interruptor elige <strong>☀ Fotos de día</strong> para fotos de paisaje normales o <strong>★ Cielo nocturno</strong> para todas las herramientas del cielo nocturno; así solo ve lo que necesita.",
    pano_alt="La pestaña Unión de panorámicas: una panorámica nocturna de todo el cielo en la vista de túnel, con los controles de proyección, composición y estirado",
    pano_tag="Unión de panorámicas", pano_h3="Una sus fotos en una panorámica",
    pano_p="Une fotos solapadas en una panorámica o un mosaico, desde paisajes de día hasta panorámicas de la Vía Láctea que llegan al cénit. Lee JPEG, TIFF, PNG, RAW de cámara, FITS y XISF.",
    stack_alt="La pestaña Apilado de estrellas: una Vía Láctea apilada, los grupos de tomas a la izquierda y el posprocesado a la derecha",
    stack_tag="Apilado de estrellas", stack_h3="Apile el cielo, el paisaje sigue nítido",
    stack_p="Alinea y apila tomas de estrellas, o crea trazos de estrellas (star trails). Admite darks, flats y bias, y trata el cielo y el paisaje por separado.",
    post_alt="La pestaña Posprocesado: girar y recortar, controles de balance de blancos y de luz, la imagen y las opciones de guardado",
    post_tag="Posprocesado", post_h3="Termine la imagen",
    post_p="Recorte, estirado, balance de blancos, curvas, color y ruido para una panorámica, un apilado o cualquier foto; después, guárdela al tamaño que necesite.",
    first_alt="La ventana de bienvenida: el idioma y la elección entre fotos de día y cielo nocturno",
    first_tag="Primer inicio", first_h3="Fotos de día o cielo nocturno",
    first_p="Elija el idioma y lo que fotografía. Fotos de día muestra las herramientas de paisaje; Cielo nocturno añade todo lo necesario para las estrellas. Puede cambiarlo cuando quiera.",
    tl_tag="Timelapse", tl_h3="De una secuencia a un vídeo",
    tl_alt="La pestaña Timelapse: 48 tomas de ojo de pez de todo el cielo, a la izquierda la lista de tomas y el aspecto, a la derecha el deflicker y los ajustes del vídeo",
    tl_p="Crea un vídeo a partir de una serie de tomas, con deflicker contra el parpadeo de la luz y un suave movimiento de cámara. MP4 y WebM necesitan ffmpeg; el GIF animado y las imágenes numeradas funcionan sin él. La luz y el color se ajustan para toda la imagen o por separado para el cielo y el primer plano.",
    fact1_b="Gratuito y de código abierto", fact1_s="GPL-3.0, sin cuenta, sin anuncios",
    fact2_s="Un programa pequeño, sin instalación",
    fact3_b="Seis idiomas", fact3_s="Inglés, checo, alemán, español, francés y polaco",
    fact4_b="Sus fotos se quedan con usted", fact4_s="Nunca se conecta a internet",
    why_h2="Por qué existe",
    why_quote="Un solo programa libre y gratuito para toda la astrofotografía de paisaje, en todas las plataformas. Fácil de entender, le deja arreglar el problema y explica lo que pasa entre bastidores.",
    why_p=[
        "Empecé con la astrofotografía en 2021. Microsoft Image Composite Editor y Sequator eran estupendos: cuando funcionaban, todo era sencillo. Cuando no, no había nada que ajustar. Son cajas negras.",
        "Hugin y PTGui tampoco me sirvieron para sustituirlos. Pasar horas uniendo a mano una panorámica nocturna no es lo que quiero hacer después de una noche fuera.",
        "PanoStitch es el programa que quería en su lugar: panorámicas, apilado, posprocesado y timelapses juntos, con los ajustes a la vista y un manual que explica cada paso. Es libre y gratuito, así que cualquiera puede ver cómo funciona y nadie puede encerrarlo tras una suscripción, y funciona igual en Windows, macOS y Linux.",
    ],
    dl_h2="Descarga y primer inicio",
    dl_intro="Descomprima la descarga e inicie el programa; no hay nada que instalar. Las descargas aún no están firmadas, así que su sistema le avisará la primera vez. Así puede continuar.",
    win=[
        "Descomprima y haga doble clic en <code>panostitch.exe</code>.",
        "Si aparece <strong>«Windows protegió su PC»</strong>, haga clic en <strong>Más información</strong> y luego en <strong>Ejecutar de todas formas</strong>.",
        "En Windows 11 con el <strong>Control inteligente de aplicaciones</strong> (Smart App Control) activado, los programas sin firmar se bloquean sin opción de continuar. Se está trabajando en descargas firmadas.",
    ],
    mac=[
        "Descomprima y abra <code>PanoStitch.app</code>. Funciona en Mac con Apple Silicon e Intel.",
        "La primera vez, macOS se niega a abrirla. Abra <strong>Ajustes del Sistema → Privacidad y seguridad</strong> y haga clic en <strong>Abrir igualmente</strong>. En macOS 14 y anteriores, haga clic derecho en la app y elija <strong>Abrir</strong>.",
        "O ejecute <code>xattr -dr com.apple.quarantine</code> sobre la carpeta descomprimida en Terminal.",
    ],
    linux=[
        "Descomprima y ejecute <code>panostitch</code> (si hace falta, antes <code>chmod +x panostitch</code>).",
        "Los diálogos de archivo usan zenity, kdialog o yad si hay alguno instalado; sin ellos, escriba las rutas en el cuadro de ruta.",
        "Los archivos RAW de cámara los lee el decodificador integrado; no hacen falta paquetes adicionales.",
    ],
    btn_all="Todas las descargas",
    manual_h2="Manual",
    manual_p="El manual completo también está dentro del programa: <strong>F1</strong> abre el capítulo de la pestaña en la que esté. Explica cada paso, las proyecciones, consejos para buenas panorámicas nocturnas, los archivos RAW y FITS y la solución de problemas.",
    help_h2="Preguntas, errores, ideas",
    help_p=[
        "Abra un issue en <a href=\"{issues}\">GitHub</a>. Unas cuantas de las fotos que salieron mal ayudan mucho.",
        "Los cambios de cada versión están en el <a href=\"{changes}\">registro de cambios</a> (en inglés). El código fuente y cómo compilarlo están en <a href=\"{gh}\">GitHub</a>.",
    ],
    privacy_h3="Privacidad",
    privacy_p="PanoStitch nunca se conecta a internet: sin cuentas, sin seguimiento, no se envía nada a ninguna parte. Este sitio no usa cookies ni analítica. Lo aloja GitHub Pages, y el botón de descarga consulta a GitHub cuál es la última versión.",
    foot="PanoStitch es software libre bajo la GNU GPL, versión 3 o posterior.",
    nav_faq='Preguntas', faq_h2='Preguntas frecuentes',
    faq_intro='Haga clic en una pregunta para ver la respuesta. Las respuestas son para la v0.5 (ahora en la <a href="{beta}">beta</a>); también están en su manual, en el capítulo 17, y la <a href="{wiki}">wiki</a> (en inglés) tiene algunas más.',
    faq=[
        ['¿Es gratis? ¿Envía mis fotos a algún sitio?',
         'Es gratis y de código abierto (GNU GPL 3 o posterior): sin cuenta, sin anuncios, sin suscripción. Nunca se conecta a Internet; sus fotos se quedan en su ordenador.'],
        ['¿Es solo para astrofotografía? ¿Es difícil de usar?',
         'No y no. En el modo <strong>☀ Día</strong> es un programa de panoramas para fotos de todos los días: paisajes, ciudades, interiores, panoramas hechos a mano o con el móvil (el preajuste <strong>a mano / móvil / interiores</strong>), mapas y documentos fotografiados por partes, y timelapses de día; las herramientas para el cielo nocturno quedan ocultas. Con <strong>Simple</strong> activado, solo se ven los controles que necesitan la mayoría de las fotos: añada las fotos, haga clic en <strong>▶ Ejecutar todos los pasos</strong> y guarde. Una ventana de bienvenida y un breve recorrido por cada pestaña (<strong>Recorrido ▾</strong>) le guían al principio.'],
        ['Windows o macOS avisa al iniciarlo.',
         'Las descargas aún no están firmadas (los certificados de firma cuestan dinero). El aviso se refiere a la firma que falta, no a algo encontrado en el programa. Cómo iniciarlo de todos modos: <a href="#download">Iniciar el programa</a>.'],
        ['¿Dónde está la pestaña Apilado de estrellas (o la astrometría, FITS)?',
         'En el modo <strong>☀ Día</strong> las herramientas para el cielo nocturno están ocultas. Haga clic en <strong>★ Noche</strong> arriba a la derecha. Ocultar no cambia ningún ajuste.'],
        ['Mi resultado sale negro, gris o apagado.',
         'Las fotos nocturnas y las tomas astronómicas son <em>lineales</em>: la luz tal como se midió, que se ve oscura hasta que se estira. Haga clic en <strong>Estirado automático</strong> (en la pestaña Panorama también <strong>Exposición automática</strong>). Un archivo guardado como <strong>Lineal (para procesar)</strong> (FITS, XISF, TIFF) se ve oscuro en los visores normales; es normal, está pensado para seguir procesándolo. Para una imagen que mirar, guarde <strong>Estirada (para ver)</strong>, o JPEG / PNG. <strong>Vista</strong> → <strong>Como se guarda</strong> muestra lo que contendrá el archivo; vea Guardar.'],
        ['Algunas fotos se quedan UNLINKED.',
         'Compruebe que cada una se solapa de verdad con una vecina (un tercio o más). Fotos a mano o con el móvil: elija el preajuste <strong>a mano / móvil / interiores</strong> y otra vez <strong>Emparejar</strong>. Las tomas solo de cielo necesitan los archivos RAW y <strong>todos los pares</strong>: así se emparejan por sus estrellas. El suelo cercano a la cámara se desplaza entre tomas (paralaje) y puede no emparejarse en absoluto. Dos fotos que no se unen: en <strong>✚ Puntos de control…</strong> (Emparejado) haga clic en el mismo punto de ambas. Más en Solución de problemas; como último recurso, active <strong>mostrar imágenes no enlazadas</strong> y colóquelas con <strong>Ctrl+arrastrar</strong>.'],
        ['Mi apilado muestra pequeños trazos o puntos de color.',
         'Los píxeles calientes del sensor: al alinear las tomas por las estrellas, cada uno se estira en un trazo corto rojo, verde o azul. Lo mejor: tomar darks (misma exposición, ISO y temperatura, con la tapa puesta) y añadirlos. Sin darks, <strong>Quitar los píxeles calientes</strong> (Apilado de estrellas, bajo las tomas de luz) los quita.'],
        ['Va lento o se queda sin memoria.',
         'Active <strong>RAW a medio tamaño</strong> antes de cargar (Panorama: <strong>Avanzado</strong> en la columna izquierda; Apilado de estrellas: <strong>Medio tamaño</strong>): 4× más rápido, una cuarta parte de la memoria. En la pestaña Panorama los RAW se vuelven a leer a tamaño completo para guardar. Cuando guardar necesita más memoria de la libre, el mensaje dice qué <strong>Tamaño de salida</strong> cabe.'],
        ['Los RAW de mi cámara no se leen, o salen girados.',
         'Pruebe otro conversor en <strong>RAW con</strong>; para una cámara que el decodificador integrado no conoce, instale LibRaw y elija <strong>libraw</strong>. Fotos giradas mal (tomadas hacia arriba, etiquetas de orientación mezcladas): <strong>Ignorar la orientación EXIF</strong>. Vea Archivos RAW.'],
        ['¿En qué formato guardo?',
         'Para compartir o imprimir: JPEG (pequeño) o TIFF de 16 bits (la mejor calidad). Para seguir procesando en la pestaña Posprocesado, Siril o PixInsight: FITS o XISF, <strong>Lineal (para procesar)</strong>. Vea Guardar.'],
        ['¿Se puede usar sin la ventana?',
         'Sí: <code>panocli</code> hace desde un terminal lo que hacen las pestañas (<code>panocli --help</code>), y <code>panocli run</code> vuelve a ejecutar un proyecto guardado en la ventana, por ejemplo con otras fotos. Vea Uso sin la ventana.'],
    ],
    nav_new='Novedades', new_h2='Novedades de la v0.5',
    new_intro='La v0.5 se está probando ahora: los botones de descarga llevan a la <a href="{beta}">versión de prueba v0.5.0-beta1</a>; informe de lo que falle en <a href="{issues}">GitHub</a>. La última versión estable, v0.4.7, sigue en la <a href="{releases}">página de versiones</a>.',
    new=[
        ['Una ventana más sencilla',
         '<strong>☀ Día / ★ Noche</strong> arriba a la derecha: Día oculta las herramientas para el cielo nocturno. Los ajustes que rara vez se necesitan esperan en <strong>Avanzado ▸</strong>, y una ventana de bienvenida y un breve recorrido por cada pestaña ayudan al empezar.'],
        ['Noche roja',
         'Todo en pantalla en rojo sobre negro, también las imágenes, para que la vista siga adaptada a la oscuridad al trabajar fuera de noche. Además, 8 colores de acento y la elección de los colores de las marcas (la línea del horizonte, las estrellas, la cuadrícula).'],
        ['Estelas de satélites y píxeles calientes',
         'En un panorama, <strong>Buscar estelas</strong> encuentra las estelas de satélites, aviones y meteoros y las cubre con el cielo de al lado, o toma ese lugar de otra foto con las estrellas reales. Los píxeles calientes se eliminan, en panoramas y en apilados sin darks.'],
        ['Cuadrícula celeste con constelaciones',
         'Sobre el panorama: la cuadrícula AR / Dec, una cuadrícula de altura / acimut con la brújula, las líneas, nombres y límites de las constelaciones y los nombres de estrellas brillantes y objetos de cielo profundo.'],
        ['Nuevas herramientas de revelado',
         '<strong>Textura</strong>, <strong>Claridad</strong> y <strong>Eliminar neblina</strong>; una máscara de cielo / primer plano que funciona como una máscara de capa, con tres máscaras propias más; un modo para ojos de pez circulares.'],
        ['Un panorama uniforme',
         'La exposición y el balance de blancos de cada foto antes de unir (<strong>Preedición de fotos</strong>), e <strong>Igualar</strong> iguala por sí solo el brillo y el color de un panorama de día tras emparejar. Además, un panorama más pequeño tiene menos ruido.'],
        ['Filtros y banda estrecha',
         'Para cámaras mono: las tomas con L, R, G, B, Hα, OIII y SII se apilan filtro a filtro y se combinan en las paletas SHO, HOO, LRGB y otras.'],
        ['Más rápido, y desde un terminal',
         'El apilado de estrellas y el guardado de un panorama son unas dos veces más rápidos, y un panorama cargado ocupa un tercio menos de memoria. <code>panocli</code> hace sin ventana lo que hace cada pestaña.'],
    ],
    btn_nightly='Versión nightly', nightly_p='Las versiones nightly se generan con el código más reciente tras cada cambio que pasa las pruebas: las novedades y correcciones llegan antes, pero nadie las ha probado a mano todavía. Para el uso diario, descargue la versión estable.',
    js=dict(dl="Descargar {v} para {os}", dlv="Descargar {v}",
            note="Versión estable · ZIP de {mb} MB · <a href=\"{url}\">otros sistemas y novedades</a>",
            note_beta="Versión de prueba (beta) · ZIP de {mb} MB · <a href=\"{url}\">otros sistemas y novedades</a>",
            nightly="Versión nightly para {os}", nightly_note="Versión nightly: el código más reciente, generada el {date}; menos probada · <a href=\"{url}\">todos los sistemas</a>"),
)

T["fr"] = dict(
    title="PanoStitch : panoramas de la Voie lactée, empilement d'étoiles et timelapses",
    meta_desc="Un logiciel libre et gratuit pour Windows, macOS et Linux : panoramas de la Voie lactée jusqu'au zénith, empilement d'étoiles, post-traitement et timelapses dans une seule fenêtre.",
    og_desc="Panoramas de la Voie lactée, empilement d'étoiles, post-traitement et timelapses dans un logiciel gratuit pour Windows, macOS et Linux.",
    nav_label="Sections", lang_label="Langue",
    nav_tools="Ce qu'il fait", nav_download="Télécharger", nav_manual="Manuel",
    h1="Panoramas de la Voie lactée, empilement d'étoiles et timelapses dans un seul logiciel",
    lead="Tout pour l'astrophotographie de paysage dans un seul logiciel libre et gratuit, pour Windows, macOS et Linux. Facile à comprendre : quand quelque chose ne va pas, il vous montre ce qui s'est passé et vous laisse le corriger.",
    btn_download="Télécharger", btn_see="Ce qu'il fait",
    dl_note="Dernière version pour Windows, macOS (Apple Silicon et Intel) et Linux.",
    hero_alt="Panorama nocturne du ciel entier en vue tunnel : la Voie lactée au centre, des arbres tout autour de l'horizon et le pré sur le bord",
    hero_cap="120 images près de Konice (Tchéquie), assemblées de l'horizon jusqu'au zénith.",
    tools_h2="Ce qu'il fait",
    tools_intro="Assemblage de panoramas, empilement d'étoiles, post-traitement et timelapse, chacun dans son onglet. Un sélecteur choisit <strong>☀ Photos de jour</strong> pour les photos de paysage ordinaires ou <strong>★ Ciel nocturne</strong> pour tous les outils du ciel nocturne : vous ne voyez que ce dont vous avez besoin.",
    pano_alt="L'onglet Assemblage de panoramas : un panorama nocturne du ciel entier en vue tunnel, avec les réglages de projection, de composition et d'étirement",
    pano_tag="Assemblage de panoramas", pano_h3="Assembler des photos en panorama",
    pano_p="Assemble des photos qui se chevauchent en un panorama ou une mosaïque, des paysages de jour aux panoramas de la Voie lactée jusqu'au zénith. Lit JPEG, TIFF, PNG, RAW d'appareil photo, FITS et XISF.",
    stack_alt="L'onglet Empilement d'étoiles : une Voie lactée empilée, les groupes d'images à gauche et le post-traitement à droite",
    stack_tag="Empilement d'étoiles", stack_h3="Empiler le ciel, garder le paysage net",
    stack_p="Aligne et empile des images d'étoiles, ou crée des filés d'étoiles. Prend en charge les darks, flats et offsets, et traite le ciel et le paysage séparément.",
    post_alt="L'onglet Post-traitement : rotation et recadrage, réglages de balance des blancs et de lumière, l'image et les options d'enregistrement",
    post_tag="Post-traitement", post_h3="Finaliser l'image",
    post_p="Recadrage, étirement, balance des blancs, courbes, couleur et bruit pour un panorama, un empilement ou n'importe quelle photo, puis enregistrement à la taille voulue.",
    first_alt="La fenêtre d'accueil : la langue et le choix entre photos de jour et ciel nocturne",
    first_tag="Premier démarrage", first_h3="Photos de jour ou ciel nocturne",
    first_p="Choisissez la langue et ce que vous photographiez. Photos de jour affiche les outils pour le paysage, Ciel nocturne ajoute tout ce qu'il faut pour les étoiles. Vous pouvez changer à tout moment.",
    tl_tag="Timelapse", tl_h3="D'une série d'images à une vidéo",
    tl_alt="L'onglet Timelapse : 48 images fisheye du ciel entier, à gauche la liste des images et le rendu, à droite le deflicker et les réglages vidéo",
    tl_p="Crée une vidéo à partir d'une série d'images, avec un deflicker contre le scintillement de la lumière et un léger mouvement de caméra. MP4 et WebM nécessitent ffmpeg ; le GIF animé et les images numérotées fonctionnent sans. La lumière et la couleur se règlent pour toute l'image, ou séparément pour le ciel et le premier plan.",
    fact1_b="Gratuit et libre", fact1_s="GPL-3.0, sans compte, sans publicité",
    fact2_s="Un petit logiciel, rien à installer",
    fact3_b="Six langues", fact3_s="Anglais, tchèque, allemand, espagnol, français, polonais",
    fact4_b="Vos photos restent chez vous", fact4_s="Il ne se connecte jamais à Internet",
    why_h2="Pourquoi il existe",
    why_quote="Un seul logiciel libre et gratuit pour toute l'astrophotographie de paysage, sur toutes les plateformes. Facile à comprendre, il vous laisse corriger le problème et explique ce qui se passe en coulisses.",
    why_p=[
        "J'ai commencé l'astrophotographie en 2021. Microsoft Image Composite Editor et Sequator étaient formidables : quand ils marchaient, tout était simple. Sinon, il n'y avait rien à régler. Ce sont des boîtes noires.",
        "Hugin et PTGui ne les ont pas remplacés pour moi non plus. Passer des heures à assembler un panorama nocturne à la main, ce n'est pas ce que je veux faire après une nuit dehors.",
        "PanoStitch est le logiciel que je voulais à leur place : panoramas, empilement, post-traitement et timelapses réunis, avec les réglages bien visibles et un manuel qui explique chaque étape. Il est libre et gratuit : chacun peut voir comment il fonctionne, et personne ne peut l'enfermer derrière un abonnement. Et il fonctionne de la même façon sous Windows, macOS et Linux.",
    ],
    dl_h2="Téléchargement et premier démarrage",
    dl_intro="Décompressez le téléchargement et lancez le logiciel ; il n'y a rien à installer. Les téléchargements ne sont pas encore signés, votre système vous avertira donc la première fois. Voici comment passer outre.",
    win=[
        "Décompressez, puis double-cliquez sur <code>panostitch.exe</code>.",
        "Si <strong>« Windows a protégé votre ordinateur »</strong> apparaît, cliquez sur <strong>Informations complémentaires</strong>, puis sur <strong>Exécuter quand même</strong>.",
        "Sous Windows 11 avec le <strong>Contrôle intelligent des applications</strong> (Smart App Control) activé, les logiciels non signés sont bloqués sans moyen de passer outre. Des téléchargements signés sont en préparation.",
    ],
    mac=[
        "Décompressez et ouvrez <code>PanoStitch.app</code>. Il fonctionne sur les Mac Apple Silicon et Intel.",
        "La première fois, macOS refuse de l'ouvrir. Ouvrez <strong>Réglages Système → Confidentialité et sécurité</strong> et cliquez sur <strong>Ouvrir quand même</strong>. Sous macOS 14 et antérieur, faites un clic droit sur l'app et choisissez <strong>Ouvrir</strong>.",
        "Ou lancez <code>xattr -dr com.apple.quarantine</code> sur le dossier décompressé dans le Terminal.",
    ],
    linux=[
        "Décompressez et lancez <code>panostitch</code> (si besoin, d'abord <code>chmod +x panostitch</code>).",
        "Les boîtes de dialogue de fichiers utilisent zenity, kdialog ou yad s'ils sont installés ; sinon, tapez les chemins dans le champ de chemin.",
        "Les fichiers RAW sont lus par le décodeur intégré ; aucun paquet supplémentaire n'est nécessaire.",
    ],
    btn_all="Tous les téléchargements",
    manual_h2="Manuel",
    manual_p="Le manuel complet est aussi dans le logiciel : <strong>F1</strong> ouvre le chapitre de l'onglet où vous êtes. Il explique chaque étape, les projections, des conseils pour de bons panoramas nocturnes, les fichiers RAW et FITS et le dépannage.",
    help_h2="Questions, bugs, idées",
    help_p=[
        "Ouvrez une issue sur <a href=\"{issues}\">GitHub</a>. Quelques-unes des photos qui ont posé problème aident beaucoup.",
        "Les changements de chaque version sont dans le <a href=\"{changes}\">journal des modifications</a> (en anglais). Le code source et la façon de le compiler sont sur <a href=\"{gh}\">GitHub</a>.",
    ],
    privacy_h3="Confidentialité",
    privacy_p="PanoStitch ne se connecte jamais à Internet : pas de compte, pas de pistage, rien n'est envoyé nulle part. Ce site n'utilise ni cookies ni outils de statistiques. Il est hébergé par GitHub Pages, et le bouton de téléchargement demande à GitHub la dernière version.",
    foot="PanoStitch est un logiciel libre sous licence GNU GPL, version 3 ou ultérieure.",
    nav_faq='FAQ', faq_h2='Questions fréquentes',
    faq_intro='Cliquez sur une question pour voir la réponse. Les réponses valent pour la v0.5 (pour l\'instant dans la <a href="{beta}">bêta</a>) ; elles sont aussi dans son manuel, au chapitre 17, et le <a href="{wiki}">wiki</a> (en anglais) en a quelques autres.',
    faq=[
        ['Est-ce gratuit ? Envoie-t-il mes photos quelque part ?',
         "C'est gratuit et open source (GNU GPL 3 ou ultérieure) : sans compte, sans publicité, sans abonnement. Il ne se connecte jamais à Internet ; vos photos restent sur votre ordinateur."],
        ["Est-il réservé à l'astrophotographie ? Est-il difficile à utiliser ?",
         "Non et non. En mode <strong>☀ Jour</strong>, c'est un logiciel de panoramas pour les photos de tous les jours : paysages, villes, intérieurs, panoramas pris à main levée ou au téléphone (le préréglage <strong>à main levée / téléphone / intérieur</strong>), cartes et documents photographiés par morceaux, et timelapses de jour ; les outils pour le ciel nocturne sont masqués. Avec <strong>Simple</strong> activé, seuls restent visibles les réglages dont la plupart des photos ont besoin : ajoutez les photos, cliquez sur <strong>▶ Exécuter toutes les étapes</strong>, enregistrez. Une fenêtre d'accueil et une courte visite de chaque onglet (<strong>Visite ▾</strong>) montrent le chemin au début."],
        ['Windows ou macOS affiche un avertissement au lancement.',
         'Les téléchargements ne sont pas encore signés (les certificats de signature coûtent de l\'argent). L\'avertissement concerne la signature absente, pas quelque chose trouvé dans le programme. Comment le lancer quand même : <a href="#download">Lancer le programme</a>.'],
        ["Où est l'onglet Empilement d'étoiles (ou l'astrométrie, le FITS) ?",
         'En mode <strong>☀ Jour</strong>, les outils pour le ciel nocturne sont masqués. Cliquez sur <strong>★ Nuit</strong> en haut à droite. Masquer ne change aucun réglage.'],
        ['Mon résultat est noir, gris ou terne.',
         "Les photos de nuit et les images astronomiques sont <em>linéaires</em> : la lumière telle que mesurée, qui paraît sombre tant qu'elle n'est pas étirée. Cliquez sur <strong>Étirement automatique</strong> (dans l'onglet Panorama, aussi <strong>Exposition automatique</strong>). Un fichier enregistré en <strong>Linéaire (pour traitement)</strong> (FITS, XISF, TIFF) paraît sombre dans les visionneuses ordinaires ; c'est normal, il est destiné à la suite du traitement. Pour une image à regarder, enregistrez en <strong>Étirée (pour la visualisation)</strong>, ou en JPEG / PNG. <strong>Vue</strong> → <strong>Tel qu'enregistré</strong> montre ce que contiendra le fichier ; voir Enregistrer."],
        ['Certaines photos restent UNLINKED.',
         "Vérifiez que chacune recouvre vraiment une voisine (d'un tiers ou plus). Photos prises à main levée ou au téléphone : choisissez le préréglage <strong>à main levée / téléphone / intérieur</strong> puis à nouveau <strong>Apparier</strong>. Les images ne montrant que le ciel demandent les fichiers RAW et <strong>toutes les paires</strong> : elles sont alors appariées par leurs étoiles. Le sol proche de l'appareil se décale entre les prises (parallaxe) et peut ne pas s'apparier du tout. Deux photos qui ne se relient pas : dans <strong>✚ Points de contrôle…</strong> (Appariement), cliquez sur le même point dans les deux. Plus dans Dépannage ; en dernier recours, activez <strong>montrer les images non reliées</strong> et placez-les avec <strong>Ctrl+glisser</strong>."],
        ['Mon empilement montre de petits traits ou points colorés.',
         "Les pixels chauds du capteur : aligner les images sur les étoiles étire chacun en un petit trait rouge, vert ou bleu. Le mieux : prendre des darks (même pose, ISO et température, bouchon sur l'objectif) et les ajouter. Sans darks, <strong>Retirer les pixels chauds</strong> (Empilement d'étoiles, sous les images de lumière) les retire."],
        ["C'est lent, ou la mémoire manque.",
         "Activez <strong>RAW en demi-taille</strong> avant le chargement (Panorama : <strong>Avancé</strong> dans la colonne de gauche ; Empilement d'étoiles : <strong>Demi-taille</strong>) : 4× plus rapide, un quart de la mémoire. Dans l'onglet Panorama, les RAW sont relus en pleine taille pour l'enregistrement. Quand l'enregistrement demande plus de mémoire que libre, le message indique quelle <strong>Taille de sortie</strong> convient."],
        ['Les RAW de mon appareil ne sont pas lus, ou sortent tournés.',
         "Essayez un autre convertisseur dans <strong>RAW via</strong> ; pour un appareil que le décodeur intégré ne connaît pas, installez LibRaw et choisissez <strong>libraw</strong>. Photos mal tournées (prises vers le zénith, balises d'orientation mélangées) : <strong>Ignorer l'orientation EXIF</strong>. Voir Fichiers RAW."],
        ['Dans quel format enregistrer ?',
         "Pour partager ou imprimer : JPEG (léger) ou TIFF 16 bits (meilleure qualité). Pour continuer le traitement dans l'onglet Post-traitement, Siril ou PixInsight : FITS ou XISF, <strong>Linéaire (pour traitement)</strong>. Voir Enregistrer."],
        ["Peut-on l'utiliser sans la fenêtre ?",
         "Oui : <code>panocli</code> fait depuis un terminal ce que font les onglets (<code>panocli --help</code>), et <code>panocli run</code> relance un projet enregistré dans la fenêtre, par exemple sur d'autres photos. Voir Utilisation sans la fenêtre."],
    ],
    nav_new='Nouveautés', new_h2='Nouveautés de la v0.5',
    new_intro='La v0.5 est en test : les boutons de téléchargement mènent à la <a href="{beta}">version de test v0.5.0-beta1</a> ; signalez ce qui ne va pas sur <a href="{issues}">GitHub</a>. La dernière version stable, la v0.4.7, reste disponible sur la <a href="{releases}">page des versions</a>.',
    new=[
        ['Une fenêtre plus simple',
         "<strong>☀ Jour / ★ Nuit</strong> en haut à droite : Jour masque les outils pour le ciel nocturne. Les réglages rarement utiles attendent sous <strong>Avancé ▸</strong>, et une fenêtre d'accueil et une courte visite de chaque onglet aident au début."],
        ['Nuit rouge',
         "Tout l'écran en rouge sur noir, les images aussi, pour garder les yeux habitués à l'obscurité quand on travaille dehors la nuit. Aussi 8 couleurs d'accent et le choix des couleurs des repères (la ligne d'horizon, les étoiles, la grille)."],
        ['Traces de satellites et pixels chauds',
         "Dans un panorama, <strong>Trouver les traces</strong> trouve les traces de satellites, d'avions et de météores et les recouvre avec le ciel voisin, ou prend cet endroit dans une autre photo, avec les vraies étoiles. Les pixels chauds sont retirés, dans les panoramas et dans les empilements sans darks."],
        ['Grille du ciel avec les constellations',
         'Sur le panorama : la grille AD / Déc, une grille hauteur / azimut avec la boussole, les lignes, noms et limites des constellations et les noms des étoiles brillantes et des objets du ciel profond.'],
        ['De nouveaux outils de finition',
         '<strong>Texture</strong>, <strong>Clarté</strong> et <strong>Correction du voile</strong> ; un masque ciel / premier plan qui fonctionne comme un masque de calque, avec trois masques à vous en plus ; un mode pour les fisheyes circulaires.'],
        ['Un panorama homogène',
         "L'exposition et la balance des blancs de chaque photo avant l'assemblage (<strong>Pré-retouche des photos</strong>), et <strong>Égaliser</strong> égalise tout seul la luminosité et la couleur d'un panorama de jour après l'appariement. Un panorama plus petit a aussi moins de bruit."],
        ['Filtres et bande étroite',
         "Pour les caméras mono : les poses en L, R, G, B, Hα, OIII et SII sont empilées filtre par filtre et combinées dans les palettes SHO, HOO, LRGB et d'autres."],
        ['Plus rapide, et depuis un terminal',
         "L'empilement d'étoiles et l'enregistrement d'un panorama sont environ deux fois plus rapides, et un panorama chargé prend un tiers de mémoire en moins. <code>panocli</code> fait sans fenêtre ce que fait chaque onglet."],
    ],
    btn_nightly='Version nightly', nightly_p="Les versions nightly sont construites à partir du code le plus récent après chaque modification qui passe les tests : les nouveautés et corrections arrivent d'abord là, mais personne ne les a encore essayées à la main. Pour un usage courant, prenez la version stable.",
    js=dict(dl="Télécharger {v} pour {os}", dlv="Télécharger {v}",
            note="Version stable · ZIP de {mb} Mo · <a href=\"{url}\">autres systèmes et nouveautés</a>",
            note_beta="Version de test (bêta) · ZIP de {mb} Mo · <a href=\"{url}\">autres systèmes et nouveautés</a>",
            nightly="Version nightly pour {os}", nightly_note="Version nightly : le code le plus récent, construite le {date} ; moins testée · <a href=\"{url}\">tous les systèmes</a>"),
)

T["pl"] = dict(
    title="PanoStitch: panoramy Drogi Mlecznej, stackowanie gwiazd i timelapse",
    meta_desc="Darmowy program open source dla Windows, macOS i Linuksa: panoramy Drogi Mlecznej aż po zenit, stackowanie gwiazd, obróbka i timelapse w jednym oknie.",
    og_desc="Panoramy Drogi Mlecznej, stackowanie gwiazd, obróbka i timelapse w jednym darmowym programie dla Windows, macOS i Linuksa.",
    nav_label="Sekcje", lang_label="Język",
    nav_tools="Co potrafi", nav_download="Pobierz", nav_manual="Instrukcja",
    h1="Panoramy Drogi Mlecznej, stackowanie gwiazd i timelapse w jednym programie",
    lead="Wszystko do astrofotografii krajobrazowej w jednym darmowym programie open source, dla Windows, macOS i Linuksa. Łatwy do zrozumienia: gdy coś pójdzie nie tak, pokazuje, co się stało, i pozwala to naprawić.",
    btn_download="Pobierz", btn_see="Co potrafi",
    dl_note="Najnowsza wersja dla Windows, macOS (Apple Silicon i Intel) i Linuksa.",
    hero_alt="Nocna panorama całego nieba w widoku tunelowym: Droga Mleczna pośrodku, drzewa wokół horyzontu i łąka na brzegu",
    hero_cap="120 zdjęć z okolic miejscowości Konice (Czechy), połączonych od horyzontu aż po zenit.",
    tools_h2="Co potrafi",
    tools_intro="Łączenie panoram, stackowanie gwiazd, obróbka i timelapse, każde w osobnej karcie. Przełącznik wybiera <strong>☀ Zdjęcia dzienne</strong> dla zwykłych zdjęć krajobrazu albo <strong>★ Nocne niebo</strong> dla wszystkich narzędzi do nocnego nieba, więc widzisz tylko to, czego potrzebujesz.",
    pano_alt="Karta Łączenie panoram: nocna panorama całego nieba w widoku tunelowym, z ustawieniami projekcji, kompozycji i rozciągania",
    pano_tag="Łączenie panoram", pano_h3="Połącz zdjęcia w panoramę",
    pano_p="Łączy zachodzące na siebie zdjęcia w panoramę lub mozaikę, od dziennych krajobrazów po panoramy Drogi Mlecznej aż po zenit. Czyta JPEG, TIFF, PNG, RAW z aparatu, FITS i XISF.",
    stack_alt="Karta Stackowanie gwiazd: zestackowana Droga Mleczna, grupy zdjęć po lewej i obróbka po prawej",
    stack_tag="Stackowanie gwiazd", stack_h3="Stackuj niebo, krajobraz zostaje ostry",
    stack_p="Wyrównuje i stackuje zdjęcia gwiazd albo tworzy z nich smugi gwiazd (star trails). Obsługuje darki, flaty i biasy, a niebo i krajobraz przetwarza osobno.",
    post_alt="Karta Obróbka: obrót i kadrowanie, suwaki balansu bieli i światła, obraz i opcje zapisu",
    post_tag="Obróbka", post_h3="Dokończ zdjęcie",
    post_p="Kadrowanie, rozciąganie, balans bieli, krzywe, kolor i szum dla panoramy, stacku lub dowolnego zdjęcia, a potem zapis w potrzebnym rozmiarze.",
    first_alt="Okno powitalne: język i wybór między zdjęciami dziennymi a nocnym niebem",
    first_tag="Pierwsze uruchomienie", first_h3="Zdjęcia dzienne czy nocne niebo",
    first_p="Wybierz język i to, co fotografujesz. Zdjęcia dzienne pokazują narzędzia do krajobrazu, Nocne niebo dodaje wszystko do gwiazd. Możesz to zmienić w każdej chwili.",
    tl_tag="Timelapse", tl_h3="Film z serii zdjęć",
    tl_alt="Karta Timelapse: 48 zdjęć całego nieba z rybiego oka, po lewej lista zdjęć i wygląd, po prawej deflicker i ustawienia filmu",
    tl_p="Tworzy film z serii zdjęć, z deflickerem przeciw migotaniu światła i łagodnym ruchem kamery. MP4 i WebM wymagają ffmpeg; animowany GIF i numerowane obrazy działają bez niego. Światło i kolor można ustawić dla całego kadru albo osobno dla nieba i pierwszego planu.",
    fact1_b="Darmowy i open source", fact1_s="GPL-3.0, bez konta, bez reklam",
    fact2_s="Jeden mały program, nic do instalowania",
    fact3_b="Sześć języków", fact3_s="Angielski, czeski, niemiecki, hiszpański, francuski, polski",
    fact4_b="Twoje zdjęcia zostają u ciebie", fact4_s="Nigdy nie łączy się z internetem",
    why_h2="Dlaczego powstał",
    why_quote="Jeden wolny i darmowy program do całej astrofotografii krajobrazowej, na każdą platformę. Łatwy do zrozumienia, pozwala naprawić problem i wyjaśnia, co dzieje się za kulisami.",
    why_p=[
        "Astrofotografią zacząłem się zajmować w 2021 roku. Microsoft Image Composite Editor i Sequator były świetne: gdy działały, wszystko było proste. Gdy nie, nie było czego ustawić. To czarne skrzynki.",
        "Hugin i PTGui też mi ich nie zastąpiły. Spędzanie godzin na ręcznym łączeniu nocnej panoramy to nie jest to, co chcę robić po nocy pod gwiazdami.",
        "PanoStitch to program, którego chciałem zamiast nich: panoramy, stackowanie, obróbka i timelapse razem, z ustawieniami na wierzchu i instrukcją, która wyjaśnia każdy krok. Jest wolny i darmowy, więc każdy może zobaczyć, jak działa, i nikt nie zamknie go za subskrypcją. Działa tak samo na Windows, macOS i Linuksie.",
    ],
    dl_h2="Pobieranie i pierwsze uruchomienie",
    dl_intro="Rozpakuj pobrany plik i uruchom program; nie trzeba niczego instalować. Pliki nie są jeszcze podpisane, więc system za pierwszym razem wyświetli ostrzeżenie. Oto jak je ominąć.",
    win=[
        "Rozpakuj, a potem kliknij dwukrotnie <code>panostitch.exe</code>.",
        "Jeśli pojawi się <strong>„System Windows ochronił ten komputer”</strong>, kliknij <strong>Więcej informacji</strong>, a potem <strong>Uruchom mimo to</strong>.",
        "W Windows 11 z włączoną <strong>Inteligentną kontrolą aplikacji</strong> (Smart App Control) niepodpisane programy są blokowane bez możliwości obejścia. Trwają prace nad podpisanymi wersjami.",
    ],
    mac=[
        "Rozpakuj i otwórz <code>PanoStitch.app</code>. Działa na Macach z Apple Silicon i Intel.",
        "Za pierwszym razem macOS odmówi otwarcia. Otwórz <strong>Ustawienia systemowe → Prywatność i ochrona</strong> i kliknij <strong>Otwórz mimo to</strong>. W macOS 14 i starszych kliknij aplikację prawym przyciskiem i wybierz <strong>Otwórz</strong>.",
        "Albo uruchom w Terminalu <code>xattr -dr com.apple.quarantine</code> na rozpakowanym folderze.",
    ],
    linux=[
        "Rozpakuj i uruchom <code>panostitch</code> (w razie potrzeby najpierw <code>chmod +x panostitch</code>).",
        "Okna wyboru plików używają zenity, kdialog lub yad, jeśli któryś jest zainstalowany; bez nich wpisz ścieżkę w pole ścieżki.",
        "Pliki RAW odczytuje wbudowany dekoder; dodatkowe pakiety nie są potrzebne.",
    ],
    btn_all="Wszystkie pliki do pobrania",
    manual_h2="Instrukcja",
    manual_p="Cała instrukcja jest też w programie: <strong>F1</strong> otwiera rozdział karty, w której jesteś. Wyjaśnia każdy krok, projekcje, porady dotyczące dobrych nocnych panoram, pliki RAW i FITS oraz rozwiązywanie problemów.",
    help_h2="Pytania, błędy, pomysły",
    help_p=[
        "Zgłoś problem (issue) na <a href=\"{issues}\">GitHubie</a>. Kilka zdjęć, z którymi coś poszło nie tak, bardzo pomaga.",
        "Zmiany w każdej wersji są w <a href=\"{changes}\">dzienniku zmian</a> (po angielsku). Kod źródłowy i opis kompilacji są na <a href=\"{gh}\">GitHubie</a>.",
    ],
    privacy_h3="Prywatność",
    privacy_p="PanoStitch nigdy nie łączy się z internetem: bez kont, bez śledzenia, nic nie jest nigdzie wysyłane. Ta strona nie używa plików cookie ani analityki. Hostuje ją GitHub Pages, a przycisk pobierania pyta GitHub o najnowszą wersję.",
    foot="PanoStitch to wolne oprogramowanie na licencji GNU GPL w wersji 3 lub nowszej.",
    nav_faq='Pytania', faq_h2='Częste pytania',
    faq_intro='Kliknij pytanie, by zobaczyć odpowiedź. Odpowiedzi dotyczą v0.5 (na razie w <a href="{beta}">wersji beta</a>); są też w jej podręczniku, w rozdziale 17, a kilka kolejnych na <a href="{wiki}">wiki</a> (po angielsku).',
    faq=[
        ['Czy jest darmowy? Czy wysyła gdzieś moje zdjęcia?',
         'Jest darmowy i otwarty (GNU GPL 3 lub nowsza): bez konta, bez reklam, bez subskrypcji. Nigdy nie łączy się z internetem; zdjęcia zostają na twoim komputerze.'],
        ['Czy jest tylko do astrofotografii? Czy jest trudny w obsłudze?',
         'Nie i nie. W trybie <strong>☀ Dzień</strong> to program do panoram ze zwykłych zdjęć: krajobrazy, miasta, wnętrza, panoramy robione z ręki albo telefonem (ustawienie <strong>z ręki / telefon / wnętrza</strong>), mapy i dokumenty sfotografowane po kawałku oraz dzienne timelapse’y; narzędzia do nocnego nieba są ukryte. Z włączonym trybem <strong>Prosty</strong> widać tylko te elementy, których potrzebuje większość zdjęć: dodaj zdjęcia, kliknij <strong>▶ Wykonaj wszystkie kroki</strong> i zapisz. Na początku drogę pokazują okno powitalne i krótki przewodnik po każdej karcie (<strong>Przewodnik ▾</strong>).'],
        ['Windows lub macOS ostrzega przy uruchamianiu.',
         'Pliki do pobrania nie są jeszcze podpisane (certyfikaty podpisu kosztują). Ostrzeżenie dotyczy braku podpisu, a nie czegoś znalezionego w programie. Jak mimo to go uruchomić: <a href="#download">Uruchamianie programu</a>.'],
        ['Gdzie jest karta Stackowanie gwiazd (albo astrometria, FITS)?',
         'W trybie <strong>☀ Dzień</strong> narzędzia do nocnego nieba są ukryte. Kliknij <strong>★ Noc</strong> w prawym górnym rogu. Ukrycie nie zmienia żadnego ustawienia.'],
        ['Wynik jest czarny, szary albo mdły.',
         'Zdjęcia nocne i klatki astronomiczne są <em>liniowe</em>: światło takie, jak zostało zmierzone, które wygląda ciemno, dopóki się go nie rozciągnie. Kliknij <strong>Automatyczne rozciągnięcie</strong> (w karcie Panorama także <strong>Automatyczna ekspozycja</strong>). Plik zapisany jako <strong>Liniowy (do obróbki)</strong> (FITS, XISF, TIFF) wygląda ciemno w zwykłych przeglądarkach; to normalne, jest przeznaczony do dalszej obróbki. Obraz do oglądania zapisz jako <strong>Rozciągnięty (do oglądania)</strong> albo JPEG / PNG. <strong>Widok</strong> → <strong>Jak zostanie zapisany</strong> pokazuje, co znajdzie się w pliku; zobacz Zapisywanie.'],
        ['Niektóre zdjęcia zostają UNLINKED.',
         'Sprawdź, czy każde naprawdę zachodzi na sąsiednie (o jedną trzecią lub więcej). Zdjęcia z ręki lub z telefonu: wybierz ustawienie <strong>z ręki / telefon / wnętrza</strong> i ponownie <strong>Dopasuj</strong>. Klatki z samym niebem potrzebują plików RAW i <strong>wszystkie pary</strong>: wtedy są dopasowywane po gwiazdach. Ziemia blisko aparatu przesuwa się między ujęciami (paralaksa) i może się wcale nie dopasować. Dwa zdjęcia, które się nie łączą: w <strong>✚ Punkty kontrolne…</strong> (Dopasowanie) kliknij ten sam punkt na obu. Więcej w Rozwiązywaniu problemów; w ostateczności włącz <strong>pokaż niepołączone zdjęcia</strong> i umieść je przez <strong>Ctrl+przeciągnij</strong>.'],
        ['Na stacku są małe kolorowe kreski lub kropki.',
         'Gorące piksele matrycy: wyrównanie klatek do gwiazd rozciąga każdy w krótką czerwoną, zieloną lub niebieską kreskę. Najlepiej zrób darki (ta sama ekspozycja, ISO i temperatura, z zakrytym obiektywem) i dodaj je. Bez darków usuwa je <strong>Usuń gorące piksele</strong> (Stackowanie gwiazd, pod klatkami light).'],
        ['Działa wolno albo brakuje pamięci.',
         'Przed wczytaniem włącz <strong>RAW w połowie rozmiaru</strong> (Panorama: <strong>Zaawansowane</strong> w lewej kolumnie; Stackowanie gwiazd: <strong>Połowa rozmiaru</strong>): 4× szybciej, ćwierć pamięci. W karcie Panorama pliki RAW są do zapisu wczytywane ponownie w pełnym rozmiarze. Gdy zapis potrzebuje więcej pamięci, niż jest wolnej, komunikat podaje, który <strong>Rozmiar wyniku</strong> się zmieści.'],
        ['Pliki RAW z mojego aparatu się nie wczytują albo są obrócone.',
         'Spróbuj innego konwertera w <strong>RAW przez</strong>; dla aparatu, którego wbudowany dekoder nie zna, zainstaluj LibRaw i wybierz <strong>libraw</strong>. Zdjęcia obrócone źle (robione pionowo w górę, pomieszane znaczniki orientacji): <strong>Ignoruj orientację EXIF</strong>. Zobacz Pliki RAW.'],
        ['W jakim formacie zapisać?',
         'Do udostępnienia lub druku: JPEG (mały) albo 16-bitowy TIFF (najlepsza jakość). Do dalszej obróbki w karcie Obróbka, Sirilu lub PixInsighcie: FITS albo XISF, <strong>Liniowy (do obróbki)</strong>. Zobacz Zapisywanie.'],
        ['Czy da się go używać bez okna?',
         'Tak: <code>panocli</code> robi z terminala to, co karty (<code>panocli --help</code>), a <code>panocli run</code> ponownie uruchamia projekt zapisany w oknie, np. na innych zdjęciach. Zobacz Użycie bez okna.'],
    ],
    nav_new='Nowości', new_h2='Nowości w v0.5',
    new_intro='Wersja 0.5 jest teraz testowana: przyciski pobierania prowadzą do <a href="{beta}">wersji testowej v0.5.0-beta1</a>; zgłoś, co nie działa, na <a href="{issues}">GitHubie</a>. Ostatnia stabilna wersja, v0.4.7, jest nadal na <a href="{releases}">stronie wydań</a>.',
    new=[
        ['Prostsze okno',
         '<strong>☀ Dzień / ★ Noc</strong> w prawym górnym rogu: Dzień ukrywa narzędzia do nocnego nieba. Rzadko potrzebne ustawienia czekają w <strong>Zaawansowane ▸</strong>, a na początku pomagają okno powitalne i krótka wycieczka po każdej karcie.'],
        ['Czerwona noc',
         'Wszystko na ekranie w czerwieni na czarnym tle, także obrazy, aby oczy pozostały przyzwyczajone do ciemności podczas pracy nocą na zewnątrz. Do tego 8 kolorów akcentu i wybór kolorów oznaczeń (linia horyzontu, gwiazdy, siatka).'],
        ['Ślady satelitów i gorące piksele',
         'W panoramie <strong>Znajdź ślady</strong> wyszukuje ślady satelitów, samolotów i meteorów i zamalowuje je sąsiednim niebem albo bierze to miejsce z innego zdjęcia, z prawdziwymi gwiazdami. Gorące piksele są usuwane, w panoramach i w stosach bez darków.'],
        ['Siatka nieba z gwiazdozbiorami',
         'Na panoramie: siatka RA / Dec, siatka wysokości / azymutu z kompasem, linie, nazwy i granice gwiazdozbiorów oraz nazwy jasnych gwiazd i obiektów głębokiego nieba.'],
        ['Nowe narzędzia do obróbki',
         '<strong>Tekstura</strong>, <strong>Przejrzystość</strong> i <strong>Usuń zamglenie</strong>; maska nieba i pierwszego planu działająca jak maska warstwy, do tego trzy własne maski; tryb dla okrągłych rybich oczu.'],
        ['Równa panorama',
         'Ekspozycja i balans bieli każdego zdjęcia przed łączeniem (<strong>Wstępna edycja zdjęć</strong>), a <strong>Wyrównaj</strong> samo wyrównuje jasność i kolor dziennej panoramy po dopasowaniu. Mniejsza panorama ma też mniej szumu.'],
        ['Filtry i wąskie pasmo',
         'Dla kamer mono: klatki przez L, R, G, B, Hα, OIII i SII są stackowane filtr po filtrze i łączone w paletach SHO, HOO, LRGB i innych.'],
        ['Szybciej, także z terminala',
         'Stackowanie gwiazd i zapis panoramy są mniej więcej dwa razy szybsze, a wczytana panorama zajmuje o jedną trzecią mniej pamięci. <code>panocli</code> robi bez okna to, co każda karta.'],
    ],
    btn_nightly='Wersja nightly', nightly_p='Wersje nightly powstają z najnowszego kodu po każdej zmianie, która przejdzie testy: nowości i poprawki trafiają tam najpierw, ale nikt ich jeszcze nie sprawdził ręcznie. Do codziennej pracy pobierz wersję stabilną.',
    js=dict(dl="Pobierz {v} dla {os}", dlv="Pobierz {v}",
            note="Wersja stabilna · ZIP, {mb} MB · <a href=\"{url}\">inne systemy i nowości</a>",
            note_beta="Wersja testowa (beta) · ZIP, {mb} MB · <a href=\"{url}\">inne systemy i nowości</a>",
            nightly="Wersja nightly dla {os}", nightly_note="Wersja nightly: najnowszy kod, zbudowana {date}; mniej przetestowana · <a href=\"{url}\">wszystkie systemy</a>"),
)

# On the English page only: send a first-time visitor whose browser asks for
# another of the languages to that page. A language picked in the header wins.
REDIRECT = """<script>
(function () {
  try { if (localStorage.getItem("lang")) return; } catch (e) {}
  var have = %s;
  var want = (navigator.languages || [navigator.language || ""]);
  for (var i = 0; i < want.length; i++) {
    var l = (want[i] || "").slice(0, 2).toLowerCase();
    if (l === "en") return;
    if (have.indexOf(l) !== -1) { location.replace(l + "/"); return; }
  }
})();
</script>""" % json.dumps([l for l in LANGS if l != "en"])

# News, newest first: (key, ISO date, date as written, title, text). Texts may use
# {beta}, {issues} and the other links. The "beta" item shows only with NEWS_BETA.
NEWS = {
    "en": dict(nav_news="News", news_h2="News", news=[
        ("beta", "2026-12-23", "23 December 2026", "v0.5.0-beta1: the test version of v0.5",
         'The biggest update of PanoStitch so far is ready for testing: a simpler window with Day and Night modes, plate solving and a sky grid with constellations, satellite trails and hot pixels taken out, narrowband stacking, Red night, new finishing tools and the <code>panocli</code> command line. <a href="{beta}">Download the beta</a> (marked <em>Pre-release</em>); what is new is listed <a href="#new">below</a>. The last stable version, v0.4.7, is still on the <a href="{releases}">releases page</a>. Please report anything that goes wrong on <a href="{issues}">GitHub</a>.'),
        ("site", "2026-12-16", "16 December 2026", "The website is up",
         'PanoStitch has a home of its own: what it does, screenshots, the download for your system and the manual, in six languages.'),
    ]),
    "cs": dict(nav_news="Aktuality", news_h2="Aktuality", news=[
        ("beta", "2026-12-23", "23. prosince 2026", "v0.5.0-beta1: testovací verze v0.5",
         'Největší aktualizace PanoStitche je připravená k testování: jednodušší okno s režimy Den a Noc, určení polohy na obloze a mřížka oblohy se souhvězdími, odstranění stop satelitů a horkých pixelů, skládání úzkopásmových filtrů, Červená noc, nové nástroje na úpravy a příkazová řádka <code>panocli</code>. <a href="{beta}">Stáhněte si betaverzi</a> (označenou <em>Pre-release</em>); novinky jsou vypsané <a href="#new">níže</a>. Poslední stabilní verze v0.4.7 je dál na <a href="{releases}">stránce vydání</a>. Co nefunguje, nahlaste prosím na <a href="{issues}">GitHubu</a>.'),
        ("site", "2026-12-16", "16. prosince 2026", "Web je spuštěný",
         'PanoStitch má vlastní stránky: co umí, snímky obrazovky, stažení pro váš systém a návod, v šesti jazycích.'),
    ]),
    "de": dict(nav_news="Neuigkeiten", news_h2="Neuigkeiten", news=[
        ("beta", "2026-12-23", "23. Dezember 2026", "v0.5.0-beta1: die Testversion von v0.5",
         'Das bisher größte Update von PanoStitch ist bereit zum Testen: ein einfacheres Fenster mit den Modi Tag und Nacht, Astrometrie und ein Himmelsgitter mit Sternbildern, Satellitenspuren und Hotpixel entfernt, Schmalband-Stacking, Rote Nacht, neue Werkzeuge für die Bearbeitung und die Kommandozeile <code>panocli</code>. <a href="{beta}">Laden Sie die Beta herunter</a> (als <em>Pre-release</em> markiert); die Neuerungen stehen <a href="#new">weiter unten</a>. Die letzte stabile Version, v0.4.7, gibt es weiterhin auf der <a href="{releases}">Release-Seite</a>. Bitte melden Sie alles, was schiefgeht, auf <a href="{issues}">GitHub</a>.'),
        ("site", "2026-12-16", "16. Dezember 2026", "Die Website ist online",
         'PanoStitch hat ein eigenes Zuhause: was es kann, Bildschirmfotos, der Download für Ihr System und das Handbuch, in sechs Sprachen.'),
    ]),
    "es": dict(nav_news="Noticias", news_h2="Noticias", news=[
        ("beta", "2026-12-23", "23 de diciembre de 2026", "v0.5.0-beta1: la versión de prueba de la v0.5",
         'La mayor actualización de PanoStitch hasta ahora está lista para probar: una ventana más sencilla con los modos Día y Noche, astrometría y una cuadrícula celeste con constelaciones, estelas de satélites y píxeles calientes eliminados, apilado de banda estrecha, Noche roja, nuevas herramientas de revelado y la línea de órdenes <code>panocli</code>. <a href="{beta}">Descargue la beta</a> (marcada como <em>Pre-release</em>); las novedades están <a href="#new">más abajo</a>. La última versión estable, v0.4.7, sigue en la <a href="{releases}">página de versiones</a>. Informe de lo que falle en <a href="{issues}">GitHub</a>.'),
        ("site", "2026-12-16", "16 de diciembre de 2026", "La web ya está en línea",
         'PanoStitch tiene su propia casa: lo que hace, capturas de pantalla, la descarga para su sistema y el manual, en seis idiomas.'),
    ]),
    "fr": dict(nav_news="Actualités", news_h2="Actualités", news=[
        ("beta", "2026-12-23", "23 décembre 2026", "v0.5.0-beta1 : la version de test de la v0.5",
         "La plus grande mise à jour de PanoStitch à ce jour est prête à être testée : une fenêtre plus simple avec les modes Jour et Nuit, l'astrométrie et une grille du ciel avec les constellations, les traces de satellites et les pixels chauds retirés, l'empilement en bande étroite, Nuit rouge, de nouveaux outils de finition et la ligne de commande <code>panocli</code>. <a href=\"{beta}\">Téléchargez la bêta</a> (marquée <em>Pre-release</em>) ; les nouveautés sont <a href=\"#new\">plus bas</a>. La dernière version stable, la v0.4.7, reste disponible sur la <a href=\"{releases}\">page des versions</a>. Signalez ce qui ne va pas sur <a href=\"{issues}\">GitHub</a>."),
        ("site", "2026-12-16", "16 décembre 2026", "Le site est en ligne",
         "PanoStitch a sa propre maison : ce qu'il fait, des captures d'écran, le téléchargement pour votre système et le manuel, en six langues."),
    ]),
    "pl": dict(nav_news="Aktualności", news_h2="Aktualności", news=[
        ("beta", "2026-12-23", "23 grudnia 2026", "v0.5.0-beta1: wersja testowa v0.5",
         'Największa jak dotąd aktualizacja PanoStitch jest gotowa do testów: prostsze okno z trybami Dzień i Noc, astrometria i siatka nieba z gwiazdozbiorami, usuwanie śladów satelitów i gorących pikseli, stackowanie wąskopasmowe, Czerwona noc, nowe narzędzia do obróbki i wiersz poleceń <code>panocli</code>. <a href="{beta}">Pobierz wersję beta</a> (oznaczoną <em>Pre-release</em>); nowości są opisane <a href="#new">niżej</a>. Ostatnia stabilna wersja, v0.4.7, jest nadal na <a href="{releases}">stronie wydań</a>. Zgłoś, co nie działa, na <a href="{issues}">GitHubie</a>.'),
        ("site", "2026-12-16", "16 grudnia 2026", "Strona jest już w sieci",
         'PanoStitch ma własny dom: co potrafi, zrzuty ekranu, pobieranie dla Twojego systemu i podręcznik, w sześciu językach.'),
    ]),
}
for _l, _v in NEWS.items():
    T[_l].update(_v)


def french_spaces(s):
    # French puts a no-break space before : ; ! ? and inside « ».
    s = re.sub(r" ([:;!?])(?=\s|$|<)", "\u00a0\\1", s)
    return s.replace("« ", "«\u00a0").replace(" »", "\u00a0»")


def paras(items, indent="        "):
    return "\n".join(f"{indent}<p>{p}</p>" for p in items)


def news_html(pairs, indent="        "):
    return "\n".join(f"{indent}<div class=\"new\">\n{indent}  <h3>{h}</h3>\n{indent}  <p>{p}</p>\n{indent}</div>" for h, p in pairs)


def posts_html(items, links, indent="      "):
    # Newest first; the beta's announcement only once it is out.
    out = []
    for key, iso, date, title, text in items:
        if key == "beta" and not NEWS_BETA:
            continue
        out.append(f'{indent}<article class="post">\n{indent}  <time datetime="{iso}">{date}</time>\n{indent}  <h3>{title}</h3>\n{indent}  <p>{text.format(**links)}</p>\n{indent}</article>')
    return "\n".join(out)


def faq_html(pairs, indent="      "):
    # Questions that open on a click (no script needed; find-in-page opens them too).
    return "\n".join(f"{indent}<details>\n{indent}  <summary>{q}</summary>\n{indent}  <p>{a}</p>\n{indent}</details>" for q, a in pairs)


def build(lang):
    t = dict(T[lang])
    links = dict(gh=REPO, issues=REPO + "/issues", beta=f"{REPO}/releases" if BETA_LIST else f"{REPO}/releases/tag/{BETA}", changes=f"{REPO}/blob/{TAG}/CHANGELOG.md", releases=f"{REPO}/releases", wiki=REPO + "/wiki/FAQ")
    for k, v in t.items():
        if k in ("faq", "new", "news"):
            continue  # pairs of plain HTML, no links to fill in
        if isinstance(v, list):
            t[k] = [p.format(**links) for p in v]
        elif isinstance(v, str):
            t[k] = v.format(**links) if "{" in v else v
    root = "" if lang == "en" else "../"
    page = lambda l: SITE if l == "en" else f"{SITE}{l}/"
    rel = lambda l: (root or "./") if l == "en" else f"{root}{l}/"
    lang_links = "\n".join(
        f'      <a href="{rel(l)}" hreflang="{l}" lang="{l}" title="{NAMES[l]}"'
        + (' aria-current="page"' if l == lang else "") + f">{l.upper()}</a>"
        for l in LANGS)
    manual_links = "\n".join(
        f'          <a class="btn{" here" if l == lang else ""}" href="{REPO}/blob/{TAG}/docs/manual_{l}.md" hreflang="{l}" lang="{l}">{NAMES[l]}</a>'
        for l in LANGS)
    alternates = "\n".join(f'<link rel="alternate" hreflang="{l}" href="{page(l)}">' for l in LANGS) \
        + f'\n<link rel="alternate" hreflang="x-default" href="{SITE}">'
    values = dict(
        t, lang=lang, locale=LOCALE[lang], url=page(lang), root=root, home=rel(lang),
        alternates=alternates, lang_links=lang_links, manual_links=manual_links,
        redirect=REDIRECT if lang == "en" else "",
        why_p=paras(t["why_p"]), help_p=paras(t["help_p"]), faq=faq_html(t["faq"]), new=news_html(t["new"]), news=posts_html(t["news"], links),
        win=paras(t["win"], "          "), mac=paras(t["mac"], "          "), linux=paras(t["linux"], "          "),
        js=json.dumps(dict(t["js"], tag=TAG), ensure_ascii=False), tag=TAG,
    )
    # Texts that go into attributes must not break out of the quotes.
    for k in ("title", "meta_desc", "og_desc", "hero_alt", "pano_alt", "stack_alt", "post_alt", "first_alt", "tl_alt"):
        values[k] = html.escape(values[k], quote=True)
    out = open(os.path.join(os.path.dirname(__file__), "template.html"), encoding="utf-8").read()
    for k, v in values.items():
        if isinstance(v, str):
            if lang == "fr" and k not in ("js", "alternates", "redirect", "lang_links", "manual_links"):
                v = french_spaces(v)
            out = out.replace("{{" + k + "}}", v)
    left = re.findall(r"\{\{\w+\}\}", out)
    assert not left, f"{lang}: no text for {left}"
    return out


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    missing = {l: sorted(set(T["en"]) - set(T[l])) for l in LANGS if set(T["en"]) - set(T[l])}
    assert not missing, f"texts missing: {missing}"
    for lang in LANGS:
        path = os.path.join(here, "index.html" if lang == "en" else os.path.join(lang, "index.html"))
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            f.write(build(lang))
        print("wrote", os.path.relpath(path, here))
