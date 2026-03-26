---
stepsCompleted: [step-01-validate-prerequisites, step-02-design-epics, step-03-create-stories, step-04-final-validation]
inputDocuments:
  - "_bmad-output/planning-artifacts/prd.md"
  - "_bmad-output/planning-artifacts/architecture.md"
  - "_bmad-output/planning-artifacts/ux-design-specification.md"
---

# bmad_demo1 - Epic Breakdown

## Overview

Ez a dokumentum tartalmazza az Asztalos Munkanyilvántartó alkalmazás teljes epic és story bontását, amely a PRD, UX Design specifikáció és architektúra dokumentum követelményeit implementálható story-kra bontja le.

## Requirements Inventory

### Functional Requirements

FR1: A felhasználó létrehozhat új ügyfelet (név, elérhetőség)
FR2: A felhasználó szerkesztheti egy meglévő ügyfél adatait
FR3: A felhasználó megtekintheti egy ügyfél összes munkáját
FR4: A felhasználó létrehozhat új munkát (ügyfélhez rendelve, leírással)
FR5: A felhasználó előrehaladhat a munka következő fázisába (felmérés → árajánlat/tervezés → anyagbeszerzés → gyártás → kiszállítás)
FR6: A felhasználó visszaállíthat egy munkát korábbi fázisba
FR7: A felhasználó felfüggeszthet egy aktív munkát (ügyfél vár, anyag nem érkezett)
FR8: A felhasználó lezárhat egy befejezett munkát
FR9: A felhasználó lemondottnak jelölhet egy munkát (ügyfél visszalépett; a munka kikerül az aktív kapacitásból, de az előzmény megmarad)
FR10: A felhasználó megtekintheti az összes aktív, felfüggesztett, lezárt és lemondott munkát
FR11: A felhasználó megadhat tervezett időt minden fázishoz munka létrehozásakor
FR12: A felhasználó naplózhatja a ténylegesen eltöltött időt fázisonként
FR13: A felhasználó módosíthatja egy fázis hátralévő becsült idejét bármikor
FR14: A rendszer összesíti az összes aktív munka hátralévő becsült idejét
FR15: A rendszer kiszámolja a legkorábbi reálisan vállalható kezdési dátumot egy új munkához (napi 6 munkaóra, hétfő–péntek alapján)
FR16: A rendszer automatikusan frissíti az összes aktív munka tervezett befejezési dátumát, ha bármely munka becsült ideje változik
FR17: A felhasználó megadhat várakozási időt az anyagbeszerzési fázishoz
FR18: A rendszer a várakozási időt átfolyási időként kezeli a kapacitástervezésben (nem von le napi munkaórát)
FR19: A felhasználó hozzáadhat pótmunka-tételt meglévő munkához
FR20: Pótmunka hozzáadása növeli az érintett munka hátralévő becsült idejét
FR21: Pótmunka hozzáadása automatikusan frissíti az érintett és az összes többi munka tervezett dátumait
FR22: A felhasználó generálhat árajánlatot egy munkához (ügyfél neve, munka leírása, anyagköltség, munkadíj, vállalt határidő)
FR23: A felhasználó megadhatja az anyagköltséget és munkadíjat manuálisan az árajánlathoz
FR24: A felhasználó kinyomtathatja az árajánlatot a rendszer nyomtatójára
FR25: A felhasználó elmentheti az árajánlatot PDF formátumban
FR26: A felhasználó megtekintheti az összes aktív munka aktuális fázisát, hátralévő idejét és tervezett befejezési dátumát egyetlen főnézeten
FR27: A rendszer vizuálisan jelzi a megváltozott határidejű munkákat a főnézeten
FR28: A felhasználó megtekintheti a becsült vs. tényleges idő összefoglalót lezárt munkáknál
FR29: Az alkalmazás helyi SQLite adatbázisban tárolja az összes adatot
FR30: A felhasználó exportálhatja / másolhatja az adatbázist megadott mappába egy gombnyomással (biztonsági mentés)

### NonFunctional Requirements

NFR1: A kapacitásszámítás (határidő-javaslat frissítése) bármely adat módosítása után 1 másodpercen belül megjeleníti az eredményt
NFR2: Az alkalmazás hidegindítása (adatbázis betöltéssel) 3 másodpercen belül megtörténik
NFR3: A dashboard főnézet betöltése legfeljebb 20 aktív munka esetén is 1 másodpercen belül megjelenik
NFR4: Az alkalmazás nem veszíthet el rögzített adatot rendellenes leállás (crash, áramszünet) esetén — minden mentés tranzakció-biztos legyen
NFR5: A biztonsági mentés (adatbázis másolás) sikeres vagy sikertelen eredményt jelez a felhasználónak
NFR6: Az alkalmazás hibásan megadott adatok esetén (pl. negatív időérték) érthetően jelzi a problémát és nem omlik le
NFR7: Az alkalmazás telepítő nélkül is futtatható legyen (portable opció), vagy standard Windows telepítővel rendelkezzen
NFR8: Az alkalmazás nem igényel adminisztrátori jogot a futtatáshoz, csak a telepítéshez

### Additional Requirements

- ARCH1: Projekt inicializálás az első implementációs story legyen — `pip install nicegui sqlalchemy pyinstaller`, könyvtárstruktúra, `main.py`, `db/database.py`, `db/init_db.py`; NiceGUI böngészős mód (localhost:8080)
- ARCH2: SQLAlchemy ORM session-alapú tranzakciókezelés minden DB írási műveletnél (`get_session()` dependency injection)
- ARCH3: Kapacitáskalkulátor teljes újraszámítás stratégia minden becslés- vagy fázisváltozáskor — egyetlen helyen: `capacity_service.py`
- ARCH4: Service visszatérési érték minta: `(bool, str | None)` tuple minden mutáló service metódusnál; hibakezelés kizárólag service rétegben
- ARCH5: Biztonsági mentés implementáció: `shutil.copy2()` — SQLite fájl másolása felhasználó által megadott mappába, NiceGUI notifikációval
- ARCH6: Minden időértéket óra (float) egységben kell tárolni — sem perc, sem munkanap
- ARCH7: PyInstaller standalone `.exe` packaging a disztribúcióhoz
- ARCH8: pytest egységtesztek a kapacitáskalkulátorhoz (`test_capacity_service.py`), munka életciklus service-hez (`test_work_order_service.py`) és munkanap-számításhoz (`test_date_utils.py`)

### UX Design Requirements

UX-DR1: Osztott főnézet (Master-Detail) implementálása: bal fix navigáció (200px) + fejlécsáv + tartalom terület (lista oszlop ~40% + részlet panel ~60%); minimum ablakméret 900×600px
UX-DR2: KapacitásBanner egyedi komponens: nagy, félkövér legkorábbi vállalható dátum (`#7C5C3E` tölgyfa-barna), kapacitás-terhelés vizuális csík, összesített hátralévő óra — 3 állapot: szabad (zöld), részben telített (narancsárga), teli (piros tónus)
UX-DR3: MunkaListaSor egyedi komponens: státusz-dot (színes kör), munka neve + ügyfél, FázisBadge, hátralévő óra, határidő dátum — állapotok: normal/hover/selected/warning/danger/inactive, kijelölt sornál bal oldali 3px `#7C5C3E` csík
UX-DR4: FázisBadge komponens: 6 variáns (Felmérés / Tervezés / Anyagbeszerzés / Gyártás / Kiszállítás / Felfüggesztve), minden variánsnak saját háttérszín + szövegszín páros
UX-DR5: IdőNaplóPanel egyedi komponens (jobb panel): autofókusz "Ma eltöltött idő (óra)" mező, hátralévő becslés mező, automatikusan frissülő (csak olvasható) befejezési dátum mező, "✓ Rögzítve" visszajelzés (2mp eltűnik), Rögzítés + Fázist lép gombok
UX-DR6: Meleg fa-tónus színrendszer: `#FAF7F2` törtfehér háttér, `#FFFFFF` panel/sor felszín, `#E8E0D5` keret/elválasztó, `#7C5C3E` elsődleges akcentus, `#B8956A` másodlagos, `#2C2420` elsődleges szöveg, `#7A6B5E` másodlagos szöveg; státuszjelző: `#5A8A5A` / `#C4873A` / `#B84040` / `#A89E95`
UX-DR7: Segoe UI tipográfia: 14px normál törzs, 1.5 sormagasság, H1 20px félkövér, H2 16px félkövér, metadata 13px `#7A6B5E`, kiemelt szám 18px félkövér `#7C5C3E`
UX-DR8: WCAG 2.1 AA akadálymentesség: ≥4.5:1 kontraszt minden szöveg/háttér kombinációra; státuszjelzés soha nem csak színnel (badge szöveg vagy ikon is); billentyűzet navigáció (Tab/Enter/Escape/nyíl billentyűk/Ctrl+N); fókuszjelzés `#7C5C3E` 2px kerettel
UX-DR9: Visszajelzési minták: "✓ Rögzítve" zöld szöveg 2mp; dominófrissítésnél érintett sorok sárga villánás + sárga bal csík; határidő veszélynél piros csík + piros "⚠️" badge; hibánál piros keret + szöveges magyarázat az input mezőn
UX-DR10: Üres állapot szövegek: Aktív munkák: "Még nincs aktív munkád. Létre kell hozni egyet?" + "+ Új munka" gomb; Lezárt munkák: "Még nincs lezárt munkád."; Ügyfelek: "Még nincs ügyfél rögzítve." + "+ Új ügyfél" gomb
UX-DR11: Modal ablakok kezelése: Új munka létrehozása modálban (több mező); megerősítés modálban (max. 1 szint, Escape bezár, max. 1 modal egyszerre)

### FR Coverage Map

FR1–FR3: Epic 2 — Ügyfél CRUD + ügyfél munkáinak megtekintése
FR4–FR10: Epic 2 — Munka életciklus (létrehozás, fázis-léptetés, felfüggesztés, lezárás, lemondás)
FR11–FR18: Epic 3 — Időnaplózás, becslés módosítás, kapacitásszámítás, anyagbeszerzési átfolyás
FR19–FR21: Epic 4 — Pótmunka hozzáadása, dominófrissítés
FR22–FR25: Epic 4 — Árajánlat generálás, nyomtatás, PDF
FR26–FR27: Epic 3 — Dashboard főnézet, csúszásjelzés
FR28: Epic 4 — Becsült vs. tényleges idő előzmények
FR29: Epic 1 — SQLite adatbázis inicializálás
FR30: Epic 4 — Biztonsági mentés
NFR1–NFR3: Epic 3 — Teljesítmény célok a kapacitáslogikánál
NFR4–NFR8: Epic 1+3 — Tranzakcióbiztos mentés (Epic 1 alapján), hiba jelzés (Epic 3)

## Epic List

### Epic 1: Projektindítás — Futtatható alkalmazásváz
Edit megnyithatja az alkalmazást a saját gépén — az adatbázis inicializálva, az alap keretrendszer fut, az alapelrendezés és a dizájnrendszer érvényes.
**FRs lefedve:** FR29
**ARCH lefedve:** ARCH1, ARCH2, ARCH4, ARCH6, ARCH7, ARCH8
**UX lefedve:** UX-DR1, UX-DR6, UX-DR7

### Epic 2: Ügyfél- és munkarendszer
Edit létrehozhat ügyfeleket és munkákat, végigviheti a munka teljes életciklusát (felmérés → kiszállítás), kezelheti a felfüggesztett, lezárt és lemondott munkákat.
**FRs lefedve:** FR1, FR2, FR3, FR4, FR5, FR6, FR7, FR8, FR9, FR10
**UX lefedve:** UX-DR3, UX-DR4, UX-DR10, UX-DR11

### Epic 3: Kapacitáskezelés, időnaplózás és dashboard
Edit naplózhatja a munkán töltött időt, a rendszer automatikusan kiszámolja a legkorábbi vállalható határidőt párhuzamos munkák figyelembevételével, és a dashboard egyetlen pillantással megmutatja a teljes kapacitásképet és a csúszásokat.
**FRs lefedve:** FR11, FR12, FR13, FR14, FR15, FR16, FR17, FR18, FR26, FR27
**NFRs lefedve:** NFR1, NFR2, NFR3, NFR4, NFR6
**ARCH lefedve:** ARCH3
**UX lefedve:** UX-DR2, UX-DR5, UX-DR8, UX-DR9

### Epic 4: Pótmunkák, árajánlat és adatbiztonság
Edit pótmunka-tételeket adhat meglévő munkákhoz, nyomtatható/PDF árajánlatot generálhat, megtekintheti a lezárt munkák becsült vs. tényleges összefoglalóját, és egy gombnyomással biztonsági mentést készíthet.
**FRs lefedve:** FR19, FR20, FR21, FR22, FR23, FR24, FR25, FR28, FR30
**NFRs lefedve:** NFR5
**ARCH lefedve:** ARCH5

---

## Epic 1: Projektindítás — Futtatható alkalmazásváz

Edit megnyithatja az alkalmazást a saját gépén — az adatbázis inicializálva, az alap keretrendszer fut, az alapelrendezés és dizájnrendszer érvényes.

### Story 1.1: Projekt alapváz és futtatható alkalmazás létrehozása

Mint fejlesztő,
Szeretném a teljes projekt könyvtárstruktúrát és egy futtatható NiceGUI alkalmazást létrehozni,
Azért hogy az alkalmazás inkrementálisan, szilárd alapokon épülhessen fel.

**Acceptance Criteria:**

**Given** a projekt könyvtár létezik
**When** `python main.py` parancsot futtatjuk
**Then** a NiceGUI elindul a localhost:8080-on és a böngésző automatikusan megnyílik
**And** a könyvtárstruktúra létrejön: `main.py`, `requirements.txt`, `README.md`, `.gitignore`, `db/`, `models/`, `services/`, `pages/`, `utils/`, `tests/` minden `__init__.py`-jal
**And** a `requirements.txt` tartalmazza: `nicegui`, `sqlalchemy`, `pyinstaller`
**And** a `main.py` tartalmaz egy `ui.run()` hívást

### Story 1.2: SQLite adatbázisréteg és tesztelési alap inicializálása

Mint Edit,
Szeretném hogy az alkalmazás helyi SQLite adatbázist inicializáljon indításkor,
Azért hogy az adataim internet-kapcsolat nélkül, biztonságosan tárolódjanak a gépen.

**Acceptance Criteria:**

**Given** az alkalmazás első alkalommal indul
**When** a `main.py` lefut
**Then** a `db/database.py` létrehozza az SQLite engine-t és a `get_session()` session factory-t
**And** a `db/init_db.py` meghívódik és létrehozza a táblákat, ha még nem léteznek
**And** az adatbázis fájl a helyi alkalmazás könyvtárban jön létre
**And** a service réteg `(bool, str | None)` visszatérési mintát követ minden mutáló metódusnál
**And** minden időérték `float` típusú, óra egységben tárolódik
**And** a `pytest` konfiguráció (`tests/` mappa) és egy alapvető adatbázis-kapcsolat teszt létezik és zöld

### Story 1.3: Alkalmazás alapelrendezés és dizájnrendszer

Mint Edit,
Szeretném hogy az alkalmazás egy ismerős, meleg kézműves hangulatú elrendezéssel nyíljon meg,
Azért hogy azonnal otthon érezzem magam és navigáció nélkül megtaláljam, amit keresek.

**Acceptance Criteria:**

**Given** az alkalmazás elindul
**When** a főoldal betölt
**Then** a bal oldali fix navigációs sáv (200px, sötét) megjelenik, szöveges feliratokkal: "Aktív munkák", "Lezárt munkák", "Ügyfelek", "Biztonsági mentés"
**And** a felső fejlécsáv tartalmazza az alkalmazás nevét és egy "+ Új munka" gomb helyfoglalóját
**And** a tartalom terület osztott nézetben jelenik meg (~40% lista oszlop + ~60% részlet panel)
**And** a meleg fa-tónus színrendszer aktív: `#FAF7F2` háttér, `#7C5C3E` elsődleges akcentus, `#2C2420` elsődleges szöveg
**And** a Segoe UI betűtípus érvényes: 14px normál törzs, 1.5 sormagasság
**And** a minimum ablakméret 900×600px; alatta vízszintes scrollbar jelenik meg, a layout nem törik el
**And** minden interaktív elem minimum 32px kattintható területtel rendelkezik
**And** minden szöveg/háttér kombináció legalább 4.5:1 kontraszt arányú (WCAG 2.1 AA)

---

## Epic 2: Ügyfél- és munkarendszer

Edit létrehozhat ügyfeleket és munkákat, végigviheti a munka teljes életciklusát (felmérés → kiszállítás), kezelheti a felfüggesztett, lezárt és lemondott munkákat.

### Story 2.1: Ügyfél létrehozása és szerkesztése

Mint Edit,
Szeretném új ügyfeleket rögzíteni és meglévőket szerkeszteni,
Azért hogy a munkáimat mindig névhez és elérhetőséghez tudjam rendelni.

**Acceptance Criteria:**

**Given** az "Ügyfelek" szekción vagyok
**When** az üres állapotban vagyok
**Then** a "Még nincs ügyfél rögzítve." szöveg és egy "+ Új ügyfél" gomb jelenik meg
**And** a "+ Új ügyfél" gombra kattintva egy modális ablak nyílik: név és elérhetőség mezőkkel
**And** kitöltés és Mentés után az ügyfél megjelenik az ügyfélistában
**And** egy meglévő ügyfélre kattintva szerkeszthető a név és elérhetőség
**And** a `client_service.py` valósítja meg a `create_client()` és `update_client()` metódusokat `(bool, str | None)` visszatéréssel
**And** a `Client` SQLAlchemy modell (`models/client.py`) tartalmazza: `id`, `name`, `contact_info`, `created_at` mezőket
**And** üres névmezőnél az alkalmazás hibaüzenetet jelez, nem omlik le

### Story 2.2: Ügyfél munkáinak megtekintése és munka létrehozása

Mint Edit,
Szeretném egy ügyfélhez új munkát létrehozni és az ügyfél összes munkáját egy helyen látni,
Azért hogy átlássam, melyik ügyfélnél mi folyik éppen.

**Acceptance Criteria:**

**Given** egy ügyfél ki van jelölve
**When** a részlet panelen vagyok
**Then** látom az ügyfélhez tartozó összes munka listáját (aktív, felfüggesztett, lezárt, lemondott)
**And** a "+ Új munka" gombra kattintva egy modális ablak nyílik: ügyfél (előre kitöltve), munka leírása
**And** mentés után a munka megjelenik a listában "felmérés" kezdő fázissal
**And** a `work_order_service.py` valósítja meg a `create_work_order()` metódust
**And** a `WorkOrder` SQLAlchemy modell tartalmazza: `id`, `client_id`, `description`, `status`, `current_phase`, `created_at` mezőket
**And** `status` lehetséges értékei: `active`, `suspended`, `closed`, `cancelled`

### Story 2.3: Munka fázis-léptetése és visszaállítása

Mint Edit,
Szeretném a munkámat a következő fázisba léptetni, vagy szükség esetén visszaállítani korábbi fázisba,
Azért hogy pontosan nyomon tudjam követni, hol tart egy-egy munka a folyamatban.

**Acceptance Criteria:**

**Given** egy aktív munka ki van jelölve a jobb panelen
**When** a "Fázist lép" gombra kattintok
**Then** a munka a következő fázisba lép: felmérés → tervezés → anyagbeszerzés → gyártás → kiszállítás
**And** a FázisBadge a listán azonnal frissül az új fázisra (6 variáns: Felmérés/Tervezés/Anyagbeszerzés/Gyártás/Kiszállítás/Felfüggesztve, minden variánsnak saját háttérszín/szövegszín páros)
**And** ha már az utolsó fázisban van, a "Fázist lép" gomb inaktív
**When** a "Visszalép" gombot használom
**Then** a munka visszaáll az előző fázisba
**And** a `work_order_service.py` `advance_phase()` és `revert_phase()` metódusai valósítják meg ezt `(bool, str | None)` visszatéréssel

### Story 2.4: Munka felfüggesztése, lezárása és lemondása

Mint Edit,
Szeretném egy munkát felfüggeszteni, lezárni, vagy lemondottnak jelölni,
Azért hogy a kapacitásképem mindig a valóságot tükrözze, és az előzmények megmaradjanak.

**Acceptance Criteria:**

**Given** egy aktív munka ki van jelölve
**When** a "Felfüggeszt" gombra kattintok
**Then** a munka státusza `suspended` lesz, kikerül az aktív kapacitásból, a listán szürkített megjelenéssel és "Felfüggesztve" FázisBadge-dzsel jelenik meg
**When** a "Lezár" gombra kattintok
**Then** megerősítő modális jelenik meg, jóváhagyás után a munka státusza `closed` lesz és a lezárt munkák szekciója alá kerül
**When** a "Lemondott" gombra kattintok
**Then** megerősítő modális jelenik meg, jóváhagyás után a munka státusza `cancelled` lesz, kikerül az aktív kapacitásból, de az előzmény megmarad és megtekinthető
**And** a MunkaListaSor komponens `inactive` állapotban jelenik meg felfüggesztett/lemondott munkáknál (szürkített szöveg, szürke státusz-dot)
**And** a `work_order_service.py` `suspend_work_order()`, `close_work_order()`, `cancel_work_order()` metódusai valósítják meg ezt

### Story 2.5: Munkák listázása és szűrése státusz szerint

Mint Edit,
Szeretném az összes munkámat — aktív, felfüggesztett, lezárt és lemondott — áttekinteni,
Azért hogy mindig teljes képem legyen a munkáimról és az előzményekről.

**Acceptance Criteria:**

**Given** az alkalmazás megnyitva
**When** az "Aktív munkák" szekción vagyok
**Then** csak az `active` és `suspended` státuszú munkák jelennek meg a bal listán
**When** a "Lezárt munkák" szekción vagyok
**Then** csak a `closed` és `cancelled` státuszú munkák jelennek meg
**And** ha nincs aktív munka: "Még nincs aktív munkád. Létre kell hozni egyet?" szöveg + "+ Új munka" gomb jelenik meg
**And** ha nincs lezárt munka: "Még nincs lezárt munkád." szöveg jelenik meg
**And** a MunkaListaSor minden munkán megjeleníti: státusz-dot, munka neve + ügyfél neve, FázisBadge, határidő (ha van)
**And** a `work_order_service.py` `get_active_orders()` és `get_closed_orders()` metódusai valósítják meg a szűrést

---

## Epic 3: Kapacitáskezelés, időnaplózás és dashboard

Edit naplózhatja a munkán töltött időt, a rendszer automatikusan kiszámolja a legkorábbi vállalható határidőt párhuzamos munkák figyelembevételével, és a dashboard egyetlen pillantással megmutatja a teljes kapacitásképet és a csúszásokat.

### Story 3.1: Fázisonkénti tervezett idő és munkanap-számítás alapja

Mint Edit,
Szeretném munka létrehozásakor minden fázishoz tervezett időt megadni,
Azért hogy a rendszer már az első pillanattól reális kapacitásképet tudjon számítani.

**Acceptance Criteria:**

**Given** új munkát hozok létre
**When** a létrehozó modálban vagyok
**Then** minden fázishoz (felmérés, tervezés, anyagbeszerzés, gyártás, kiszállítás) megadhatok tervezett időt órában (float)
**And** a mezők opcionálisak — 0-val, üresen is menthető
**And** a `WorkPhase` SQLAlchemy modell (`models/work_phase.py`) tartalmazza: `id`, `work_order_id`, `phase_name`, `estimated_hours`, `remaining_hours`, `actual_hours`, `waiting_days` mezőket
**And** a `date_utils.py` `get_next_workday()` és `calculate_end_date()` függvényei pontosan számítják a munkanapokat (hétfő–péntek, 6 óra/nap), kihagyva a hétvégéket
**And** a `tests/test_date_utils.py` lefedi: hétvége kihagyás, hétfő-indulás, több hetes span eseteit

### Story 3.2: Kapacitáskalkulátor service és legkorábbi határidő-javaslat

Mint Edit,
Szeretném hogy a rendszer automatikusan kiszámolja, mikor tudok legkorábban új munkát vállalni,
Azért hogy telefonos egyeztetéskor azonnal, fejszámolás nélkül tudjak reális határidőt mondani.

**Acceptance Criteria:**

**Given** legalább egy aktív munka létezik
**When** a `capacity_service.calculate_earliest_start()` meghívódik
**Then** összesíti az összes `active` státuszú munka összes fázisának `remaining_hours` értékét
**And** az anyagbeszerzési fázis `waiting_days`-ét átfolyási időként kezeli (nem von le napi munkaórát, csak napokat told)
**And** napi 6 munkaórával és hétfő–péntek munkanapokkal számol
**And** a számítás ≤1 másodpercen belül elvégzi legfeljebb 20 aktív munkánál
**And** a `capacity_service.py` az egyetlen fájl, ahol kapacitáslogika él — más service nem számol határidőt
**And** a `tests/test_capacity_service.py` lefedi: 0 munka (ma), 1 munka, párhuzamos munkák, anyagbeszerzési várakozás eseteit

### Story 3.3: Időnaplózás és hátralévő becslés módosítása

Mint Edit,
Szeretném nap végén gyorsan rögzíteni, mennyit dolgoztam egy munkán, és frissíteni a hátralévő becsült időt,
Azért hogy a kapacitásszámítás mindig a valós állapotot tükrözze.

**Acceptance Criteria:**

**Given** egy aktív munka ki van jelölve a bal listán
**When** a jobb panel (IdőNaplóPanel) betölt
**Then** az "Ma eltöltött idő (óra)" mező automatikusan fókuszba kerül
**And** a hátralévő becslés mező szerkeszthető és az aktuális `remaining_hours` értékét mutatja
**And** a befejezési dátum mező csak olvasható, automatikusan frissül a hátralévő becslés változásakor
**When** az Enter billentyűt vagy a "Rögzítés" gombot használom
**Then** a `time_service.py` `log_time()` metódusa menti az `actual_hours` értéket és frissíti a `remaining_hours`-t
**And** "✓ Rögzítve" zöld visszajelzés jelenik meg a gomb mellett, 2 másodperc után eltűnik
**And** a bal listán a munka hátralévő órája és határideje azonnal frissül
**And** negatív vagy nem szám bevitelnél piros keret jelenik meg az input mezőn + szöveges magyarázat: "Az időnek pozitív számnak kell lennie"

### Story 3.4: Automatikus dominófrissítés csúszás esetén

Mint Edit,
Szeretném hogy ha egy munka becsült ideje megváltozik, a rendszer automatikusan frissítse az összes többi munka tervezett befejezési dátumát,
Azért hogy időben értesíthessem az ügyfeleket, ha valamelyik határidő veszélybe kerül.

**Acceptance Criteria:**

**Given** legalább két aktív munka létezik
**When** bármely munka `remaining_hours`-a megváltozik (időnaplózás, becslés módosítás, fázisléptetés)
**Then** a `capacity_service.recalculate_all()` automatikusan meghívódik
**And** az összes aktív munka tervezett befejezési dátuma újraszámolódik ≤1 másodpercen belül
**And** azok a munkák, amelyek befejezési dátuma megváltozott, a listán sárga bal csíkkal és sárga státusz-dot-tal jelennek meg (warning állapot)
**And** ha egy munka befejezési dátuma a korábban ígért határidő utánra kerül, piros bal csík és piros "⚠️" badge jelenik meg a soron (danger állapot)
**And** a dominófrissítés után az érintett sorokon sárga villánás látható

### Story 3.5: Anyagbeszerzési fázis várakozási idő kezelése

Mint Edit,
Szeretném az anyagbeszerzési fázishoz várakozási napokat megadni,
Azért hogy a rendszer reálisan számoljon az anyag megérkezéséig eltelt idővel, és ne vonja le azt a napi munkakapacitásomból.

**Acceptance Criteria:**

**Given** egy munka anyagbeszerzés fázisban van
**When** a részlet panelen módosítom a "Várakozási napok" mezőt
**Then** a `waiting_days` érték elmentődik a `WorkPhase` modellben
**And** a kapacitáskalkulátor a `waiting_days`-t átfolyási időként kezeli: annyi munkanappal tolja a soron következő fázis kezdetét, de nem von le napi 6 órás kapacitást
**And** a befejezési dátum azonnal frissül a változtatás után
**And** a dominófrissítés az összes többi munkára is lefut

### Story 3.6: Dashboard főnézet — KapacitásBanner és csúszásjelzés

Mint Edit,
Szeretném hogy az alkalmazás megnyitásakor azonnal lássam a legkorábbi vállalható dátumot és az összes fontos kapacitásinformációt egyetlen pillantással,
Azért hogy reggel 3 másodperc alatt meglegyen a válasz, ha valaki határidőt kér.

**Acceptance Criteria:**

**Given** az alkalmazás megnyílik és nincs munka kijelölve
**When** a jobb részlet panel a dashboard nézetet mutatja
**Then** a KapacitásBanner a panel tetején jelenik meg: nagy félkövér legkorábbi vállalható dátum (`#7C5C3E` tölgyfa-barna, 18px), "X munkanap múlva" felirat, vizuális terheléscsík, összesített hátralévő óra
**And** a KapacitásBanner 3 állapotot mutat vizuálisan: szabad (zöld tónus), részben telített (narancsárga), teli (piros tónus)
**And** a bal listán minden aktív munka mutatja: aktuális fázisát, hátralévő óráját, tervezett befejezési dátumát
**And** a csúszásban lévő munkák (warning/danger) a lista tetejére kerülnek, vizuálisan elkülönülnek
**And** az alkalmazás hidegindítása ≤3 másodpercen belül megtörténik
**And** a dashboard betöltése ≤1 másodpercen belül megjelenik legfeljebb 20 aktív munkánál

---

## Epic 4: Pótmunkák, árajánlat és adatbiztonság

Edit pótmunka-tételeket adhat meglévő munkákhoz, nyomtatható/PDF árajánlatot generálhat, megtekintheti a becsült vs. tényleges idő összefoglalót, és egy gombnyomással biztonsági mentést készíthet.

### Story 4.1: Pótmunka hozzáadása meglévő munkához

Mint Edit,
Szeretném meglévő munkához pótmunka-tételeket hozzáadni,
Azért hogy az előre nem látott extra munkák bekerüljenek a kapacitásszámításba és ne csússzon el a többi munka határideje észrevétlenül.

**Acceptance Criteria:**

**Given** egy aktív munka részlet panelje nyitva van
**When** a "+ Pótmunka" gombra kattintok
**Then** egy beviteli mező jelenik meg: pótmunka leírása és becsült ideje (óra, float)
**And** mentés után a pótmunka megjelenik a munka részletei között tételként
**And** a `ExtraWorkItem` SQLAlchemy modell (`models/extra_work_item.py`) tartalmazza: `id`, `work_order_id`, `description`, `estimated_hours`, `created_at` mezőket
**And** a `work_order_service.py` `add_extra_work_item()` metódusa menti a tételt és növeli az adott munka `remaining_hours` összesítését
**And** a dominófrissítés (`capacity_service.recalculate_all()`) automatikusan lefut
**And** a bal listán a munka hátralévő órája és határideje azonnal frissül

### Story 4.2: Árajánlat generálása és adatainak rögzítése

Mint Edit,
Szeretném egy munkához nyomtatható árajánlatot generálni az ügyfél adataival, a munka leírásával, az anyagköltséggel, a munkadíjjal és a vállalt határidővel,
Azért hogy az ügyfeleknek gyorsan, professzionálisan tudjak ajánlatot adni 15 percen belül.

**Acceptance Criteria:**

**Given** egy munka ki van jelölve
**When** az "Árajánlat" gombra kattintok
**Then** az árajánlat oldal (`pages/quote_page.py`) betölt az ügyfél adataival és a munka leírásával előre kitöltve
**And** manuálisan megadható az anyagköltség (Ft, float) és a munkadíj (Ft, float)
**And** a vállalt határidő mező automatikusan a rendszer által javasolt legkorábbi befejezési dátummal töltődik fel, de szerkeszthető
**And** a `quote_service.py` `create_quote()` metódusa `(bool, str | None)` visszatéréssel menti az árajánlat adatait
**And** a mentett árajánlat adatai visszatölthetők (a munka korábban generált árajánlatai megtekinthetők)

### Story 4.3: Árajánlat nyomtatása és PDF mentése

Mint Edit,
Szeretném az árajánlatot kinyomtatni vagy PDF-ként menteni,
Azért hogy az ügyfélnek átadhassam vagy e-mailben elküldhessem.

**Acceptance Criteria:**

**Given** az árajánlat adatai ki vannak töltve
**When** a "Nyomtatás" gombra kattintok
**Then** a böngésző natív nyomtatási párbeszédablaka nyílik (Ctrl+P ekvivalens), a rendszer alapértelmezett nyomtatójára küldve
**And** a nyomtatási nézet tartalmazza: ügyfél neve és elérhetősége, munka leírása, anyagköltség, munkadíj, összesen, vállalt határidő, dátum
**And** a "PDF mentése" gomb a böngésző "Mentés PDF-ként" opcióját használja — nincs külön Python könyvtár szükséges
**And** a nyomtatási nézet tiszta, logó/fejléc nélküli, olvasható formátumú

### Story 4.4: Lezárt munkák — becsült vs. tényleges idő összefoglaló

Mint Edit,
Szeretném lezárt munkáimnál összehasonlítani a becsült és tényleges munkaórákat,
Azért hogy a jövőbeli becsléseimet egyre pontosabbá tegyem a tapasztalataim alapján.

**Acceptance Criteria:**

**Given** a "Lezárt munkák" szekción vagyok és van lezárt munka
**When** egy lezárt munkára kattintok
**Then** a részlet panelen megjelenik minden fázis becsült (`estimated_hours`) és tényleges (`actual_hours`) ideje egymás mellett
**And** a különbség vizuálisan is jelzett: zöld ha kevesebbet töltött, narancs/piros ha többet
**And** a `history_page.py` valósítja meg ezt a nézetet a `work_order_service.get_closed_orders()` adatai alapján

### Story 4.5: Biztonsági mentés egy gombnyomással

Mint Edit,
Szeretném az adatbázisomat egyetlen gombnyomással egy általam megadott mappába másolni,
Azért hogy az összes rögzített adatom biztonságban legyen, még ha a gép meghibásodna is.

**Acceptance Criteria:**

**Given** a "Biztonsági mentés" szekción vagyok
**When** a "Mentés most" gombra kattintok
**Then** egy fájlböngésző ablak nyílik a célmappa kiválasztásához
**And** a `utils/backup.py` `backup_database()` metódusa `shutil.copy2()`-vel másolja az SQLite fájlt a kiválasztott mappába
**Given** a mentés sikeresen befejeződött
**When** a másolás kész
**Then** NiceGUI toast értesítés jelenik meg: "Mentés kész" — 3 másodperc után eltűnik
**Given** a mentés sikertelen (pl. a meghajtó nem elérhető)
**When** hiba történik
**Then** NiceGUI toast értesítés jelenik meg a hiba leírásával — a `(bool, str | None)` visszatérési minta jelzi a státuszt
**And** az alkalmazás nem omlik le sikertelen mentésnél
