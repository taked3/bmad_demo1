---
stepsCompleted: [step-01-init, step-02-discovery, step-02b-vision, step-02c-executive-summary, step-03-success, step-04-journeys, step-05-domain, step-06-innovation, step-07-project-type, step-08-scoping, step-09-functional, step-10-nonfunctional, step-11-polish, step-12-complete]
inputDocuments: ["_bmad-output/planning-artifacts/product-brief-bmad_demo1.md"]
workflowType: 'prd'
briefCount: 1
researchCount: 0
brainstormingCount: 0
projectDocsCount: 0
classification:
  projectType: desktop_app
  domain: trade business management (solo-use)
  complexity: medium-high
  projectContext: greenfield
---

# Product Requirements Document - bmad_demo1

**Author:** Edit
**Date:** 2026-03-26

## Executive Summary

Az Asztalos Munkanyilvántartó egy Windows asztali alkalmazás egyéni asztalos vállalkozók számára. Egyetlen, központi problémát old meg: a vállalkozó mindig tudja, mikor tudja elfogadni a következő munkát — anélkül, hogy fejből kellene becsülnie az aktív munkákon még hátralévő időt. Az alkalmazás helyi gépen fut, internet-kapcsolat és előfizetés nélkül. Egyetlen célfelhasználó: Edit, a solo asztalos vállalkozó, aki napi 6 órát dolgozik a műhelyben, hétfőtől péntekig.

A rendszer az összes aktív munka fázisait és hátralévő becsült munkaidejét összesíti, majd napi 6 munkaórával elosztva meghatározza a legkorábbi reálisan vállalható határidőt. Ha egy munka csúszik, a módosított becslés automatikusan frissíti az összes többi munka tervezett indulási és befejezési dátumát. Az árajánlatkészítés mellékfunkció — a rendszer magja a kapacitásláthatóság.

### What Makes This Special

**Differenciáló:** A piacon elérhető szoftverek (Jobber, Tradify) szervizmunkákra — ismétlődő kiszállásokra — épültek, nem műhelyalapú gyártásra. Az INNERGY asztalos ERP nagyvállalati méretezésű. Az Excel-alapú megoldásokból hiányzik minden kapacitáslogika. Ez az alkalmazás az egyetlen, amely a kézműves asztalos valódi munkamódszeréhez — párhuzamos, fázisalapú, becslés-vezérelt — igazodik.

**Core insight:** A solo kézműves vállalkozó szűk keresztmetszete saját ideje. A kapacitás valós idejű láthatósága meghatározza, mikor tud reálisan vállalni — ez az az egyetlen adat, amelyet ma semmilyen eszköz nem ad meg számára.

## Project Classification

- **Projekt típus:** Desktop alkalmazás (Windows natív, offline, SQLite)
- **Domain:** Kézműves kisvállalkozás-menedzsment (solo-use trade tool)
- **Komplexitás:** Közepes-magas *(kapacitás-allokáció és párhuzamos munkakezelés üzleti logikája)*
- **Projekt kontextus:** Zöldmezős

## Success Criteria

### Felhasználói siker

- **Egyre pontosabb határidők:** Az alkalmazás akkor sikeres, ha a felhasználó egyre ritkábban kénytelen módosítani a vállalt határidőt — mert az első, kapacitásalapú becslés egyre közelebb kerül a valósághoz. Ez a siker önmagát erősítő: minél rendszeresebb a használat és az időnaplózás, annál pontosabbak a jövőbeli becslések.
- **Napi aktív használat:** Az alkalmazás minden munkanapot nyit és zár — nem hetente egyszer, hanem rutinszerűen.
- **Árajánlat-idő csökkentése:** A jelenlegi 30–60 perces folyamat 15 perc alá rövidül.

### Üzleti siker

- **"Megérte megcsinálni" pillanat:** Az első alkalom, amikor egy ügyfélnek az alkalmazás alapján adott határidőt a felhasználó tartja.
- **Nulla elveszett adat:** A munkák teljes rögzített előzménye elérhető az alkalmazásból.

### Technikai siker

- Az alkalmazás stabil, offline üzemképes, helyi SQLite adatbázissal.
- Biztonsági mentés egy gombnyomással megadott mappába (pl. pendrive, OneDrive-mappa).

### Mérhető eredmények

- Határidő-tartási arány javul az első 3 hónap folyamán.
- Árajánlat összeállításának ideje: <15 perc.
- Napi rendszeres használat az első héttől.

## User Journeys

### 1. Edit napi reggeli rutinja — a kapacitásláthatóság pillanata

**Persona:** Edit, egyéni asztalos vállalkozó. Egyedül vezeti a vállalkozást, napi 6 órát dolgozik a műhelyben hétfőtől péntekig. Jelenleg fejből vagy Excelből becsüli a határidőket.

**Nyitójelenet:** Edit reggel 7:30-kor beindítja a laptopot, mielőtt kimegy a műhelybe. Megnyitja az alkalmazást. A főképernyőn azonnal látja: 3 aktív munka, összesen 14 óra hátralévő becsült idő, a legkorábbi szabad kezdési dátum egy új munkára: április 3.

**Fordulópont:** Csenget a telefon. Új ügyfél, konyhafrontra kér árajánlatot. Edit megnézi a képernyőt — április 3. "Legkorábban április 3-án tudok kezdeni, kb. egy hét gyártással számolj, április 10-re kész lehet." Lerakja a telefont. Nincs fejben számolgatás, nincs találgatás.

**Megoldás:** Délután visszaül: a konyhai munka anyaga megjött, átrakja "gyártás" fázisba, frissíti a hátralévő becsült időt. A rendszer automatikusan újraszámolja — a többi munka tervezett befejezési dátuma is frissül.

**Felfedett követelmények:** dashboard főnézet, kapacitásalapú határidő-javaslat, fázis-frissítés, automatikus dátumfrissítés az összes aktív munkán.

---

### 2. Edit — csúszó munka és dominóeffektus (edge case)

**Nyitójelenet:** Edit pénteken délután rájön, hogy a gardrób ajtajának furnérja nem jött meg időben — a szállító csak jövő héten tud szállítani. Ez 3 napnyi csúszást jelent ennél a munkánál.

**Fordulópont:** Megnyitja az alkalmazást, megkeresi a gardrób munkát, belép az "anyagbeszerzés" fázisba, és módosítja a várakozási időt: +3 munkanap. A rendszer azonnal újraszámolja az összes többi munkát. Az egyik következő munka — a bejárati ajtó, amelynek határidejét 2 hete közölte az ügyféllel — most 2 nappal később végezne.

**Megoldás:** Tudja, hogy most kell szólni, nem a végén. Felhívja az ügyfelet: "Az anyag késik, a befejezés valószínűleg csütörtök helyett szombat lesz." Az ügyfél értékeli, hogy időben szól. A rendszer nem oldotta meg a csúszást — de láthatóvá tette, és időt adott reagálni.

**Felfedett követelmények:** hátralévő becslés módosítása fázisonként, automatikus dominófrissítés az összes érintett munkán, megváltozott határidejű munkák kiemelése a főnézeten.

### Journey Requirements Summary

| Utazás | Kulcsmomentum | Felfedett képességek |
|---|---|---|
| Napi rutin – siker | Azonnal tudja a legkorábbi vállalható határidőt | Dashboard, kapacitásjavaslat, fáziskövetés, automatikus újraszámítás |
| Csúszó munka – edge case | Dominófrissítés, időben szólhat az ügyfélnek | Becslés módosítás, automatikus frissítés, érintett munkák kiemelése |

## Desktop Alkalmazás Specifikus Követelmények

### Projekt típus áttekintés

Windows natív asztali alkalmazás, egyfelhasználós, teljesen offline működéssel. Nincs cloud komponens, nincs bejelentkezés, nincs előfizetés. Az adatok kizárólag a helyi gépen tárolódnak.

### Platformtámogatás

- **Támogatott platform:** Windows (kizárólag)
- **Mac / Linux:** nem szükséges, nem tervezett
- **Minimális Windows verzió:** Windows 10+

### Frissítési stratégia

- **Mechanizmus:** Manuális frissítés — a felhasználó tölti le és telepíti az új verziót
- **Auto-update:** nem szükséges
- **Visszafelé kompatibilitás:** az adatbázis-séma verzióváltáskor migrációt igényelhet (implementációs döntés)

### Rendszerintegráció

- **Fájlrendszer:** az alkalmazás olvashat és írhat megadott mappába (biztonsági mentés exportálása, pl. pendrive vagy OneDrive-mappa)
- **Nyomtató:** az alkalmazás a rendszer alapértelmezett nyomtatójára küld nyomtatási feladatot (árajánlat nyomtatása); PDF-mentés támogatott alternatívaként

### Offline működés

- **Teljes offline:** az alkalmazás internet-kapcsolat nélkül, önállóan működik
- **Adattárolás:** helyi SQLite adatbázis a felhasználó gépén
- **Nincs:** cloud szinkron, felhasználói fiók, bejelentkezés, telemetria

### Implementációs megfontolások

- A biztonsági mentés = adatbázisfájl másolása megadott célmappába (egyszerű fájlmásolás)
- A PDF-generálás helyi könyvtárral valósítható meg (pl. rendszer nyomtatóra küldés vagy PDF-writer)
- Az alkalmazás telepítője standard Windows installer legyen (pl. MSIX vagy Inno Setup)

## Project Scoping & Phased Development

### MVP Stratégia

**Megközelítés:** Problem-solving MVP — a legkisebb releaselhető egység, amely a kapacitásláthatóság problémát megoldja egyetlen felhasználó számára.

**Erőforrás-igény:** Solo fejlesztés, Windows asztali tapasztalattal.

### MVP Funkciókészlet (1. fázis)

**Támogatott alaputak:**
- Edit napi rutinja: aktiválja az alkalmazást, azonnal látja a kapacitásállapotot, új munkának határidőt mond
- Edit csúszó munka kezelése: módosítja a becsült időt, a rendszer frissíti az összes érintett munkát

**Kötelező képességek:**
- Ügyfélnyilvántartás (név, elérhetőség)
- Munkák teljes életciklus-kezelése fázisokkal (felmérés → árajánlat/tervezés → anyagbeszerzés → gyártás → kiszállítás)
- Munka státuszok: aktív, felfüggesztett, lezárt, lemondott
- Fázisonkénti időnaplózás és hátralévő becslés módosítása
- Kapacitásalapú határidő-javaslat (6 óra/nap, hétfő–péntek, párhuzamos munkák figyelembevételével)
- Automatikus dominófrissítés csúszás esetén
- Pótmunkák tételként meglévő munkán belül
- Nyomtatható / PDF árajánlat
- Státusz-összefoglaló dashboard (főnézet)
- Helyi SQLite adatbázis + biztonsági mentés egy gombnyomással

### Post-MVP Funkciók (2. fázis)

TBD — kizárólag az MVP tapasztalatai alapján kerül meghatározásra.

### Kockázatcsökkentési Stratégia

**Technikai kockázat:** A kapacitáskalkulátor logikája (párhuzamos munkák, napi 6 óra elosztása) a legkomplexebb rész — elsőként prototipizálni és validálni javasolt.
**Piaci kockázat:** Minimális — egyetlen ismert felhasználó, konkrét, validált igény.
**Erőforrás kockázat:** Ha szükséges, az árajánlat-generálás kihagyható az első belső tesztverzióból.

## Functional Requirements

### Ügyfélkezelés

- FR1: A felhasználó létrehozhat új ügyfelet (név, elérhetőség)
- FR2: A felhasználó szerkesztheti egy meglévő ügyfél adatait
- FR3: A felhasználó megtekintheti egy ügyfél összes munkáját

### Munka Életciklus-kezelés

- FR4: A felhasználó létrehozhat új munkát (ügyfélhez rendelve, leírással)
- FR5: A felhasználó előrehaladhat a munka következő fázisába (felmérés → árajánlat/tervezés → anyagbeszerzés → gyártás → kiszállítás)
- FR6: A felhasználó visszaállíthat egy munkát korábbi fázisba
- FR7: A felhasználó felfüggeszthet egy aktív munkát (ügyfél vár, anyag nem érkezett)
- FR8: A felhasználó lezárhat egy befejezett munkát
- FR9: A felhasználó lemondottnak jelölhet egy munkát (ügyfél visszalépett; a munka kikerül az aktív kapacitásból, de az előzmény megmarad)
- FR10: A felhasználó megtekintheti az összes aktív, felfüggesztett, lezárt és lemondott munkát

### Idő- és Kapacitáskezelés

- FR11: A felhasználó megadhat tervezett időt minden fázishoz munka létrehozásakor
- FR12: A felhasználó naplózhatja a ténylegesen eltöltött időt fázisonként
- FR13: A felhasználó módosíthatja egy fázis hátralévő becsült idejét bármikor
- FR14: A rendszer összesíti az összes aktív munka hátralévő becsült idejét
- FR15: A rendszer kiszámolja a legkorábbi reálisan vállalható kezdési dátumot egy új munkához (napi 6 munkaóra, hétfő–péntek alapján)
- FR16: A rendszer automatikusan frissíti az összes aktív munka tervezett befejezési dátumát, ha bármely munka becsült ideje változik

### Anyagbeszerzési Fázis

- FR17: A felhasználó megadhat várakozási időt az anyagbeszerzési fázishoz
- FR18: A rendszer a várakozási időt átfolyási időként kezeli a kapacitástervezésben (nem von le napi munkaórát)

### Pótmunkák

- FR19: A felhasználó hozzáadhat pótmunka-tételt meglévő munkához
- FR20: Pótmunka hozzáadása növeli az érintett munka hátralévő becsült idejét
- FR21: Pótmunka hozzáadása automatikusan frissíti az érintett és az összes többi munka tervezett dátumait

### Árajánlat

- FR22: A felhasználó generálhat árajánlatot egy munkához (ügyfél neve, munka leírása, anyagköltség, munkadíj, vállalt határidő)
- FR23: A felhasználó megadhatja az anyagköltséget és munkadíjat manuálisan az árajánlathoz
- FR24: A felhasználó kinyomtathatja az árajánlatot a rendszer nyomtatójára
- FR25: A felhasználó elmentheti az árajánlatot PDF formátumban

### Dashboard és Összefoglalók

- FR26: A felhasználó megtekintheti az összes aktív munka aktuális fázisát, hátralévő idejét és tervezett befejezési dátumát egyetlen főnézeten
- FR27: A rendszer vizuálisan jelzi a megváltozott határidejű munkákat a főnézeten
- FR28: A felhasználó megtekintheti a becsült vs. tényleges idő összefoglalót lezárt munkáknál

### Adat és Biztonság

- FR29: Az alkalmazás helyi SQLite adatbázisban tárolja az összes adatot
- FR30: A felhasználó exportálhatja / másolhatja az adatbázist megadott mappába egy gombnyomással (biztonsági mentés)

## Non-Functional Requirements

### Teljesítmény

- A kapacitásszámítás (határidő-javaslat frissítése) bármely adat módosítása után 1 másodpercen belül megjeleníti az eredményt
- Az alkalmazás hidegindítása (adatbázis betöltéssel) 3 másodpercen belül megtörténik
- A dashboard főnézet betöltése legfeljebb 20 aktív munka esetén is 1 másodpercen belül megjelenik

### Megbízhatóság és Adatintegritás

- Az alkalmazás nem veszíthet el rögzített adatot rendellenes leállás (crash, áramszünet) esetén — minden mentés tranzakció-biztos legyen
- A biztonsági mentés (adatbázis másolás) sikeres vagy sikertelen eredményt jelez a felhasználónak
- Az alkalmazás hibásan megadott adatok esetén (pl. negatív időérték) érthetően jelzi a problémát és nem omlik le

### Használhatóság

- Az alkalmazás telepítő nélkül is futtatható legyen (portable opció), vagy standard Windows telepítővel rendelkezzen
- Az alkalmazás nem igényel adminisztrátori jogot a futtatáshoz, csak a telepítéshez
