---
title: "Termékbrief: Asztalos Munkanyilvántartó"
status: "draft"
created: "2026-03-26"
updated: "2026-03-26"
status: "final"
inputs: ["felhasználói interjú (Edit)", "piackutatás – trades software landscape 2026"]
---

# Termékbrief: Asztalos Munkanyilvántartó

## Összefoglaló

Az egyéni asztalos vállalkozások ma vagy papíron, vagy Excelben tartják nyilván munkáikat — és egyik sem mondja meg, hogy a következő megrendelés mikor vállalható el. Az Asztalos Munkanyilvántartó egy Windows asztali alkalmazás, amely végigköveti a munkák teljes életciklusát a beérkezéstől a kiszállításig, fázisonként naplózza a ráfordított és hátralévő időt, és ebből mindig kiszámolja a legkorábbi reálisan vállalható határidőt. Nincs több találgatás, nincs csúszásból fakadó ügyfélharagos telefonhívás — csak tiszta átláthatóság arról, hol tart a munka és mikor lesz kész a következő.

## A probléma

Egy egyéni asztalos vállalkozó naponta egyensúlyoz több párhuzamos munkán. Van, amelyik a tervezőasztalon áll, van, amelyikhez az anyag még nem érkezett meg, van, amelyiket a műhelyben gyártják, és van, amelyikhez épp ki kell szállítani. Közben csenget a telefon: új megrendelő, határidőt kér.

Mi történik ilyenkor? A vállalkozó fejből becsli, hány hét van még a meglévő munkákból, hozzáad egy kis tartalékot, és mond egy dátumot — amelyet aztán néha nem tud tartani. A csúszás oka nem a lustaság, hanem az, hogy **nincs eszköz, amely átláthatóan összesítené a vállalt kapacitást.**

A meglévő szoftveres megoldások (Jobber, Tradify, stb.) szervizmunkákra — ismétlődő kiszállásokra — épülnek, nem műhely-alapú gyártásra. Az egyetlen asztalos-specifikus ERP (INNERGY) több tíz alkalmazottra és CNC-gépekre tervezett. Az egyéni kézműves asztalos számára nincs megfelelő eszköz — így marad az Excel, vagy a papír.

**A status quo ára:** elveszített megrendelések (ha irreálisan sok munkát vállal valaki), sérült ügyfélbizalom (ha csúszik a határidő), és rengeteg adminisztrációs idő (árajánlat összerakása, állapot nyomon követése külön fájlokban).

## A megoldás

Az Asztalos Munkanyilvántartó egy helyi Windows asztali alkalmazás, amely hat kulcsterületen old meg valós problémát:

**1. Munkák életciklus-kezelése**
Minden munka rögzítésétől a kiszállításig halad a következő fázisokon át, amelyek mindegyikéhez tervezett és tényleges idő tartozik:

- Felmérés
- Árajánlat / tervezés
- Anyagbeszerzés (várakozási idő)
- Műhelymunka (gyártás)
- Kiszállítás + helyszíni összeszerelés

**2. Kapacitásalapú határidő-javaslat**
A rendszer összesíti az összes aktív munkán még hátralévő becsült időt, és napi 6 munkaórával (hétfőtől péntekig) elosztva megmondja: az új munka **legkorábban mikor kezdhető el**, és az adott munkára tervezett idővel számolva **mikor lesz realisztikusan kész**. A modell azzal számol, hogy egy időben több munkán is lehet párhuzamosan haladni (pl. az egyik munkán ragasztó szárad, miközben a másikon folyik a gyártás) — a rendszer a teljes napi szabad kapacitást osztja el az összes aktív munka között. Ez az egyetlen funkció, amely értékben felülmúl bármely jelenlegi alternatívát.

**3. Tényleges idő naplózása és becslés-korrekció**
Fázisonként lehet rögzíteni, mennyi időt töltöttek el eddig, és módosítani a még hátralévő becsült időt. Ha egy munka csúszik, a becsült hátralévő idő változása automatikusan frissíti az összes többi munka tervezett indulási és befejezési dátumát.

**4. Nyomtatható árajánlat**
Az ügyfélnek kinyomtatható árajánlatot lehet generálni, amely tartalmazza: ügyfél neve, munka leírása, anyagköltség, munkadíj, vállalt határidő. Az anyagköltséget manuálisan kell megadni (a rendszer nem számolja ki).

**5. Pótmunkák kezelése**
Meglévő munkához kiegészítő munkát lehet hozzáadni tételként — ez növeli az árajánlatot és a hátralévő becsült időt, így a kapacitásszámítás automatikusan frissül.

**6. Státusz összefoglaló dashboard (főnézet)**
Ez az alkalmazás elsődleges felülete: egyetlen képernyőn látható az összes aktív munka aktuális fázisa, hátralévő becsült ideje és tervezett befejezési dátuma, továbbá az összesített kapacitás-terhelés idővonala. Vizuálisan mutatja, mikor van a következő szabad „ablak" új munka befogadásához — ez az az érték, ami fejből soha nem látható. Lezárt munkáknál a rendszer megjeleníti a becsült vs. tényleges idő összefoglalót, amely segít a jövőbeli becslések pontosításában.

## Mitől különböző ez?

| Megközelítés | Létező alternatívák | Ez a termék |
|---|---|---|
| **Célcsoport** | Csapatok, szervizmunkák | Solo kézműves asztalos |
| **Kapacitástervezés** | Nincs, vagy naptár-alapú | Fázis-szintű hátralévő idő alapján |
| **Határidő-javaslat** | Nincs | Automatikus, kapacitás alapján |
| **Pótmunkák** | Új munkaként kell felvenni | Meglévő munkán belüli tétel |
| **Platform** | SaaS, előfizetés, cloud | Offline Windows desktop, helyi adat |
| **Ár** | $20–$150/hó | Egyszeri, olcsó |

Az egyetlen valódi versenytárs az Excel — amelynek semmi hasonló logikája nincs.

## Kiszolgált felhasználó

**Edit, egyéni asztalos vállalkozó.** Egyedül vezeti a vállalkozást — ő méri fel a munkákat, készíti az árajánlatokat, ő gyárt a műhelyben és ő szállít ki. Napi 6 órát dolgozik a műhelyen, hétfőtől péntekig. Jelenleg Excel-táblázatban vagy fejből tartja nyilván a munkákat. Meg akarja szüntetni azt az érzést, hogy „nem tudja, mikor mi lesz kész" — és szeretne egy tiszta, nyomtatható árajánlatot adni az ügyfeleinek.

**Siker számára:** nem kell többé fejből becsülnie a határidőt; az ügyfélnek azonnal tud reális dátumot mondani; tudja, melyik munkán hol tart, anélkül hogy keresgéljen.

## A siker mérőszámai

- **Napi aktív használat:** az alkalmazás minden munkanapot nyit és zár a felhasználó (nem csak hetente egyszer)
- **Határidő-tartás:** az összes kiszállított munka %-a, amely az ígért határidőn belül zárult — célzottan javulás a jelenlegi állapothoz képest
- **Árajánlat-idő:** az árajánlat összeállításához szükséges idő csökkenése (jelenleg becsülten 30-60 perc → célzottan <15 perc)
- **Nulla elveszett adat:** a munkák teljes rögzített előzménye elérhetővé válik az alkalmazásból

## Hatókör (első verzió)

**Tartalmazza:**
- Ügyfélnyilvántartás (név, elérhetőség)
- Munkák létrehozása, szerkesztése, fázis-kezelése
- Munka státuszok: aktív, felfüggesztett (ügyfél vár), lezárt
- Fázisonkénti tervezett idő, tényleges idő naplózása, hátralévő becslés módosítása
- Anyagbeszerzési fázis várakozási idővel
- Kapacitásalapú határidő-javaslat (6 óra/nap, hétfő–péntek)
- Párhuzamos munkavégzés támogatása (több aktív munka egyidejűleg)
- Pótmunkák tételként meglévő munkán belül
- Nyomtatható / PDF árajánlat generálása (ügyfél neve, leírás, anyagköltség, munkadíj, határidő; ÁFA bontás nélkül)
- Becsült vs. tényleges idő összefoglaló lezárt munkáknál
- Státusz-összefoglaló dashboard (főnézet)
- Helyi adatbázis (saját gép, SQLite)
- Egyszerű biztonsági mentés: adatbázis exportálása / másolása megadott mappába (pl. pendrive, onedrive-mappa) egy gombnyomással

**Nem tartalmazza (első verzióban):**
- Anyagköltség kiszámítása (ezt manuálisan adja meg a felhasználó)
- ÁFA / számlázás / pénzügyi modul
- Fizetős külső szolgáltatások vagy cloud-előfizetés
- Mobilos elérés
- Több felhasználó / csapatfunkciók
- Automatikus felhőszinkronizáció
- Sablonok korábbi munkák alapján (v2 funkció)

## Jövőkép

Ha az alkalmazás beválik, a következő természetes lépések:
- **Tanulási logika:** a rendszer a korábbi hasonló munkák tényleges idejéből javasol becsült időt az újabb munkákhoz
- **Automatikus biztonsági mentés** megadott mappába (pl. OneDrive, hálózati meghajtó) ütemezetten
- **Mobilos időnaplózás** (ha a műhelyben telefon is van kéznél)
- **Jövedelmezőségi riport:** munka lezárása után áttekintés — becsült vs. tényleges idő, becsült vs. tényleges anyagköltség
