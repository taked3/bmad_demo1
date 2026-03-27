import asyncio

from nicegui import ui

from services.client_service import get_client_by_id, update_client
from services.work_order_service import create_work_order, get_work_orders_by_client

# Design tokenek
ACCENT = '#7C5C3E'
TEXT_PRIMARY = '#2C2420'
TEXT_SECONDARY = '#7A6B5E'
BORDER = '#E8E0D5'
SUCCESS_COLOR = '#5A8A5A'


def render_client_detail(on_client_updated=None, on_select_work_order=None) -> dict:
    """Ügyfél részlet panel a jobb oszlopba.

    Args:
        on_client_updated: callback() — mentés után hívódik a lista frissítéséhez
        on_select_work_order: callback(work_order_id: int) — munkára kattintáskor

    Returns:
        dict with 'show_client' key — hívd meg client_id-vel az ügyfél megjelenítéséhez
    """
    container = ui.element('div').style('width: 100%;')
    state = {'current_client_id': None}

    def show_client(client_id):
        state['current_client_id'] = client_id
        container.clear()
        if client_id is None:
            with container:
                _render_placeholder()
            return
        client = get_client_by_id(client_id)
        if client is None:
            with container:
                ui.label('Az ügyfél nem található.').style(f'color: {TEXT_SECONDARY};')
            return
        with container:
            _render_edit_form(client, state, on_client_updated, on_select_work_order)

    # Kezdeti állapot — placeholder
    with container:
        _render_placeholder()

    return {'show_client': show_client}


def _render_placeholder():
    ui.label('Válassz egy ügyfelet a listából').style(
        f'color: {TEXT_SECONDARY}; font-size: 14px;'
    )


def _render_edit_form(client, state, on_client_updated, on_select_work_order=None):
    ui.label(client.name).style(
        f'font-size: 16px; font-weight: 600; color: {TEXT_PRIMARY}; margin-bottom: 4px;'
    )
    if client.created_at:
        created_str = client.created_at.strftime('%Y. %m. %d.')
        ui.label(f'Létrehozva: {created_str}').style(
            f'font-size: 13px; color: {TEXT_SECONDARY}; margin-bottom: 16px;'
        )

    name_input = ui.input(
        'Név', value=client.name
    ).props('outlined dense').style('width: 100%; max-width: 400px; margin-bottom: 8px;')

    contact_input = ui.input(
        'Elérhetőség', value=client.contact_info or ''
    ).props('outlined dense').style('width: 100%; max-width: 400px; margin-bottom: 16px;')

    error_label = ui.label('').style(
        'color: #B84040; font-size: 13px; margin-bottom: 8px;'
    )
    error_label.set_visibility(False)

    with ui.row().style('align-items: center; gap: 0;'):
        ui.button('Mentés', on_click=lambda: asyncio.ensure_future(save_client())).classes('asz-btn-primary').props('unelevated no-caps')
        feedback_label = ui.label('').style(
            f'color: {SUCCESS_COLOR}; font-size: 14px; font-weight: 500; margin-left: 12px;'
        )
        feedback_label.set_visibility(False)

    async def save_client():
        name_val = name_input.value.strip() if name_input.value else ''
        if not name_val:
            name_input.props(add='error')
            error_label.text = 'A név megadása kötelező'
            error_label.set_visibility(True)
            return

        name_input.props(remove='error')
        error_label.set_visibility(False)

        ok, err = update_client(
            state['current_client_id'],
            name_val,
            contact_input.value or '',
        )
        if ok:
            feedback_label.text = '✓ Mentve'
            feedback_label.set_visibility(True)
            if on_client_updated:
                on_client_updated()
            await asyncio.sleep(2)
            try:
                feedback_label.set_visibility(False)
            except Exception:
                pass
        else:
            ui.notify(err or 'Mentési hiba', type='negative')

    # ── Munkalista szekció ────────────────────────────────────────────────────
    ui.separator().style(f'margin: 20px 0 16px 0; border-color: {BORDER};')
    _render_work_list_section(client, state, on_select_work_order)


def _render_work_list_section(client, state, on_select_work_order=None):
    """Munkalista szekció az ügyfél detail panelen."""
    work_list_container = ui.element('div').style('width: 100%;')

    def refresh_work_list():
        work_list_container.clear()
        with work_list_container:
            _fill_work_list(client, state, on_select_work_order, refresh_work_list)

    with work_list_container:
        _fill_work_list(client, state, on_select_work_order, refresh_work_list)


def _fill_work_list(client, state, on_select_work_order, refresh_work_list):
    """Munkalista tartalom (header + sorok / üres állapot)."""
    # ── Szekciócím + "Új munka" gomb ─────────────────────────────────────────
    with ui.row().style(
        'align-items: center; justify-content: space-between; '
        'margin-bottom: 8px; width: 100%;'
    ):
        ui.label('Munkák').style(
            f'font-size: 14px; font-weight: 600; color: {TEXT_PRIMARY};'
        )
        ui.button(
            '+ Új munka',
            on_click=lambda: _open_new_work_dialog(client, refresh_work_list),
        ).props('flat no-caps').style(
            f'color: {ACCENT}; font-size: 13px; padding: 0 8px;'
        )

    # ── Munkák listája ────────────────────────────────────────────────────────
    work_orders = get_work_orders_by_client(client.id)
    if not work_orders:
        ui.label('Még nincs munka ehhez az ügyfélhez.').style(
            f'color: {TEXT_SECONDARY}; font-size: 14px; padding: 16px 0;'
        )
    else:
        for wo in work_orders:
            _render_work_row(wo, on_select_work_order)


def _render_work_row(wo, on_select_work_order=None):
    """Egyetlen munkasor megjelenítése az ügyfél detail panelen."""
    created_str = wo.created_at.strftime('%Y. %m. %d.') if wo.created_at else ''

    with ui.element('div').style(
        f'padding: 10px 12px; border-bottom: 1px solid {BORDER}; '
        f'cursor: pointer; min-height: 48px; width: 100%;'
    ).on('click', lambda wo_id=wo.id: on_select_work_order(wo_id) if on_select_work_order else None):
        ui.label(wo.description).style(
            f'font-size: 14px; font-weight: 600; color: {TEXT_PRIMARY}; '
            f'display: block; margin-bottom: 2px;'
        )
        with ui.row().style('gap: 12px; align-items: center;'):
            ui.label(wo.current_phase).style(
                f'font-size: 13px; color: {TEXT_SECONDARY};'
            )
            ui.label(wo.status).style(
                f'font-size: 13px; color: {TEXT_SECONDARY};'
            )
            if created_str:
                ui.label(created_str).style(
                    f'font-size: 13px; color: {TEXT_SECONDARY};'
                )


def _open_new_work_dialog(client, on_created=None):
    """Új munka létrehozó modális ablak megnyitása."""
    from models.work_order import PHASE_ORDER
    with ui.dialog() as dialog, ui.card().style('min-width: 420px;'):
        ui.label('Új munka').style(
            f'font-size: 16px; font-weight: 600; color: {TEXT_PRIMARY}; '
            f'margin-bottom: 12px;'
        )
        ui.label(f'Ügyfél: {client.name}').style(
            f'font-size: 14px; color: {TEXT_SECONDARY}; margin-bottom: 12px;'
        )
        desc_input = ui.input('Leírás').props('outlined dense').style(
            'width: 100%; margin-bottom: 12px;'
        )

        # ── Fázisonkénti tervezett idő mezők ──────────────────────────────────
        ui.label('Tervezett idők (óra) — opcionális').style(
            f'font-size: 13px; color: {TEXT_SECONDARY}; margin-bottom: 6px;'
        )
        phase_inputs: dict[str, 'ui.number'] = {}
        with ui.grid(columns=2).style('width: 100%; gap: 6px; margin-bottom: 12px;'):
            for pname in PHASE_ORDER:
                inp = ui.number(
                    label=pname.capitalize(),
                    value=0,
                    min=0,
                    step=0.5,
                    format='%.1f',
                ).props('outlined dense')
                phase_inputs[pname] = inp

        error_label = ui.label('').style(
            'color: #B84040; font-size: 13px; margin-bottom: 8px;'
        )
        error_label.set_visibility(False)

        def save():
            desc_val = desc_input.value.strip() if desc_input.value else ''
            if not desc_val:
                desc_input.props(add='error')
                error_label.text = 'A leírás megadása kötelező'
                error_label.set_visibility(True)
                return
            desc_input.props(remove='error')
            error_label.set_visibility(False)
            phase_hours = {
                pname: float(inp.value or 0)
                for pname, inp in phase_inputs.items()
            }
            ok, err = create_work_order(client.id, desc_val, phase_hours)
            if ok:
                dialog.close()
                ui.notify('Munka létrehozva', type='positive')
                if on_created:
                    on_created()
            else:
                ui.notify(err or 'Hiba történt', type='negative')

        with ui.row().style('justify-content: flex-end; gap: 8px; margin-top: 8px;'):
            ui.button('Mégsem', on_click=dialog.close).props('flat no-caps')
            ui.button('Mentés', on_click=save).classes('asz-btn-primary').props('unelevated no-caps')

    dialog.open()
