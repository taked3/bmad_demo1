# Asztalos Munkanyilvántartó

Asztalosmester munkáit, ügyfeleit és kapacitást nyilvántartó asztali alkalmazás.

## Technológiai stack

- **Python 3.10+**
- **NiceGUI** — böngészős felhasználói felület
- **SQLAlchemy** — adatbázis ORM
- **PyInstaller** — önálló futtatható fájl csomagoláshoz

## Telepítés és indítás

```bash
# Függőségek telepítése
pip install -r requirements.txt

# Fejlesztői indítás
python main.py
```

A böngésző automatikusan megnyílik a `http://localhost:8080` címen.

## Projektstruktúra

```
asztalos_app/
├── main.py              # Belépési pont
├── requirements.txt
├── README.md
├── .gitignore
├── db/                  # Adatbázis motor és inicializálás
├── models/              # SQLAlchemy modellek
├── services/            # Üzleti logika
├── pages/               # NiceGUI oldalak
├── utils/               # Segédeszközök
└── tests/               # Automatizált tesztek
```

## Csomagolás (Post-MVP)

```bash
pyinstaller --onefile main.py
```
