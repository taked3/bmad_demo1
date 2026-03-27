from nicegui import ui

from services.client_service import get_all_clients

# Design tokenek (main.py-ból ismert értékek)
ACCENT = '#7C5C3E'
TEXT_PRIMARY = '#2C2420'
TEXT_SECONDARY = '#7A6B5E'
BORDER = '#E8E0D5'
HOVER_BG = '#F0EAE1'
SELECTED_BG = '#F5EEE6'


def render_client_list(on_select_client, on_new_client) -> dict:
    """Ügyféllista komponens a bal oszlopba.

    Args:
        on_select_client: callback(client_id: int) — ügyfél kijelölésekor hívódik
        on_new_client: callback() — "+ Új ügyfél" gombra kattintáskor hívódik

    Returns:
        dict with 'refresh' key — hívd meg a lista frissítéséhez
    """
    # Fejléc: cím + "Új ügyfél" gomb
    with ui.element('div').style(
        f'display: flex; align-items: center; justify-content: space-between; '
        f'padding: 12px 16px; border-bottom: 1px solid {BORDER};'
    ):
        ui.label('Ügyfelek').style(
            f'font-size: 15px; font-weight: 600; color: {TEXT_PRIMARY};'
        )
        ui.button('+ Új ügyfél', on_click=on_new_client).classes('asz-btn-primary').props(
            'unelevated no-caps dense'
        )

    container = ui.element('div').style('width: 100%;')
    state = {'selected_id': None}

    def refresh_list():
        container.clear()
        with container:
            clients = get_all_clients()
            if not clients:
                _render_empty_state(on_new_client)
            else:
                for client in clients:
                    _render_client_row(client, state, select_and_refresh)

    def select_and_refresh(client_id):
        state['selected_id'] = client_id
        on_select_client(client_id)
        refresh_list()

    # Kezdeti renderelés
    with container:
        clients = get_all_clients()
        if not clients:
            _render_empty_state(on_new_client)
        else:
            for client in clients:
                _render_client_row(client, state, select_and_refresh)

    return {
        'refresh': lambda: select_and_refresh(state['selected_id']) if state['selected_id'] else refresh_list(),
        'refresh_list': refresh_list,
    }


def _render_empty_state(on_new_client):
    with ui.element('div').classes('asz-empty'):
        ui.label('Még nincs ügyfél rögzítve.')
        ui.button(
            '+ Új ügyfél',
            on_click=lambda: on_new_client(),
        ).classes('asz-btn-primary').props('unelevated no-caps')


def _render_client_row(client, state, on_select):
    is_selected = state['selected_id'] == client.id
    border_color = ACCENT if is_selected else 'transparent'
    bg_color = SELECTED_BG if is_selected else 'transparent'

    row = ui.element('div').style(
        f'padding: 12px 16px; cursor: pointer; '
        f'border-bottom: 1px solid {BORDER}; '
        f'border-left: 3px solid {border_color}; '
        f'background-color: {bg_color}; '
        f'min-height: 32px; '
        f'transition: background-color 0.15s;'
    )
    row.on('mouseenter', lambda e, r=row: r.style(
        add=f'background-color: {HOVER_BG};' if not is_selected else ''
    ))
    row.on('mouseleave', lambda e, r=row: r.style(
        remove=f'background-color: {HOVER_BG};' if not is_selected else ''
    ))
    row.on('click', lambda e, cid=client.id: on_select(cid))

    with row:
        ui.label(client.name).style(
            f'font-size: 14px; font-weight: 500; color: {TEXT_PRIMARY}; '
            f'line-height: 1.4; margin: 0;'
        )
        contact_text = client.contact_info if client.contact_info else '—'
        ui.label(contact_text).style(
            f'font-size: 13px; color: {TEXT_SECONDARY}; '
            f'line-height: 1.3; margin: 0;'
        )
