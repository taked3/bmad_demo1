# Story 1.3: Alkalmazás alapelrendezés és dizájnrendszer

Status: done

## Story

Mint Edit,
Szeretném hogy az alkalmazás egy ismerős, meleg kézműves hangulatú elrendezéssel nyíljon meg,
Azért hogy azonnal otthon érezzem magam és navigáció nélkül megtaláljam, amit keresek.

## Acceptance Criteria

1. **Given** az alkalmazás elindul **When** a főoldal betölt **Then** a bal oldali fix navigációs sáv (200px, sötét) megjelenik, szöveges feliratokkal: "Aktív munkák", "Lezárt munkák", "Ügyfelek", "Biztonsági mentés"
2. **Given** a főoldal betölt **When** a fejlécsáv megjelenik **Then** tartalmazza az alkalmazás nevét ("Asztalos Munkanyilvántartó") és egy "+ Új munka" gomb helyfoglalóját
3. **Given** a főoldal betölt **When** a tartalom terület megjelenik **Then** osztott nézetben jelenik meg (~40% lista oszlop + ~60% részlet panel)
4. **Given** a főoldal betölt **When** a színrendszer aktív **Then** `#FAF7F2` háttér, `#7C5C3E` elsődleges akcentus, `#2C2420` elsődleges szöveg érvényesül
5. **Given** a főoldal betölt **When** a tipográfia aktív **Then** Segoe UI betűtípus érvényes: 14px normál törzs, 1.5 sormagasság
6. **Given** az ablak mérete 900×600px alá kerül **When** az ablakot átméretezik **Then** vízszintes scrollbar jelenik meg, a layout nem törik el
7. **Given** a főoldal tartalmaz interaktív elemeket **When** azok megjelennek **Then** minden interaktív elem minimum 32px kattintható területtel rendelkezik
8. **Given** a főoldal tartalmaz szöveget **When** a szöveg/háttér kombináció megjelenik **Then** legalább 4.5:1 kontraszt arányú (WCAG 2.1 AA)

## Tasks / Subtasks

- [x] NiceGUI alapelrendezés implementálása `main.py`-ban (AC: 1, 2, 3)
  - [x] `@ui.page('/')` fő route kialakítása a layout-tal
  - [x] Bal oldali fix navigációs sáv (200px, sötét háttér) szöveges feliratokkal
  - [x] Felső fejlécsáv: alkalmazásnév + "+ Új munka" helyfoglaló gomb
  - [x] Tartalom terület osztott nézetben: lista oszlop (~40%) + részlet panel (~60%)
  - [x] Navigációs elemek kattintásra szekciót váltanak (placeholder tartalommal)
- [x] Dizájnrendszer / színpaletta alkalmazása (AC: 4, 5)
  - [x] `#FAF7F2` törtfehér háttér a tartalom területen
  - [x] `#2C2420` elsődleges szövegszín, `#7A6B5E` másodlagos szöveg
  - [x] `#7C5C3E` elsődleges akcentus gomboknál és kiemelteknél
  - [x] `#E8E0D5` keret/elválasztó vonalak
  - [x] Navigációs sáv sötét háttér (tölgyfa-barna tónus)
  - [x] Segoe UI betűtípus, 14px törzs, 1.5 sormagasság
- [x] Minimum ablakméret és reszponzivitás (AC: 6)
  - [x] NiceGUI/CSS megoldás a 900×600px minimum méretre
  - [x] Vízszintes scrollbar az alatti méretben, layout nem törik el
- [x] Akadálymentesség alapok (AC: 7, 8)
  - [x] Minimum 32px kattintható terület minden interaktív elemnél
  - [x] 4.5:1 kontraszt arány minden szöveg/háttér kombón
  - [x] Fókuszjelzés: `#7C5C3E` 2px keret fókuszált elemeknél
  - [x] Tab navigáció a navigációs elemek és a tartalom között
- [x] Üres állapotok implementálása (AC: 1, 3)
  - [x] Aktív munkák szekció: "Még nincs aktív munkád. Létre kell hozni egyet?" + "+ Új munka" gomb (placeholder)
  - [x] Lezárt munkák szekció: "Még nincs lezárt munkád."
  - [x] Ügyfelek szekció: "Még nincs ügyfél rögzítve." + "+ Új ügyfél" gomb (placeholder)
  - [x] Biztonsági mentés szekció: placeholder tartalom

### Review Findings

- [x] [Review][Patch] `left_drawer` width prop string/int típuseltérés — `.props('width=200')` string-ként adja át; Quasar QDrawer number típust vár, potenciálisan 300px alapértelmezett szélesség [main.py:161] ✔️ javítva
- [x] [Review][Patch] `calc(100vh - 56px)` és Quasar `q-page-container` padding interferencia — dupla scrollbar lehetséges [main.py:176] ✔️ javítva
- [x] [Review][Defer] Top-level `_inject_global_styles()` hívás page-context nélkül — deferred, NiceGUI top-level app context elfogadott SPA-nál; többklienses viselkedés Story 1.3 scope-ján kívül [main.py:131]
- [x] [Review][Defer] Shared dict state többklienses forgatókönyvben — deferred, offline egyfelhasználós alkalmazás, nincs többklienses use case [main.py:134]
- [x] [Review][Defer] 4 teljes DOM panel visibility toggle mintával — deferred, placeholder állapotban nincs hatása; Story 2.x-nél újraértékelendő [main.py:174]
- [x] [Review][Defer] Hiányzó H2 szekciócím stílus a content paneleken — deferred, placeholder tartalom; Story 2.x rendezi a valódi szekciócímekkel

## Dev Notes

### Hatókör — mit tartalmaz ez a story (és mit NEM)

**Ez a story KIZÁRÓLAG** a következőkre terjed ki:
- `main.py` átírása: NiceGUI alapelrendezés (navigáció, fejléc, osztott tartalom terület)
- Dizájnrendszer token-ek alkalmazása: színek, tipográfia, térköz
- Navigációs viselkedés: szekciók közötti váltás (placeholder tartalommal)
- Üres állapot szövegek és gombok (placeholder — még nem működő gombok)
- Akadálymentesség alapok: kontraszt, kattintható terület, billentyűzet navigáció, fókuszjelzés
- Minimum ablakméret kezelése

**NEM TARTOZIK ide** (következő story-k hatásköre):
- Ügyfél CRUD funkciók → **Story 2.1**
- Munka életciklus (létrehozás, fázis-léptetés) → **Story 2.2–2.4**
- MunkaListaSor egyedi komponens → **Story 2.5**
- FázisBadge komponens → **Story 2.3**
- IdőNaplóPanel → **Story 3.3**
- KapacitásBanner → **Story 3.6**
- Backup funkció → **Story 4.5**
- Valódi adatmegjelenítés (DB olvasás) → **Story 2.x+**

### Jelenlegi `main.py` állapot (Story 1.2 utáni)

```python
from nicegui import ui
from db.init_db import init_db

def main():
    """Asztalos Munkanyilvántartó alkalmazás belépési pontja."""
    init_db()
    # TODO (Story 1.3): Alapelrendezés és navigáció hozzáadása
    ui.label('Asztalos Munkanyilvántartó — alkalmazás indul...')
    ui.run(host='localhost', port=8080, title='Asztalos Munkanyilvántartó', show=True)

if __name__ in {'__main__', '__mp_main__'}:
    main()
```

A `TODO (Story 1.3)` kommentet és a `ui.label(...)` placeholder sort fel kell váltani a teljes elrendezéssel.

### NiceGUI implementációs stratégia

A NiceGUI Vue/Quasar komponenseket használ. Az elrendezés megvalósítására az alábbi NiceGUI elemek alkalmazandók:

**Layout keretrendszer:**
- `ui.header()` — felső fejlécsáv
- `ui.left_drawer()` — bal oldali navigáció (200px fix)
- `ui.column()` / `ui.row()` — tartalom terület szervezéséhez
- `ui.splitter()` — tartalom osztott nézet (lista ~40% + részlet ~60%) — vagy `ui.row()` + CSS flex

**Stílusok alkalmazása:**
A NiceGUI `.classes('...')` és `.style('...')` metódusait kell használni a Tailwind CSS és inline CSS alkalmazásához.

**Routing/szekció-váltás:**
A navigációs elemek kattintására a tartalom terület frissül, de az alkalmazás EGY oldalon marad (SPA-jellegű viselkedés). Használható:
- `ui.tab_panels()` / `ui.tab_panel()` — tartalom panelváltásra
- VAGY manuális `visible` binding: a szekciók közül mindig csak egy látható

**FONTOS:** NE használj `@ui.page('/aktiv-munkak')` stílusú multi-page routing-ot! Az alkalmazás egyetlen oldalon fut, a navigáció a tartalom panelt váltja, NEM tölt be új oldalt. Ez a Facebook-szerű Master-Detail minta alapja.

### Kötelező layout struktúra

```
┌──────────────────────────────────────────────────────────────┐
│ Fejlécsáv (ui.header)                                        │
│ "Asztalos Munkanyilvántartó"           [+ Új munka] (placeholder) │
├──────────┬───────────────────────────────────────────────────┤
│ Navigáció │ Tartalom terület                                 │
│ (200px)  │                                                   │
│          │  ┌─────────────┬──────────────────────────┐      │
│ Aktív    │  │ Lista oszlop│ Részlet panel             │      │
│ munkák   │  │   (~40%)    │   (~60%)                  │      │
│          │  │             │                           │      │
│ Lezárt   │  │ Placeholder │ Placeholder               │      │
│ munkák   │  │ tartalom    │ tartalom                  │      │
│          │  │             │                           │      │
│ Ügyfelek │  │             │                           │      │
│          │  │             │                           │      │
│ Biztonsági│ │             │                           │      │
│ mentés   │  └─────────────┴──────────────────────────┘      │
└──────────┴───────────────────────────────────────────────────┘
```

### Dizájnrendszer tokenek — teljes referencia

**Színek:**

| Szerep | Szín | NiceGUI alkalmazás |
|---|---|---|
| Háttér (fő tartalom) | `#FAF7F2` | `.style('background-color: #FAF7F2')` |
| Felszín (panel, sor) | `#FFFFFF` | — |
| Keret / elválasztó | `#E8E0D5` | `border-color: #E8E0D5` |
| Elsődleges akcentus | `#7C5C3E` | Gombok, aktív nav elem |
| Másodlagos akcentus | `#B8956A` | Hover állapot |
| Szöveg elsődleges | `#2C2420` | `.style('color: #2C2420')` |
| Szöveg másodlagos | `#7A6B5E` | Metadata, dátum, fázis |
| Sikeres / rendben | `#5A8A5A` | Státusz-dot, "Rögzítve" |
| Figyelmeztetés | `#C4873A` | Warning sorok |
| Csúszás / veszély | `#B84040` | Danger sorok |
| Inaktív / függesztett | `#A89E95` | Szürkített elemek |

**Navigációs sáv (bal oldal):**
- Háttér: sötét tölgyfa-barna (pl. `#3A2E24` vagy `#2C2420` — sötét melegbarna)
- Szöveg: `#FAF7F2` (törtfehér) az olvashatósághoz
- Aktív szekció: félkövér szöveg + `#7C5C3E` bal oldali csík (3px) + halvány barna háttér
- Hover: `#B8956A` aláhúzás vagy enyhe háttérváltozás

**Fejlécsáv:**
- Háttér: `#FFFFFF` vagy `#FAF7F2`
- Alkalmazásnév: `#2C2420`, 20px, félkövér (H1 szint)
- Alsó keret: 1px `#E8E0D5`

**Tipográfia:**

| Elem | Méret | Súly | Szín |
|---|---|---|---|
| H1 (alkalmazásnév, szekciócím) | 20px | félkövér | `#2C2420` |
| H2 (szekciócím, panel fejléc) | 16px | félkövér | `#2C2420` |
| Törzs (normál szöveg) | 14px | normál | `#2C2420` |
| Metadata (dátum, fázis) | 13px | normál | `#7A6B5E` |
| Kiemelt szám (dashboard dátum) | 18px | félkövér | `#7C5C3E` |

Betűtípus: `'Segoe UI', system-ui, sans-serif`
Sormagasság: `1.5`

**Térköz:**
- Alapegység: 8px — minden térköz ennek többszöröse (8, 16, 24, 32px)
- Sorok belső padding: 12px vertikálisan
- Panelek közötti gap: 1px `#E8E0D5` elválasztó

### Gomb hierarchia

| Szint | Megjelenés | Minta |
|---|---|---|
| Elsődleges | Tömör `#7C5C3E` háttér, fehér szöveg, min 32px magasság | "+ Új munka" |
| Másodlagos | Transparent, `#7C5C3E` keret és szöveg | "Mégsem" |

A gomboknál: `border-radius: 4px`, padding: `8px 16px`, min magasság `32px`.

### Billentyűzet navigáció és fókusz

- **Tab:** navigációs elemek és tartalom közötti mozgás
- **Enter:** gomb aktiválása, szekció kiválasztása
- **Fókusz keret:** `#7C5C3E`, 2px, `outline-offset: 2px`
- **TILOS:** `outline: none` CSS sehol — a fókusznak mindig láthatónak kell lennie

### Üres állapot szövegek

| Szekció | Szöveg | Akció gomb |
|---|---|---|
| Aktív munkák | "Még nincs aktív munkád. Létre kell hozni egyet?" | "+ Új munka" (placeholder — kattintásra `ui.notify('Funkcionalitás a következő story-ban')`) |
| Lezárt munkák | "Még nincs lezárt munkád." | — |
| Ügyfelek | "Még nincs ügyfél rögzítve." | "+ Új ügyfél" (placeholder) |
| Biztonsági mentés | "Biztonsági mentés — hamarosan elérhető" | — |

### Navigációs viselkedés — szekciók

A bal navigáció 4 szekciót tartalmazn. Kattintásra a tartalom terület (lista + részlet panel) frissül:

1. **Aktív munkák** (alapértelmezett — induláskor ez aktív)
2. **Lezárt munkák**
3. **Ügyfelek**
4. **Biztonsági mentés**

Implementáció: `ui.tab_panels()` alapú megoldás ajánlott, ahol minden szekció egy `ui.tab_panel()` az osztott nézettel belül. A lista oszlop és a részlet panel is szekciónként külön tartalom.

### Minimum ablakméret CSS

```css
body {
  min-width: 900px;
  min-height: 600px;
}
```

NiceGUI-ban ez a `ui.add_head_html('<style>body { min-width: 900px; min-height: 600px; }</style>')` hívással injektálható.

### NiceGUI globális stílus injektálás

A dizájnrendszer tokeneket globálisan, a `<head>` részbe injektált CSS-sel érdemes alkalmazni:

```python
ui.add_head_html('''
<style>
  body {
    font-family: 'Segoe UI', system-ui, sans-serif;
    font-size: 14px;
    line-height: 1.5;
    color: #2C2420;
    background-color: #FAF7F2;
    min-width: 900px;
    min-height: 600px;
  }
  *:focus-visible {
    outline: 2px solid #7C5C3E;
    outline-offset: 2px;
  }
</style>
''')
```

### Architektúrai szabályok emlékeztető

- A `main.py` csak a layout-ot és a navigációs logikát tartalmazza — nincs benne üzleti logika
- A tényleges oldaltartalmakat a `pages/` mappa fájljai fogják implementálni (Story 2.x+)
- A `pages/` modulokat egyelőre NEM kell importálni — placeholder tartalom elegendő
- Az `init_db()` hívás marad a `main()` elején — ez Story 1.2-ből származik és szükséges
- Réteghatárok: `pages/ → services/ → models/` — ebben a story-ban egyik sem releváns, csak a layout

### Korábbi story-k tanulságai

**Story 1.1 review findings (releváns):**
- `if __name__ in {'__main__', '__mp_main__'}:` blokk KÖTELEZŐ — NiceGUI multiprocessing-safe indítás

**Story 1.2 review findings (releváns):**
- A `show=True` paraméter az `ui.run()` hívásban szükségel a böngésző automatikus megnyitásához — megtartandó
- Az `init_db()` hívás a `main()` tetején marad

### Projekt fájlstruktúra kontextus

Ez a story CSAK a `main.py` fájlt módosítja. Az összes többi fájl érintetlen marad.

A `pages/` mappában lévő stub fájlok (`dashboard_page.py`, `work_order_list_page.py` stb.) egyelőre `# STUB` állapotban maradnak — a Story 1.3 NEM importálja és NEM módosítja őket. A tartalom panelek placeholder szöveg és stílus belül a `main.py`-ban valósulnak meg.

### References

- [Source: _bmad-output/planning-artifacts/architecture.md — "Frontend Architecture", "Code Organization", "Implementation Patterns"]
- [Source: _bmad-output/planning-artifacts/ux-design-specification.md — "Vizuális Design Alap", "Színrendszer", "Tipográfiai Rendszer", "Komponens Stratégia", "Design Irány Döntés"]
- [Source: _bmad-output/planning-artifacts/epics.md — "Epic 1, Story 1.3"]
- [Source: _bmad-output/planning-artifacts/ux-design-specification.md — "Reszponzivitás és Akadálymentesség"]
- [Source: _bmad-output/implementation-artifacts/1-2-sqlite-adatbazisreteg-es-tesztelesi-alap-inicializalasa.md — Review Findings, main.py pattern]
- [Source: _bmad-output/implementation-artifacts/1-1-projekt-alapvaz-es-futtathato-alkalmazas-letrehozasa.md — Review Findings, NiceGUI patterns]

## Dev Agent Record

### Agent Model Used

Claude Sonnet 4.6

### Debug Log References

### Completion Notes List

- ✅ `main.py` teljes átírása: NiceGUI alapelrendezés beépítve (`ui.header`, `ui.left_drawer`, `ui.row` tartalom területekkel)
- ✅ Dizájnrendszer tokenek (`NAV_BG`, `ACCENT`, `BG`, `SURFACE`, `BORDER`, `TEXT_PRIMARY`, `TEXT_SECONDARY`) felülvizsgálva és CSS-be injektálva `ui.add_head_html()` segítségével
- ✅ Bal navigáció: 200px, `#2C2420` háttér, 4 szekció gombbal; `.props('flat no-caps align=left')` + `.props('width=200')` a Quasar drawernek
- ✅ Szekció-váltás: SPA jellegű, `set_visibility()` + CSS class toggle (`asz-nav-active`) a `switch_section()` függvénnyel
- ✅ Üres állapot szövegek minden szekciónál, placeholder gombok `ui.notify()`-val
- ✅ Minimum ablakméret: `body { min-width: 900px; overflow-x: auto }` → vízszintes scrollbar az alatti méretnél
- ✅ WCAG 2.1 AA fókuszjelzés: `*:focus-visible { outline: 2px solid #7C5C3E }` globálisan
- ✅ Minden interaktív elem ≥40px magas (nav gombok), ≥36px (elsődleges gombok) → teljesíti a 32px min. feltételt
- ✅ `init_db()` megmarad a `main()` tetején (Story 1.2 öröksége)
- ✅ `if __name__ in {'__main__', '__mp_main__'}:` guard megmarad (NiceGUI multiprocessing)
- ✅ 8 meglévő teszt mind zöld, regresszió nincs

### File List

- `asztalos_app/main.py` (módosítva)
