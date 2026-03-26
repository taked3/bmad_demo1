---
stepsCompleted: [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14]
workflowStatus: complete
inputDocuments: ["_bmad-output/planning-artifacts/product-brief-bmad_demo1.md", "_bmad-output/planning-artifacts/prd.md"]
---

# UX Design Specification bmad_demo1

**Author:** Edit
**Date:** 2026-03-26

---

<!-- UX design content will be appended sequentially through collaborative workflow steps -->

## Executive Summary

### Projekt Vízió

Az Asztalos Munkanyilvántartó elsődleges értéke egyetlen mondat: **Edit mindig tudja, hol tart, és mikor fogy el a kapacitása.** Nem kell fejből becsülni, nem kell Excel-táblázatot frissíteni — az alkalmazás megnyitásakor azonnal látható a teljes helyzet.

### Célfelhasználók

**Edit — solo asztalos vállalkozó**
- Egyedül vezeti a vállalkozást, minden role az övé: felmérés, gyártás, kiszállítás
- Napi 6 munkaóra, hétfő–péntek; az appot reggel (műhely előtt) és este (nap végén) nyitja meg
- Jelenleg fejből vagy Excelből kezeli a határidőket
- Nem tech-szakember: az alkalmazásnak magától értetődőnek kell lennie
- Referencia stílus: Facebook — ismerős, letisztult, semmi felesleges

### Legfőbb Design Kihívások

1. **Az információ azonnal látható legyen** — A főnézet olvasható legyen egyetlen pillantással: mi van csúszásban, mi mikor határidős, mikor van szabad kapacitás. Nincsen mélyen rejtett adat.
2. **A csúszás vizuálisan kitűnik** — Ha egy munka csúszik, az nem egy szürke szöveg a listában, hanem egyből szembeötlő. Edit nem olvassa végig a listát — megpillantja a problémát.
3. **Minimális kattintás a napi rutinhoz** — Az időnapló frissítése és a fázisléptetés legyen gyors; Edit nem ráér felesleges kattintásokkal tölteni az idejét.

### Design Lehetőségek

1. **"Egy pillantás elegendő" főnézet** — A dashboard legyen az alkalmazás szíve: kapacitáscsík, aktív munkák sorban, a következő vállalható dátum kiemelve — minden egyszerre látható.
2. **Facebook-szerű ismerősség** — Listás, kártyaalapú nézet, bal oldali navigáció, tiszta fehér/szürke háttér; semmi meglepetés az elrendezésben.
3. **Proaktív csúszásjelzés** — Ha valamelyik munka hátralévő ideje nőtt és ez hatással van egy korábban ígért határidőre, az alkalmazás azt automatikusan kiemeli a főnézeten.

## Alaptapasztalat (Core User Experience)

### Meghatározó Élmény

Az alkalmazás értékét két pillanat hordozza:

**1. A "tudom a választ" pillanat** — Valaki felhív, határidőt kér. Edit ránéz a képernyőre, és 3 másodpercen belül megmondja: "Április 10." Nincs fejszámolás, nincs Excel. Ez az a pillanat, amely megmutatja, hogy megérte.

**2. Az esti 5 perces rutin** — Nap végén Edit leül, megnyitja az appot, és fázisonként beírja, mennyit dolgozott. Ez az egyetlen rendszeres "adatbeviteli" mozdulat — ennek kell a legzökkenőmentesebbnek lennie.

### Platform Stratégia

- **Windows asztali alkalmazás**, kizárólag — offline, helyi SQLite
- **Egér + billentyűzet** az elsődleges interakció; érintőképernyő nem releváns
- **Két használati mód:** reggel csak olvasás (dashboard), este aktív adatbevitel (időnaplózás)
- Nincs cloud, nincs bejelentkezés, nincs internet-függőség

### Súrlódásmentes Interakciók

- **Időnaplózás ≤ 3 kattintás:** Munka kiválasztása → fázis kiválasztása → óra beírása → kész. Semmi felesleges képernyő.
- **Dashboard azonnali olvashatósága:** Megnyitáskor azonnal látható a legkorábbi vállalható dátum — nem kell keresni, nem kell számolni.
- **Csúszásjelzés automatikusan** — Edit nem keres, az app megmutatja, ha valami figyelmet igényel.

### Kritikus Sikerpillanatok

1. **Első határidő-javaslat:** Az első alkalommal, amikor Edit az app alapján mond határidőt egy ügyfélnek — és azt tartja.
2. **Esti rutin kialakul:** Az app elég gyors és egyszerű ahhoz, hogy Edit minden este természetesen nyissa meg, ne csak hétvégén pótoljon.
3. **Csúszás korai felismerése:** Edit egy dominófrissítés alapján időben szól az ügyfélnek — nem katasztrófa hívással, hanem megelőző tájékoztatással.

### Élmény-elvek

1. **"Olvasni, nem keresni"** — A főnézet minden fontos információt megjelenít egyszerre; az adatért nem kell kattintani.
2. **"Az esti 5 perc elég"** — Az időnaplózás legyen a leggyorsabb interakció az appban.
3. **"A probléma előtted van, nem elrejtve"** — Csúszás, határidő-veszély mindig vizuálisan kiemelve, automatikusan.
4. **"Ismerős, nem lenyűgöző"** — Facebook-szerű elrendezés: semmi meglepetés, minden ott van, ahol várja.

## Kívánt Érzelmi Válasz

### Elsődleges Érzelmi Cél

**"Uralom és nyugalom"** — Edit úgy nyitja meg az alkalmazást, mint aki tudja, hogy a válasz ott lesz. Nincs szorongás, nincs keresgélés. A képernyő megmutatja, ami fontos — Edit dönt, és továbblép.

Ez az érzés a legfontosabb, mert a jelenlegi helyzet pontosan az ellentéte: bizonytalanság, találgatás, kapkodás határidők között.

### Érzelmi Utazás

| Pillanat | Kívánt érzés |
|---|---|
| Megnyitáskor | Azonnali áttekintés — "tudom, hol tartok" |
| Időnaplózás közben | Gyors és könnyű — "megvan, kész" |
| Csúszás észlelésekor | Korai figyelmeztetés, nem sokk — "még van időm reagálni" |
| Határidőt mondva ügyfélnek | Magabiztosság — "ezt tartani tudom" |
| Nap végén záráskor | Lezártság — "minden rögzítve, semmi a fejemben" |

### Elkerülendő Érzések

- **Túlterheltség** — Semmi felesleges információ, semmi zsúfolt képernyő; csak az kap helyet, ami döntéshez kell
- **Szorongás** — Hibaüzenetek ne legyenek fenyegetők; csúszásjelzés informál, nem riaszt
- **Elveszettség** — Egyértelmű navigáció, soha ne kelljen gondolkodni, hol van valami

### Érzelem–Design Kapcsolatok

- *Uralom és áttekintés* → A legfontosabb szám (legkorábbi vállalható dátum) a főnézet legkiemelkedőbb eleme
- *Nyugalom* → Visszafogott színhasználat; piros csak valódi figyelmeztetésnél, nem dekorációként
- *Gyorsaság* → Az időnaplózás inline szerkesztéssel, ne külön oldalon
- *Magabiztosság* → Megerősítő visszajelzés mentés után ("Rögzítve" — nem csend)
- *Lezártság* → Nap végén az esti rutin után a dashboard "rendezett" állapotot mutat

## UX Minta Elemzés és Inspiráció

### Inspiráló Termékek Elemzése

**Facebook — elsődleges referencia**

Edit napi szinten használja a Facebookot, ezért annak elrendezése és navigációs logikája ismerős és biztonságos. Nem kell tanulni az alkalmazást — a megszokott minták azonnal érthetők.

Átvehető elemek:
- **Fix bal oldali navigáció** — a fő szekciók (Munkák, Ügyfelek, Archívum) mindig láthatók, egy kattintással elérhetők
- **Fejlécsáv felul** — alkalmazásnév + elsődleges akció gomb (pl. "+ Új munka")
- **Listás tartalom terület** — sorokban megjelenő elemek, könnyen páztázható, sok fér ki egyszerre
- **Kártyaszerű kiemelés hover/aktív állapoton** — nem kártya alapú layout, de az aktív sor vizuálisan elkülönül

### Átvihető UX Minták

**Navigáció:**
- Bal oldali fix panel: Aktív munkák / Lezárt munkák / Ügyfelek / Biztonsági mentés
- Felső sáv: egyszerű, alkalmazásnév + globális akció

**Interakció:**
- Soronkénti lista a főnézeten — egy sor = egy munka, tömör, jól páztázható
- Kattintásra kinyíló részletpanel (Facebook-kommentek logikája: nem lapot vált, hanem kibővül)
- Inline időnaplózás: a soron belül szerkeszthető, nem nyit új oldalt

**Vizuális:**
- Fehér háttér, világosszürké sorelválasztók
- Minimális szín — szín csak státuszjelésre: narancsárga = figyelmet igényel, zöld = rendben, piros = csúszás

### Elkerülendő Anti-minták

- **Mélyen egymásba ágyazott alaloldalak** — Edit nem akar "visszagombot" nyomogatni; a munkák listája mindig egy kattintásra van
- **Modal ablakok halmozása** — egy feladat elvégzéséhez ne nyíljon egymás után több felugró ablak
- **Ikon-only navigáció** — szöveges felirat mindig legyen az ikonok mellett; Edit nem tanul meg ikonkészletet
- **Sűrű, apró betűs táblázat** — az Excel már megvan, az app ne azt utánozza

### Design Inspiráció Stratégia

| Megközelítés | Mit | Miért |
|---|---|---|
| **Átvesszük** | Bal fix nav + fejléccel | Ismerős Facebook-minta, nulla tanulási görbe |
| **Átvesszük** | Sorlista főnézet | Tömör, sok munka fér ki, könnyen páztázható |
| **Adaptáljuk** | Inline szerkesztés | Facebook kommentszerkesztés logikája → időnapló-bevitelre |
| **Elkerülünk** | Kártyárács layout | Kevesebb fér ki, felesleges vizuális súly |
| **Elkerülünk** | Többlépéses modal-folyamok | Felesleges súrlódás az esti rutinálnál |

## Design Rendszer

### Választott Megközelítés

**Technológia-független design elvek + Microsoft Fluent Design irányelvek**

Mivel a technológiai stack még nem eldöntött, a design specifikáció elveket és mintákat rögzít — nem egy konkrét UI könyvtárat. A fejlesztő a saját Windows-keretrendszeréhez (WPF, WinUI, Avalonia, Electron stb.) igazítja az implementációt.

**Ajánlott irányvonal implementációkor:** Microsoft Fluent Design System — ez a Windows 10/11 natív megjelenési nyelve, amellyel az alkalmazás nem tűnik idegen testnek a rendszerben, és az alap komponensek (gombok, beviteli mezők, listák) automatikusan ismerősek lesznek Edit számára.

### Döntés Indoklása

- **Ismerőség** — A Windows natív kontrollok és Fluent Design minták azok, amelyeket Edit már nap mint nap lát a gépén
- **Nulla tanulási görbe** — Nem kell egyedi UI-t megtanulni; a gombok, beviteli mezők, listák pontosan úgy működnek, ahogy várja
- **Fejlesztési sebesség** — Solo fejlesztőnél a natív/keretrendszer-alapú komponensek gyorsabbak, mint egyedi design system építése
- **Fünkciócentríkus** — Nincs szükség különleges vizuális identitásra; a feladat elvégzése a prioritás

### Design Tokenek és Elvek

**Színpaletta (elv):**
- Alapháttér: fehér / nagyon világosszürke (`#F5F5F5` vagy rendszer alapbertelmezett)
- Szöveg: sötétszürke (nem tiszta fekete — kevésbé fárasztó)
- Státuszjelés:
  - 🟢 Zöld — rendben, határidő tartható
  - 🟡 Narancsárga — figyelmet igényel, kis csúszás
  - 🔴 Piros — határidő veszélyben, azonnali cselekvés kell
  - ⚪ Szürke — függesztött / inaktív munka

**Tipográfia (elv):**
- Rendszer betűtípus (Segoe UI — Windows alapbertelmezett)
- Legalább 14px szövegtörzs — olvasható, nem apró
- Félkövér kiemelés csak valóban fontos adnál (határidő, összagesített kapacitás)

**Komponens elvek:**
- Natív Windows kontrollok előnyben — gomb, input, lista, scrollbar
- Egyedi komponens csak ott, ahol a natív nem elegendő (pl. kapacitáscsík a dashboardon)
- Minden interaktív elem min. 32px kattintható terület

### Egyedi Komponensek (ahol szükséges)

| Komponens | Leírás | Miért egyedi |
|---|---|---|
| Kapacitáscsík | Vizuális "töltöttségjelző" a dashboardon | Nincs natív megfelelője |
| Fázisjelző sor | Munka aktuális fázisát mutatja vizuálisan | Folyamat-specifikus |
| Csúszásjelző badge | Piros/narancsárga chip a listaelemen | Státuszra hangolt megjelenés |

## Meghatározó Élmény

### A Signature Interakció

> **"Megnézem a dashboardot, és azonnal tudom, hol tartok."**

Ez az alkalmazás szíve. Nem az adatbevitel — hanem az azonnali áttekintés. Az időnaplózás a dashboard értékét táplálja: minél rendszeresebben frissíti Edit, annál pontosabb a kapacitásszámítás, annál biztosabban mond határidőt.

### Jelenlegi Mentális Modell

Edit ma **fejből tartja nyilván** az időt — nincsen Excel, nincsen naplózási szokás. Ez kritikus tervezési implikáció:
- Nincsen meglevő habit, amelyre ráépíthetünk
- Az appnak kell megteremtenie az esti 5 perces rutint
- Ha az első 3 naplózás nehézkes, a szokás sosem alakul ki
- A rendszer értéke arányos a naplózás rendszerességével — ezt Edit-nek éreznie kell

### Meghatározó Élmény Mechanikája

**Az esti időnaplózás (leggyakoribb interakció):**

| Lépés | Mit csinál Edit | Mit lát / hall |
|---|---|---|
| **1. Indítás** | Megnyitja az appot | Dashboard azonnal látható — munkák listája |
| **2. Munka kiválasztása** | Kattint arra a munkára, amelyen aznap dolgozott | A sor kinyílik / kiemelődik inline |
| **3. Óra beírása** | Beírja: "ma X órát töltöttem" | Szám mező, fókuszban, azonnal gépelhető |
| **4. Hátralévő becslés** | Módosítja ha szükséges: "még Y óra van hátra" | Mellette automatikusan frissített befejezési dátum |
| **5. Mentés** | Enter vagy kattintás | "Rögzítve ✓" visszajelzés — dashboard frissül |

**Teljes idő:** < 60 másodperc munkánként · 3 munkánál < 3 perc összesen

### Sikerességi Feltételek

- Az első naplózás azonnali visszajelzést ad: a dashboard változik, a dátumok frissülnek
- Edit **látja a hatást** — a befejezési dátum frissülése megerősíti, hogy érdemes volt rögzíteni
- Ha egy nap kihagyja, a következő nap is könnyen bepótolható (dátum megadható)
- Nincs kötelező mező — ha nem tudja pontosan, becsülhet, és később módosíthat

### Visszajelzési Logika

- ✅ Sikeres rögzítés után: verde checkmark + frissített dashboard
- ⚠️ Ha a becslés módosítása határidő-csúszást okoz: sárga kiemelés az érintett munkákon
- 🔴 Ha egy munka határideje veszélybe kerül: piros badge a főnézeten — következő megnyitáskor rögtön látható

## Vizuális Design Alap

### Színrendszer

**Irányvonal: Meleg és kézműves** — törtfehér alapon meleg fa-tónusok, nem steril irodai megjelenés.

| Szerep | Szín | Leírás |
|---|---|---|
| **Háttér** | `#FAF7F2` | Törtfehér — meleg, nem hideg fehér |
| **Felszín (panel, sor)** | `#FFFFFF` | Tiszta fehér a tartalom területen |
| **Keret / elválasztó** | `#E8E0D5` | Meleg bézs-szürke |
| **Elsődleges akcentus** | `#7C5C3E` | Sötét tölgyfa-barna — gombok, kiemelések |
| **Másodlagos akcentus** | `#B8956A` | Világos fa — hover állapot, másodlagos elemek |
| **Szöveg elsődleges** | `#2C2420` | Mélybarna — nem tiszta fekete, melegebb |
| **Szöveg másodlagos** | `#7A6B5E` | Közepes barna — metadata, másodlagos info |
| **✅ Sikeres / rendben** | `#5A8A5A` | Tompított zöld |
| **⚠️ Figyelmeztetés** | `#C4873A` | Meleg narancsárga |
| **🔴 Csúszás / veszély** | `#B84040` | Tompított piros — nem riasztó, de látható |
| **⚫ Inaktív / függesztött** | `#A89E95` | Meleg szürke |

### Tipográfiai Rendszer

- **Betűtípus:** Segoe UI (Windows rendszer betűtípus) — nincs telepítési függőség
- **Alap szövegméret:** 14px — olvasható, nem apró
- **Sor magasság:** 1.5 — légies, nem zsúfolt
- **Hierarchia:**
  - H1 (főcím, pl. "Aktív munkák"): 20px, félkövér, `#2C2420`
  - H2 (szekciócím): 16px, félkövér, `#2C2420`
  - Törzs: 14px, normál, `#2C2420`
  - Metadata (dátum, fázis): 13px, normál, `#7A6B5E`
  - **Kiemelt szám** (pl. legkorábbi dátum a dashboardon): 18px, félkövér, `#7C5C3E`

### Térköz és Elrendezés

- **Alapegység:** 8px — minden térköz ennek többszöröse (8, 16, 24, 32px)
- **Sorok belső padding-ja:** 12px vertikálisan — elég levegős, de tömör lista
- **Bal oldali navigáció szélessége:** 200px fix
- **Tartalom terület:** a fennmaradó teljes szélesség
- **Minimum ablakméret:** 900×600px

### Elrendezési Elvek

- **Bal fix navigáció** + fejlécsáv felul + tartalom középen — Facebook-struktúra
- A lista sorok **alternáló háttér nélkül**, csak vékony elválasztóval — tisztaább
- **Hover állapot:** sor háttere `#F0EAE1` (meleg bézs kiemelés)
- **Aktív/kijelölt sor:** bal oldali 3px-es tölgyfa-barna csík + `#F5EEE6` háttér

### Akadálymentességi Szempontok

- Minden szín-szöveg kombináció minimum 4.5:1 kontraszt arány (WCAG AA)
- A státuszjelés soha nem csak színnel kommunikál — ikon vagy szöveg is kíséri
- Minimum 32px kattintható terület minden interaktív elemnél

## Design Irány Döntés

### Megvizsgált Irányok

6 design irányt vizsgáltunk meg:
1. Sötét oldalsáv + kinyíló sorok
2. Világos oldalsáv + egységes alap
3. Kompakt lista vizuális riasztással
4. Szélesebb oldalsáv kapacitás-infóval
5. Felső navigáció maximális tartalomszélességgel
6. Osztott nézet — lista + részletek egyszerre

### Választott Irány

**1-es + 6-os kombináció:** Sötét oldalsáv + osztott tartalom-nézet

### Design Döntés Indoklása

- **Sötét nav sáv:** Vizuálisan egyértelmű hierarchia nav és tartalom között; Facebook-logika, nulla tanulási görbe
- **Osztott nézet:** Az esti időnaplózás (leggyakoribb interakció) egy kattintással elvégezhető — lista bal oldalon, szerkeszthető részletek jobb oldalon, egyszerre látható
- **Meleg fa-tónusok mindkét területen:** Az alkalmazás ne irodai szoftvernek, hanem kézműves eszköznek érezze magát
- **Kapacitás-info a fejlécben:** A reggeli "ráolvasás" pillanata: megnyílik az app, az első másodpercben látható a legkorábbi vállalható dátum

### Implementációs Megközelítés

```
[Sötét oldalsáv 200px] | [Fejlécsáv: cím + dátum + "+ Új munka"]
                        | [Lista oszlop ~40%] | [Részlet panel ~60%]
```

- A lista oszlop mindig látható, scrollozható
- A jobb panel az éppen kijelölt munka részleteit mutatja: fázis-lépések, időbevitel, befejezési dátum
- Ha nincs kijelölt munka: a jobb panel a kapacitás-összestítőt mutatja (dashboard nézet)

## Felhasználói Útvonal Folyamatok

### 1. útvonal: Esti időnaplózás (napi rutin)

```mermaid
flowchart TD
    A([App megnyitása]) --> B[Dashboard: lista bal + kapacitás jobb]
    B --> C{Van figyelmet\nigénylő munka?}
    C -->|Igen — piros/sárga jelzés| D[Piros/sárga sor szembetűnik]
    C -->|Nem| E[Edit kattint az aznapi munkára]
    D --> E
    E --> F[Jobb panel: munka részletei megjelennek]
    F --> G[Időbeviteli mező fókuszba kerül]
    G --> H[Edit beírja: ma X órát töltöttem]
    H --> I{Hátralévő becslés\nmódosítása szükséges?}
    I -->|Igen| J[Módosítja a hátralévő órát]
    I -->|Nem| K[Enter / Rögzítés gomb]
    J --> K
    K --> L[✓ Rögzítve visszajelzés]
    L --> M[Bal listán frissül az adat\nJobb panelen új befejezési dátum]
    M --> N{Van még\ntöbbi munka?}
    N -->|Igen| E
    N -->|Nem| O([App bezárása — kész])
```

**Kulcsoptimalizációk:**
- A jobb panel az időbeviteli mezőre automatikusan fókuszál kattintás után — nem kell keresni
- Mentés után a lista és a dátum azonnal frissül — Edit látja a hatást
- Teljes rutin 3 munkánál: < 3 perc

---

### 2. útvonal: Csúszás kezelése — dominófrissítés

```mermaid
flowchart TD
    A([Edit észreveszi a csúszást]) --> B[Megnyitja az appot]
    B --> C[Dashboard: sárga/piros jelzés a listán]
    C --> D[Kattint az érintett munkára]
    D --> E[Jobb panel: fázis részletei]
    E --> F[Módosítja a hátralévő becsult időt\nvagy az anyagbeszerzés várakozási idejét]
    F --> G[Rögzítés]
    G --> H[Rendszer újraszámolja az összes munkát]
    H --> I{Más munka\nhatárideje változott?}
    I -->|Igen| J[Érintett munkák sárgán kiemelve a listán]
    I -->|Nem| K[Dashboard frissül — minden rendben]
    J --> L[Edit látja az érintett munkákat]
    L --> M{Szükséges\
ügyfelet értesíteni?}
    M -->|Igen| N[Edit felhívja az ügyfelet]
    M -->|Nem| K
    N --> K
    K --> O([Helyzet kezelve — időben])
```

**Kulcsoptimalizációk:**
- A dominófrissítés automatikus — Edit nem számol manuálisan
- Az érintett munkák vizuálisan elkülönülnek a listán — nem kell végigolvasni
- A rendszer informál, nem riaszt — Edit dönt, nem pánikol

---

### 3. útvonal: Új munka + határidő-javaslat (telefon közben)

```mermaid
flowchart TD
    A([Telefon: ügyfél határidőt kér]) --> B[Edit megnézi a fejléc-sávot]
    B --> C[Legkorábbi kezdés dátuma azonnal látható]
    C --> D{Elfogadja\na javasolt dátumot?}
    D -->|Igen — megmondja az ügyfélnek| E[Telefon után: + Új munka gomb]
    D -->|Kérdés van| F[Rákattint a kapacitás-összestítőre\na jobb panelen]
    F --> G[Részletes bontás: melyik munka mikor végez]
    G --> E
    E --> H[Új munka párbeszédablak:\nügyfél, leírás, fázisok, tervezett idők]
    H --> I[Mentés]
    I --> J[Munka megjelenik a listán\nKapacitás újraszámolva]
    J --> K([Kész — határidő rögzítve])
```

### Útvonal Minták

| Minta típusa | Megvalósítás |
|---|---|
| **Belépési pont** | Mindig a főlista — az app soha nem üres képernyővel nyit |
| **Navigációs minta** | Bal lista kattintás → jobb panel frissül (Master-Detail) |
| **Visszajelzési minta** | Minden mentés után inline "✓ Rögzítve" üzenet, 2mp után eltűnik |
| **Hibájelési minta** | Piros/sárga badge a listán — proaktív, nem modális riasztás |
| **Kilépési minta** | Nincs kötelező mentés gomb — az app folyamatosan ment |

## Komponens Stratégia

### Design Rendszerből Elérhető Komponensek

A platformtól függően ezek standard Windows / Fluent Design komponensként elérhetők — nem kell egyedileg megtervezni:

| Komponens | Felhasználás |
|---|---|
| Button (primary / secondary) | Rögzítés gomb, Fázist lép, + Új munka |
| TextInput / NumberInput | Időbevitel, keresés, szövegmezők |
| ListView sor | Munkák lista bal oldalon |
| ComboBox / DropDown | Ügyfél választó, fázis váltó |
| Dialog / Modal | Új munka létrehozás, megerősítés |
| Scrollbar | Lista görgetés |
| Label / TextBlock | Minden szöveg megjelenítés |
| ProgressBar | Kapacitáscsík alapja |

### Egyedi Komponensek

#### 1. KapacitásBanner

**Cél:** A legkorábbi vállalható dátum és a kapacitás-terhelés azonnali megjelenítése — a reggeli "ráolvasás" pillanatának fő eleme.

**Tartalom:** Dátum (nagy, félkövér, tölgyfa-barna) · "X munkanap múlva" felirat · Vizuális terheléscsík · Összesített óra

**Állapotok:**
- `szabad` — zöld tónus, "azonnal lehet kezdeni"
- `részben telített` — narancssárga tónus, "X nap múlva"
- `teli` — piros tónus, "legalább X hét múlva"

**Helye:** Jobb panel teteje, ha nincs munka kijelölve (dashboard nézet)

---

#### 2. MunkaListaSor

**Cél:** Egy aktív munka tömör megjelenítése a bal listán — státusszal, fázissal, határidővel.

**Tartalom:** Státusz-dot (színes kör) · Munka neve + ügyfél · FázisBadge · Hátralévő óra · Határidő dátum

**Állapotok:**
- `normal` — fehér háttér
- `hover` — `#F8F4EF` háttér
- `selected` — `#F5EEE6` háttér + bal oldali `#7C5C3E` csík (3px)
- `warning` — bal oldali `#C4873A` csík, sárga státusz-dot
- `danger` — bal oldali `#B84040` csík, piros státusz-dot
- `inactive` — szürkített szöveg, szürke státusz-dot

---

#### 3. FázisBadge

**Cél:** Munka aktuális fázisának vizuális jelzése a listán.

**Variánsok:** Felmérés · Tervezés · Anyagbeszerzés · Gyártás · Kiszállítás · Felfüggesztve

**Minden variáns:** saját háttérszín + szövegszín páros (meleg, de nem rikító)

---

#### 4. IdőNaplóPanel (jobb panel — aktív munka)

**Cél:** A leggyakoribb interakció — esti időrögzítés — home-ja. Kattintásra azonnal szerkeszthető, mentés után azonnal visszajelzést ad.

**Tartalom:**
- Munka neve + ügyfél (fejléc)
- Fázis-lépcsők (melyiken tart, melyek lezárva)
- Időbeviteli mező: "Ma eltöltött idő (óra)" — autofókusz
- Hátralévő becslés mező: frissíthető
- Befejezési dátum mező: csak olvasható, automatikusan frissül
- Rögzítés gomb + "Fázist lép" gomb
- Mentés visszajelzés: "✓ Rögzítve" (2mp, majd eltűnik)

**Állapotok:** `üres` · `szerkesztve` · `mentett` · `csúszás-figyelmeztetéssel`

---

#### 5. FázisLépcsőSor

**Cél:** Munka fázisainak vizualizálása a jobb panelen — hol tart, mi volt, mi jön.

**Tartalom:** 5 fázis függőleges sorban: ✓ kész · ▶ aktuális · ○ jövőbeli

**Állapotok:** `kész` (zöld, áthúzott) · `aktív` (barna, kiemelve) · `jövőbeli` (szürke)

---

#### 6. KapacitásRúd (mini-változat)

**Cél:** Tömör vizuális jelzés a listán vagy fejlécben: mennyi még a szabad kapacitás.

**Implementáció:** Töltöttségi sáv (`#E8E0D5` alap, `#7C5C3E`→`#B8956A` gradiens kitöltés)

---

### Implementációs Prioritás

| Fázis | Komponens | Miért kritikus |
|---|---|---|
| **1. MVP** | MunkaListaSor | A bal lista azonnal kell |
| **1. MVP** | IdőNaplóPanel | Leggyakoribb interakció |
| **1. MVP** | KapacitásBanner | A reggeli "értékpillanat" |
| **1. MVP** | FázisBadge | Lista olvashatósága |
| **2. finomítás** | FázisLépcsőSor | Jobb panel gazdagítása |
| **2. finomítás** | KapacitásRúd mini | Fejléc-infó kiegészítés |

## UX Konzisztencia Minták

### Gomb Hierarchia

| Szint | Megjelenés | Használat |
|---|---|---|
| **Elsődleges** | Tömör tölgyfa-barna (`#7C5C3E`), fehér szöveg | Egy képernyőn max. 1 — a fő akció (pl. "Rögzítés", "+ Új munka") |
| **Másodlagos** | Transparent, barna keret és szöveg | Alternatív akció (pl. "Fázist lép", "Mégsem") |
| **Veszélyes** | Tompított piros háttér, fehér szöveg | Visszafordíthatatlan (pl. "Munka törlése") — ritkán |

### Visszajelzési Minták

| Helyzet | Vizuális visszajelzés | Időtartam |
|---|---|---|
| Sikeres mentés | "✓ Rögzítve" zöld szöveg a gomb mellett | 2 másodperc, majd eltűnik |
| Dominófrissítés megtörtént | Érintett sorok sárga villánás, majd sárga bal csík | Csík megmarad amíg el nem olvassák |
| Határidő veszélybe kerül | Piros bal csík + piros "⚠️" badge a soron | Mindaddig látható amíg a helyzet fennáll |
| Biztonsági mentés sikeres | Toast értesítés: "Mentés kész" | 3 másodperc |
| Hiba (pl. negatív óra) | Piros keret az input mezőn + rövid szöveges magyarázat | Amíg javítják |

### Űrlap és Beviteli Minták

- **Kötelező mező jelzése:** nincs csillag — az app minimalizálja a kötelező mezőket; ha mégis kell, szöveges magyarázat
- **Számok bevitele:** szám-input mező, nyilakkal növelhető/csökkenthető, de közvetlen begepelés is
- **Mentés triggere:** Enter billentyű VAGY dedikált Rögzítés gomb — mindkettő működik
- **Érvényesítés:** csak mentéskor, nem gepelés közben — nem zavaró
- **Alapertelmezett értékek:** ahol van logikus alapertelmezett (pl. hátralévő becslés = tervezett idő), azt töltse ki

### Navigációs Minták

- **Aktív szekció:** bal nav-ban félkövér szöveg + tölgyfa csík + halvány barna háttér
- **Breadcrumb:** nem szükséges — max 2 szint mélység van az egész appban
- **Vissza gomb:** nem szükséges — az osztott nézet a listán való kattintással navigál
- **Billentyűzet navigáció:** Tab a mezők között, Escape bezárja a jobb panelt

### Üres Állapotok

| Nézet | Üres állapot szöveg | Akció |
|---|---|---|
| Aktív munkák (nincs munka) | "Még nincs aktív munkád. Létre kell hozni egyet?" | "+ Új munka" gomb |
| Lezárt munkák (nincs) | "Még nincs lezárt munkád." | — |
| Ügyfelek (nincs) | "Még nincs ügyfél rögzítve." | "+ Új ügyfél" gomb |

### Modális Ablakok

- **Új munka létrehozása:** modal — mert több mezőt kell kitölteni
- **Megerősítés (pl. lemondás):** kis modal, max 2 gomb
- **Max. 1 modal egyszerre** — nem nyílik modal modálból
- **Escape bezárja** a modált, ha nincs mentetlen adat

### Betöltési és Számítási Állapotok

- A kapacitásszámítás < 1 másodperc — nincs szükség betöltési indikátorra
- Ha mégis szükséges: a Rögzítés gomb röviden letiltódik ("...") mentés közben
- Az app hidegindítása alatt: egyszerű splash képernyő (logo + "Betöltés...")

## Reszponzivitás és Akadálymentesség

### Reszponzív Stratégia

**Platform:** Kizárólag Windows asztali alkalmazás — nincs mobil, nincs tablet, nincs böngésző.

Ez egyszerűsíti a reszponzivitást: nem sávszelességre, hanem **ablakméret-rugalmasságra** kell tervezni.

**Ablakméret-stratégia:**

| Állapot | Minimum | Optimális | Szélső |
|---|---|---|---|
| **Méret** | 900×600px | 1280×768px | 1920×1080px |
| **Bal oldalsáv** | 200px fix | 200px fix | 200px fix |
| **Lista oszlop** | 320px min | ~40% | ~40% |
| **Részlet panel** | ~60% | ~60% | ~60% |

**Viselkedési szabályok:**
- Az ablak átméretezésekor a lista és a részlet panel arányosan változnak
- A bal navigációs sáv mindig 200px — nem rejtőzik el
- Minimum ablakméret alatt vízszintes scrollbar jelenik meg — nem törik el a layout
- Maximált ablak esetén a tartalom max. ~1200px szélességig terjed, utána középre igazítodik (opcionális)

### Akadálymentességi Stratégia

**Célszint:** WCAG 2.1 AA — iparági standard, jogi biztonság, jó UX

Ez az egyfelhasznlós offline asztali app esetén is helyes cél: Edit korával és látásviszonyaival nem ismert korlát, de az AA szintű design jobb mindenki számára.

**Szín és kontraszt:**
- Minden szöveg/háttér kombináció ≥ 4.5:1 kontraszt arány (normál szöveg)
- Nagy szöveg (18px+): ≥ 3:1 arány
- Státuszjelés soha nem csak színnel: minden badge szöveget vagy ikont is tartalmaz

**Billentyűzet navigáció:**
- Tab: mezők és interaktív elemek sorban
- Enter: űrlapok mentése, gombok aktiválása
- Escape: modal bezárása, részlet panel bezárása
- Nyílbillentyűk: lista navigáció (fel/le a munkák között)
- Ctrl+N: Új munka gyorsbillentyű (ajánlott)

**Vizuális fókusz:**
- Minden fókuszban lévő elem látható körvonallal rendelkezik (`#7C5C3E` keret, 2px)
- Nincs `outline: none` CSS szabály fókusz elrejtésére

**Szövegméret és olvashatóság:**
- Minimum 14px törzs — olvasható természetes fényviszonyok mellett is
- Sor magasság 1.5 — nem zsúfolt
- Semmi 12px alatti szöveg az aktív tartalomban (metaadat max. 13px)

**Hibaüzenetek:**
- Szöveges leírás az ok-ról (nem csak "Hiba!")
- Nem ijgesztő hangnem: "Kérem, adjon meg érvényes számot" helyett "Az időnek pozitív számnak kell lennie"
- A hibás mező vizuálisan is jelzett (piros keret) ÉS szövegesen is

### Tesztelési Stratégia

**Ablakméret tesztelés:**
- Minimum méret (900×600px) — minden elem látható és használható
- Normál laptop (1366×768px) — az optimális célméret
- Full HD (1920×1080px) — semmi nem törik szét

**Akadálymentességi tesztelés:**
- Billentyűzet-only navigáció: az összes funkció elérhető egér nélkül
- Windows Nagyítóval (200%): a layout nem törik el
- Magas kontrasztu Windows témával: az app alapvető funkciói olvashatók maradnak
- NVDA képernyőolvasóval: az összes label értelmes szöveget olvas fel

