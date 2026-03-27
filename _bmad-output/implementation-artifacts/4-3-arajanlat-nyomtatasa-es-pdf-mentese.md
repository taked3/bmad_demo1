# Story 4.3: Árajánlat nyomtatása és PDF mentése

Status: done

## Story

Mint Edit,
Szeretném az árajánlatot kinyomtatni vagy PDF-ként menteni,
Azért hogy az ügyfélnek átadhassam vagy e-mailben elküldhessem.

## Acceptance Criteria

1. **Given** az árajánlat adatai ki vannak töltve **When** a "Nyomtatás" gombra kattintok **Then** a böngésző natív nyomtatási párbeszédablaka nyílik (Ctrl+P ekvivalens)
2. **Given** a nyomtatási nézet **Then** tartalmazza: ügyfél neve és elérhetősége, munka leírása, anyagköltség, munkadíj, összesen, vállalt határidő, dátum
3. **Given** a "PDF mentése" gomb **When** rákattintok **Then** a böngésző "Mentés PDF-ként" opcióját hívja meg — nincs külön Python könyvtár szükséges
4. **Given** a nyomtatási nézet **Then** tiszta, logó/fejléc nélküli, olvasható formátumú

## Tasks / Subtasks

- [x] Task 1: `pages/quote_page.py` — nyomtatható HTML nézet hozzáadása és print CSS (AC: 1, 2, 4)
  - [x] Print-only CSS: `@media print` - elrejti a dialógus gombokat, mutatja a nyomtatási területet
  - [x] "Nyomtatás" gomb: `ui.run_javascript("window.print()")` hívása
  - [x] "PDF mentése" gomb: ugyanazt a `window.print()` hívja (böngésző PDF mentés opcióval)
  - [x] A nyomtatható nézet tartalmazza: ügyfél neve/elérhetőség, munka leírása, anyagköltség, munkadíj, összesen, vállalt határidő, dátum

## Dev Notes

### Nyomtatás NiceGUI alatt
- `ui.run_javascript("window.print()")` megnyitja a böngésző natív print dialógját
- A `@media print` CSS-sel a felesleges UI elemek elrejthetők
- PDF mentés = "Mentés PDF-ként" opció a print dialógban — nincs külön könyvtár

## Dev Agent Record

### Completion Notes
- Story 4.3 teljes implementáció kész
- A quote_page.py nyomtatás gombjai window.print()-et hívnak
- @media print CSS injektálva: navigáció, fejléc, dialog container elrejtve
- A nyomtatási nézet: ügyfél neve/elérhetősége, leírás, anyagköltség, munkadíj, összesen, határidő, dátum
- Nincs külön Python PDF könyvtár szükséges

## File List
- asztalos_app/pages/quote_page.py (módosítva — nyomtatás gombok + print CSS)

## Change Log
- 2026-03-27: Story 4.3 implementálva — nyomtatás és PDF export a quote panelbe

### Review Findings
- [x] [Review][Patch] `.asz-print-area` CSS osztály nincs kiosztva nyomtatható tartalomra → nyomtatáskor üres oldal (AC2, AC4 sérül) [quote_page.py:~165-190] — ✅ javítva
- [x] [Review][Defer] `ui.add_head_html()` minden dialog-nyitásnál CSS duplikálódik — funkcionálisan rendben, NiceGUI SPA sajátossága [quote_page.py:~170] — deferred, pre-existing pattern
