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
