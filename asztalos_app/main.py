import sys

from nicegui import ui

from db.init_db import init_db
from services.client_service import create_client, get_all_clients
from services.work_order_service import create_work_order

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

  /* ── MunkaListaSor inactive állapot (felfüggesztett, lemondott) ── */
  .asz-list-row-inactive {{
    color: #A89E95 !important;
    opacity: 0.75;
  }}
  .asz-list-row-inactive .asz-phase-badge {{
    background: #F0F0F0 !important;
    color: #A89E95 !important;
  }}

  /* ── Státusz-dot ── */
  .asz-status-dot {{
    width: 8px;
    height: 8px;
    border-radius: 50%;
    display: inline-block;
    flex-shrink: 0;
  }}
  .asz-status-dot-active   {{ background-color: #5A8A5A; }}
  .asz-status-dot-warning  {{ background-color: #C4873A; }}
  .asz-status-dot-danger   {{ background-color: #B84040; }}
  .asz-status-dot-inactive {{ background-color: #A89E95; }}

  /* ── Sárga villánás animáció (dominófrissítés) ── */
  @keyframes asz-flash-warning {{
    0%   {{ background-color: rgba(196, 135, 58, 0.25); }}
    100% {{ background-color: transparent; }}
  }}
  .asz-flash-warning {{ animation: asz-flash-warning 1.5s ease-out; }}
</style>
''')


def main() -> None:
    """Asztalos Munkanyilvántartó alkalmazás belépési pontja."""
    init_db()
    _inject_global_styles()

    nav_buttons: dict[str, ui.button] = {}
    content_panels: dict[str, ui.row] = {}
    # Ügyfél page referenciák — a modálból és a szekcióból is elérhetők
    client_controls: dict = {}
    # Munka lista referenciák — a lista frissítéséhez
    work_list_controls: dict = {}
    work_detail_controls: dict = {}

    def switch_section(section_id: str) -> None:
        """SPA jellegű szekció váltás: nav aktív jelölés + content panel láthatóság."""
        for sid, btn in nav_buttons.items():
            if sid == section_id:
                btn.classes(add='asz-nav-active')
            else:
                btn.classes(remove='asz-nav-active')
        for sid, panel in content_panels.items():
            panel.set_visibility(sid == section_id)

    # ─── Új ügyfél modális ablak ────────────────────────────────────────────────
    with ui.dialog() as new_client_dialog, ui.card().style('min-width: 360px;'):
        ui.label('Új ügyfél').style(
            f'font-size: 16px; font-weight: 600; color: {TEXT_PRIMARY}; margin-bottom: 12px;'
        )
        modal_name_input = ui.input('Név').props('outlined dense').style(
            'width: 100%; margin-bottom: 8px;'
        )
        modal_error_label = ui.label('').style(
            'color: #B84040; font-size: 13px; margin-bottom: 8px;'
        )
        modal_error_label.set_visibility(False)
        modal_contact_input = ui.input('Elérhetőség').props('outlined dense').style(
            'width: 100%; margin-bottom: 16px;'
        )

        def _save_new_client():
            name_val = modal_name_input.value.strip() if modal_name_input.value else ''
            if not name_val:
                modal_name_input.props(add='error')
                modal_error_label.text = 'A név megadása kötelező'
                modal_error_label.set_visibility(True)
                return
            modal_name_input.props(remove='error')
            modal_error_label.set_visibility(False)

            ok, err = create_client(name_val, modal_contact_input.value or '')
            if ok:
                new_client_dialog.close()
                modal_name_input.value = ''
                modal_contact_input.value = ''
                ui.notify('Ügyfél létrehozva', type='positive')
                if 'refresh_list' in client_controls:
                    client_controls['refresh_list']()
            else:
                ui.notify(err or 'Hiba történt', type='negative')

        with ui.row().style('justify-content: flex-end; gap: 8px;'):
            ui.button('Mégsem', on_click=new_client_dialog.close).props('flat no-caps')
            ui.button('Mentés', on_click=_save_new_client).classes('asz-btn-primary').props('unelevated no-caps')

    def open_new_client_dialog():
        modal_name_input.value = ''
        modal_contact_input.value = ''
        modal_name_input.props(remove='error')
        modal_error_label.set_visibility(False)
        new_client_dialog.open()

    # ─── Fejlécsáv ──────────────────────────────────────────────────────────────
    with ui.header().classes('asz-header row items-center justify-between').style(
        'height: 56px; padding: 0 24px;'
    ):
        ui.label('Asztalos Munkanyilvántartó').style(
            f'font-size: 20px; font-weight: 700; color: {TEXT_PRIMARY};'
        )
        ui.button(
            '+ Új munka',
            on_click=lambda: _open_new_work_dialog_header(),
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

            if section_id == 'ugyfelek':
                # ─── Ügyfelek szekció: valódi lista + detail komponensek ─────────
                with ui.element('div').classes('asz-list-col'):
                    from pages.client_list_page import render_client_list
                    from pages.client_detail_page import render_client_detail

                    detail_ctrl = None  # Előre deklarálás a referencia-körhivatkozás miatt

                    def _on_select_client(client_id):
                        if detail_ctrl and 'show_client' in detail_ctrl:
                            detail_ctrl['show_client'](client_id)

                    list_ctrl = render_client_list(
                        on_select_client=_on_select_client,
                        on_new_client=open_new_client_dialog,
                    )
                    client_controls['refresh_list'] = list_ctrl['refresh_list']

                with ui.element('div').classes('asz-detail-col'):
                    detail_ctrl = render_client_detail(
                        on_client_updated=lambda: list_ctrl['refresh'](),
                        on_select_work_order=lambda work_id: (
                            work_detail_controls.get('show_work_order') and
                            work_detail_controls['show_work_order'](work_id)
                        ),
                    )

            elif section_id == 'aktiv_munkak':
                # ─── Aktív munkák szekció: munkalista + dashboard/detail panel ──
                from pages.work_order_list_page import render_work_order_list
                from pages.work_order_detail_page import render_work_order_detail
                from pages.dashboard_page import render_dashboard

                with ui.element('div').classes('asz-list-col'):
                    aktiv_list_ctrl = render_work_order_list(
                        mode='aktiv',
                        on_select_work_order=lambda wid: (
                            work_detail_controls.get('show_work_order') and
                            work_detail_controls['show_work_order'](wid)
                        ),
                        on_new_work_order=lambda: _open_new_work_dialog_header(),
                    )
                    work_list_controls['aktiv'] = aktiv_list_ctrl

                with ui.element('div').classes('asz-detail-col'):
                    # Dashboard konténer (alapértelmezett — nincs munka kijelölve)
                    dash_wrapper = ui.element('div').style('width: 100%;')
                    dash_ctrls = [None]
                    with dash_wrapper:
                        dash_ctrls[0] = render_dashboard()

                    # Work detail konténer (munka kijelölve)
                    detail_wrapper = ui.element('div').style('width: 100%;')
                    detail_wrapper.set_visibility(False)

                    def _on_aktiv_work_updated():
                        aktiv_c = work_list_controls.get('aktiv')
                        if aktiv_c:
                            aktiv_c['refresh']()
                        if dash_ctrls[0]:
                            dash_ctrls[0]['refresh']()

                    with detail_wrapper:
                        work_detail_ctrl = render_work_order_detail(
                            on_work_updated=_on_aktiv_work_updated,
                        )

                    orig_show = work_detail_ctrl.get('show_work_order')

                    def _show_detail(wid, _orig=orig_show):
                        dash_wrapper.set_visibility(False)
                        detail_wrapper.set_visibility(True)
                        if _orig:
                            _orig(wid)

                    work_detail_ctrl['show_work_order'] = _show_detail
                    work_detail_controls.update(work_detail_ctrl)

            elif section_id == 'lezart_munkak':
                # ─── Lezárt munkák szekció: lezárt lista + munka detail ──────────
                from pages.work_order_list_page import render_work_order_list
                from pages.work_order_detail_page import render_work_order_detail

                with ui.element('div').classes('asz-list-col'):
                    lezart_list_ctrl = render_work_order_list(
                        mode='lezart',
                        on_select_work_order=lambda wid: (
                            work_detail_controls.get('show_work_order') and
                            work_detail_controls['show_work_order'](wid)
                        ),
                    )
                    work_list_controls['lezart'] = lezart_list_ctrl

                with ui.element('div').classes('asz-detail-col'):
                    render_work_order_detail()

            else:
                # Lista oszlop (~40%)
                with ui.element('div').classes('asz-list-col'):
                    if section_id == 'biztonsagi_mentes':
                        _build_backup_section()
                    else:
                        _build_list_content(section_id)

                # Részlet panel (~60%)
                with ui.element('div').classes('asz-detail-col'):
                    _build_detail_content(section_id)

        panel.set_visibility(section_id == 'aktiv_munkak')

    # ── Fejléc Új munka modál (itt definiáljuk, hogy work_list_controls elérhető) ─
    with ui.dialog() as _new_work_header_dialog, ui.card().style('min-width: 440px;'):
        ui.label('Új munka').style(
            f'font-size: 16px; font-weight: 600; color: {TEXT_PRIMARY}; margin-bottom: 12px;'
        )
        _hw_selected_client = {'value': None}
        _hw_client_select = ui.select(
            options={},
            label='Ügyfél',
            on_change=lambda e: _hw_selected_client.update({'value': e.value}),
        ).props('outlined').style('width: 100%; margin-bottom: 8px;')
        _hw_desc_input = ui.input('Leírás').props('outlined dense').style(
            'width: 100%; margin-bottom: 12px;'
        )

        # ── Fázisonkénti tervezett idő mezők ──────────────────────────────────
        from models.work_order import PHASE_ORDER as _PHASE_ORDER
        ui.label('Tervezett idők (óra) — opcionális').style(
            f'font-size: 13px; color: {TEXT_SECONDARY}; margin-bottom: 6px;'
        )
        _hw_phase_inputs: dict[str, 'ui.number'] = {}
        with ui.grid(columns=2).style('width: 100%; gap: 6px; margin-bottom: 12px;'):
            for _pname in _PHASE_ORDER:
                _inp = ui.number(
                    label=_pname.capitalize(),
                    value=0,
                    min=0,
                    step=0.5,
                    format='%.1f',
                ).props('outlined dense')
                _hw_phase_inputs[_pname] = _inp

        _hw_error_label = ui.label('').style(
            'color: #B84040; font-size: 13px; margin-bottom: 8px;'
        )
        _hw_error_label.set_visibility(False)

        def _hw_save():
            if not _hw_selected_client['value']:
                _hw_error_label.text = 'Válassz ügyfelet'
                _hw_error_label.set_visibility(True)
                return
            desc_val = _hw_desc_input.value.strip() if _hw_desc_input.value else ''
            if not desc_val:
                _hw_desc_input.props(add='error')
                return
            _hw_desc_input.props(remove='error')
            _hw_error_label.set_visibility(False)
            phase_hours = {
                pname: float(inp.value or 0)
                for pname, inp in _hw_phase_inputs.items()
            }
            ok, err = create_work_order(
                _hw_selected_client['value'], desc_val, phase_hours
            )
            if ok:
                _new_work_header_dialog.close()
                ui.notify('Munka létrehozva', type='positive')
                if work_list_controls.get('aktiv'):
                    work_list_controls['aktiv']['refresh']()
            else:
                ui.notify(err or 'Hiba', type='negative')

        with ui.row().style('justify-content: flex-end; gap: 8px;'):
            ui.button('Mégsem', on_click=_new_work_header_dialog.close).props('flat no-caps')
            ui.button('Mentés', on_click=_hw_save).classes('asz-btn-primary').props('unelevated no-caps')

    def _open_new_work_dialog_header():
        clients = get_all_clients()
        if not clients:
            ui.notify('Először hozz létre egy ügyfelet!', type='warning')
            return
        _hw_client_select.options = {c.id: c.name for c in clients}
        _hw_client_select.update()
        _hw_selected_client['value'] = None
        _hw_client_select.value = None
        _hw_desc_input.value = ''
        _hw_desc_input.props(remove='error')
        _hw_error_label.set_visibility(False)
        _new_work_header_dialog.open()

    # ─── App indítás ─────────────────────────────────────────────────────────────
    _is_frozen = getattr(sys, 'frozen', False)
    ui.run(
        host='localhost',
        port=8080,
        title='Asztalos Munkanyilvántartó',
        show=True,
        reload=False,  # NiceGUI 3.x script módban reload=True subprocess problémát okoz
    )


def _build_backup_section() -> None:
    """Biztonsági mentés szekció UI — Story 4.5."""
    from utils.backup import backup_database

    with ui.element('div').style('padding: 24px; width: 100%;'):
        ui.label('Biztonsági mentés').style(
            f'font-size: 20px; font-weight: 700; color: {TEXT_PRIMARY}; '
            f'display: block; margin-bottom: 8px;'
        )
        ui.label(
            'Az adatbázis fájlt másolja a megadott mappába. '
            'A célfájl neve tartalmazza az aktuális dátumot és időt.'
        ).style(f'font-size: 14px; color: {TEXT_SECONDARY}; display: block; margin-bottom: 20px;')

        dest_input = (
            ui.input(
                'Célmappa elérési útja (pl. C:\\Backup)',
                placeholder='C:\\Users\\Edit\\Backup',
            )
            .props('outlined dense')
            .style('width: 100%; max-width: 480px; margin-bottom: 8px;')
        )

        error_label = ui.label('').style(
            'color: #B84040; font-size: 13px; display: block; margin-bottom: 4px;'
        )
        error_label.set_visibility(False)

        def _do_backup():
            error_label.set_visibility(False)
            path = dest_input.value or ''
            ok, err = backup_database(path)
            if ok:
                ui.notify('Mentés kész', type='positive', timeout=3000)
            else:
                ui.notify(err or 'Hiba történt a mentés során', type='negative', timeout=5000)
                error_label.text = err or 'Hiba történt'
                error_label.set_visibility(True)

        ui.button('Mentés most', on_click=_do_backup).classes('asz-btn-primary').props(
            'unelevated no-caps'
        )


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

    elif section_id == 'biztonsagi_mentes':
        with ui.element('div').classes('asz-empty'):
            ui.label('Biztonsági mentés — hamarosan elérhető')


def _build_detail_content(section_id: str) -> None:
    """Jobb részlet panel placeholder — következő story-kban válik valóssá."""
    placeholders = {
        'aktiv_munkak': 'Válassz egy munkát a listából',
        'lezart_munkak': 'Válassz egy lezárt munkát a listából',
        'biztonsagi_mentes': '',
    }
    text = placeholders.get(section_id, '')
    if text:
        ui.label(text).style(f'color: {TEXT_SECONDARY}; font-size: 14px;')


if __name__ in {'__main__', '__mp_main__'}:
    # PyInstaller multiprocessing támogatás Windows-on (.exe csomagolt mód)
    if getattr(sys, 'frozen', False):
        import multiprocessing
        multiprocessing.freeze_support()
    main()

