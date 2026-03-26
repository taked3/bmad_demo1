from nicegui import ui

from db.init_db import init_db

# ─── Design Tokens ──────────────────────────────────────────────────────────────
NAV_BG = '#2C2420'        # Sötét tölgyfa-barna navigációs háttér
ACCENT = '#7C5C3E'        # Elsődleges akcentus (gombok, aktív nav csík)
ACCENT_HOVER = '#B8956A'  # Hover állapot
BG = '#FAF7F2'            # Törtfehér oldal-háttér
SURFACE = '#FFFFFF'       # Panel / sor felszín
BORDER = '#E8E0D5'        # Keret / elválasztó
TEXT_PRIMARY = '#2C2420'  # Elsődleges szöveg
TEXT_SECONDARY = '#7A6B5E'  # Másodlagos szöveg (metadata)

SECTIONS: list[tuple[str, str]] = [
    ('aktiv_munkak', 'Aktív munkák'),
    ('lezart_munkak', 'Lezárt munkák'),
    ('ugyfelek', 'Ügyfelek'),
    ('biztonsagi_mentes', 'Biztonsági mentés'),
]


def _inject_global_styles() -> None:
    """Globális CSS injektálás: dizájnrendszer tokenek, minimum ablakméret, WCAG fókusz."""
    ui.add_head_html(f'''<style>
  /* ── Alap tipográfia és háttér ── */
  body {{
    font-family: 'Segoe UI', system-ui, sans-serif;
    font-size: 14px;
    line-height: 1.5;
    color: {TEXT_PRIMARY};
    background-color: {BG};
    min-width: 900px;
    min-height: 600px;
    overflow-x: auto;
  }}

  /* ── WCAG 2.1 AA fókuszjelzés — outline:none tilos ── */
  *:focus-visible {{
    outline: 2px solid {ACCENT};
    outline-offset: 2px;
  }}

  /* ── Navigációs gomb (bal drawer) ── */
  .asz-nav-btn.q-btn {{
    width: 100%;
    min-height: 40px;
    border-radius: 0;
    border-left: 3px solid transparent;
    justify-content: flex-start;
    padding: 8px 16px;
    color: #FAF7F2 !important;
    font-size: 14px;
    font-weight: 400;
    text-transform: none;
    letter-spacing: normal;
    transition: background-color 0.15s, border-left-color 0.15s;
  }}
  .asz-nav-btn.q-btn .q-btn__content {{
    justify-content: flex-start;
  }}
  .asz-nav-btn.q-btn:hover {{
    background-color: rgba(184, 149, 106, 0.20) !important;
  }}
  .asz-nav-btn.asz-nav-active {{
    font-weight: 600 !important;
    border-left-color: {ACCENT} !important;
    background-color: rgba(124, 92, 62, 0.25) !important;
  }}

  /* ── Elsődleges gomb ── */
  .asz-btn-primary.q-btn {{
    background-color: {ACCENT} !important;
    color: #FFFFFF !important;
    border-radius: 4px;
    min-height: 36px;
    padding: 8px 16px;
    font-size: 14px;
    font-weight: 400;
    text-transform: none;
    letter-spacing: normal;
    box-shadow: none;
  }}
  .asz-btn-primary.q-btn:hover {{
    background-color: {ACCENT_HOVER} !important;
  }}

  /* ── Üres állapot placeholder ── */
  .asz-empty {{
    color: {TEXT_SECONDARY};
    font-size: 14px;
    text-align: center;
    padding: 48px 24px;
    width: 100%;
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 16px;
  }}

  /* ── Fejlécsáv ── */
  .asz-header.q-header {{
    background-color: {SURFACE} !important;
    border-bottom: 1px solid {BORDER};
    box-shadow: none !important;
    color: {TEXT_PRIMARY} !important;
  }}

  /* ── Tartalom split nézet ── */
  .asz-list-col {{
    width: 40%;
    min-width: 320px;
    background-color: {SURFACE};
    border-right: 1px solid {BORDER};
    overflow-y: auto;
    flex-shrink: 0;
  }}
  .asz-detail-col {{
    width: 60%;
    background-color: {BG};
    overflow-y: auto;
    padding: 24px;
    flex: 1;
  }}

  /* Quasar layout: q-page ne kényszerítsen saját min-height-et */
  .q-page {{
    min-height: 0 !important;
  }}
</style>
''')


def main() -> None:
    """Asztalos Munkanyilvántartó alkalmazás belépési pontja."""
    init_db()
    _inject_global_styles()

    nav_buttons: dict[str, ui.button] = {}
    content_panels: dict[str, ui.row] = {}

    def switch_section(section_id: str) -> None:
        """SPA jellegű szekció váltás: nav aktív jelölés + content panel láthatóság."""
        for sid, btn in nav_buttons.items():
            if sid == section_id:
                btn.classes(add='asz-nav-active')
            else:
                btn.classes(remove='asz-nav-active')
        for sid, panel in content_panels.items():
            panel.set_visibility(sid == section_id)

    # ─── Fejlécsáv ──────────────────────────────────────────────────────────────
    with ui.header().classes('asz-header row items-center justify-between').style(
        'height: 56px; padding: 0 24px;'
    ):
        ui.label('Asztalos Munkanyilvántartó').style(
            f'font-size: 20px; font-weight: 700; color: {TEXT_PRIMARY};'
        )
        ui.button(
            '+ Új munka',
            on_click=lambda: ui.notify('Funkcionalitás a következő story-ban', type='info'),
        ).classes('asz-btn-primary').props('unelevated no-caps')

    # ─── Bal navigációs sáv (200px, fix) ────────────────────────────────────────
    with ui.left_drawer(fixed=True).props(':width="200"').style(
        f'background-color: {NAV_BG}; padding: 16px 0;'
    ):
        for section_id, section_label in SECTIONS:
            is_active = section_id == 'aktiv_munkak'
            initial_cls = 'asz-nav-btn asz-nav-active' if is_active else 'asz-nav-btn'
            btn = ui.button(
                section_label,
                on_click=lambda sid=section_id: switch_section(sid),
            ).classes(initial_cls).props('flat no-caps align=left')
            nav_buttons[section_id] = btn

    # ─── Tartalom területek: mind felépítve, szekciónként egy látható ────────────
    for section_id, _ in SECTIONS:
        with ui.row().style(
            'width: 100%; gap: 0; flex-wrap: nowrap; '
            'height: calc(100vh - 56px); align-items: stretch;'
        ) as panel:
            content_panels[section_id] = panel

            # Lista oszlop (~40%)
            with ui.element('div').classes('asz-list-col'):
                _build_list_content(section_id)

            # Részlet panel (~60%)
            with ui.element('div').classes('asz-detail-col'):
                _build_detail_content(section_id)

        panel.set_visibility(section_id == 'aktiv_munkak')

    # ─── App indítás ─────────────────────────────────────────────────────────────
    ui.run(host='localhost', port=8080, title='Asztalos Munkanyilvántartó', show=True)


def _build_list_content(section_id: str) -> None:
    """Lista oszlop tartalma — üres állapot placeholder szekciónként."""
    if section_id == 'aktiv_munkak':
        with ui.element('div').classes('asz-empty'):
            ui.label('Még nincs aktív munkád. Létre kell hozni egyet?')
            ui.button(
                '+ Új munka',
                on_click=lambda: ui.notify(
                    'Funkcionalitás a következő story-ban', type='info'
                ),
            ).classes('asz-btn-primary').props('unelevated no-caps')

    elif section_id == 'lezart_munkak':
        with ui.element('div').classes('asz-empty'):
            ui.label('Még nincs lezárt munkád.')

    elif section_id == 'ugyfelek':
        with ui.element('div').classes('asz-empty'):
            ui.label('Még nincs ügyfél rögzítve.')
            ui.button(
                '+ Új ügyfél',
                on_click=lambda: ui.notify(
                    'Funkcionalitás a következő story-ban', type='info'
                ),
            ).classes('asz-btn-primary').props('unelevated no-caps')

    elif section_id == 'biztonsagi_mentes':
        with ui.element('div').classes('asz-empty'):
            ui.label('Biztonsági mentés — hamarosan elérhető')


def _build_detail_content(section_id: str) -> None:
    """Jobb részlet panel placeholder — következő story-kban válik valóssá."""
    placeholders = {
        'aktiv_munkak': 'Válassz egy munkát a listából',
        'lezart_munkak': 'Válassz egy lezárt munkát a listából',
        'ugyfelek': 'Válassz egy ügyfelet a listából',
        'biztonsagi_mentes': '',
    }
    text = placeholders.get(section_id, '')
    if text:
        ui.label(text).style(f'color: {TEXT_SECONDARY}; font-size: 14px;')


if __name__ in {'__main__', '__mp_main__'}:
    main()

