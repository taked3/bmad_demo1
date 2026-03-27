from nicegui import ui

from services.work_order_service import (
    get_active_orders,
    get_closed_orders,
    WORK_STATUS_AKTIV,
    WORK_STATUS_FELFUGGESZTETT,
)
from pages.work_order_detail_page import render_phase_badge

# Design tokenek
ACCENT = '#7C5C3E'
SURFACE = '#FFFFFF'
BORDER = '#E8E0D5'
TEXT_PRIMARY = '#2C2420'
TEXT_SECONDARY = '#7A6B5E'


def render_work_order_list(
    mode: str,
    on_select_work_order,
    on_new_work_order=None,
) -> dict:
    """Munkalista panel (bal oszlop).

    Args:
        mode: 'aktiv' → aktív+felfüggesztett munkák; 'lezart' → lezárt+lemondott munkák.
        on_select_work_order: callback(work_order_id: int) — munkára kattintáskor.
        on_new_work_order: callback() — "+ Új munka" gombra kattintáskor (csak aktiv módban).

    Returns:
        {'refresh': fn, 'refresh_list': fn} — a lista újratöltéséhez.
    """
    state = {'selected_id': None, 'prev_dates': {}}
    list_container = ui.element('div').style('width: 100%;')

    def _load_orders():
        if mode == 'aktiv':
            return get_active_orders()
        return get_closed_orders()

    def _fill_list():
        prev_dates = dict(state.get('prev_dates', {}))
        new_dates = {}
        list_container.clear()
        orders = _load_orders()

        with list_container:
            if not orders:
                _render_empty_state(mode, on_new_work_order)
            else:
                # Számítsd ki az állapotokat rendezéshez
                work_states = []
                for wo in orders:
                    planned = _get_latest_planned_date(wo)
                    new_dates[wo.id] = planned
                    date_changed = wo.id in prev_dates and prev_dates[wo.id] != planned
                    is_danger = (
                        planned is not None
                        and wo.quote_deadline is not None
                        and planned > wo.quote_deadline
                    )
                    is_warning = date_changed and not is_danger
                    work_states.append((wo, planned, date_changed, is_danger, is_warning))

                # Rendezés: danger > warning > normál
                work_states.sort(key=lambda x: 0 if x[3] else (1 if x[4] else 2))

                priority = [(wo, pl, dc) for wo, pl, dc, isd, isw in work_states if isd or isw]
                normal_items = [(wo, pl, dc) for wo, pl, dc, isd, isw in work_states
                                if not isd and not isw]

                for wo, planned, date_changed in priority:
                    _render_work_order_row(wo, state, _on_select, planned, date_changed)

                if priority and normal_items:
                    ui.element('div').style(
                        f'height: 2px; background: {BORDER}; margin: 4px 0;'
                    )

                for wo, planned, date_changed in normal_items:
                    _render_work_order_row(wo, state, _on_select, planned, date_changed)

        state['prev_dates'] = new_dates

    def _on_select(work_order_id: int):
        state['selected_id'] = work_order_id
        _fill_list()
        if on_select_work_order:
            on_select_work_order(work_order_id)

    _fill_list()
    return {'refresh': _fill_list, 'refresh_list': _fill_list}


def _get_latest_planned_date(wo) -> str | None:
    """Az utolsó nem-befejezett fázis planned_completion_date értéke."""
    if not hasattr(wo, 'phases') or not wo.phases:
        return None
    incomplete = [p for p in wo.phases if not p.is_complete]
    if not incomplete:
        return None
    last_phase = max(incomplete, key=lambda p: p.sequence)
    return last_phase.planned_completion_date


def _render_empty_state(mode: str, on_new_work_order=None):
    """Üres állapot placeholder."""
    with ui.element('div').classes('asz-empty'):
        if mode == 'aktiv':
            ui.label('Még nincs aktív munkád. Létre kell hozni egyet?')
            ui.button(
                '+ Új munka',
                on_click=lambda: on_new_work_order() if on_new_work_order else None,
            ).classes('asz-btn-primary').props('unelevated no-caps')
        else:
            ui.label('Még nincs lezárt munkád.')


def _render_work_order_row(wo, state: dict, on_select, planned_date=None, date_changed=False):
    """Egyetlen MunkaListaSor renderelése."""
    is_selected = state['selected_id'] == wo.id
    is_inactive = wo.status not in (WORK_STATUS_AKTIV,)

    is_danger = (
        planned_date is not None
        and wo.quote_deadline is not None
        and planned_date > wo.quote_deadline
    )
    is_warning = date_changed and not is_danger

    if is_selected:
        border_color = ACCENT
        dot_cls = 'asz-status-dot-active'
    elif is_danger:
        border_color = '#B84040'
        dot_cls = 'asz-status-dot-danger'
    elif is_warning:
        border_color = '#C4873A'
        dot_cls = 'asz-status-dot-warning'
    elif is_inactive:
        border_color = 'transparent'
        dot_cls = 'asz-status-dot-inactive'
    else:
        border_color = 'transparent'
        dot_cls = 'asz-status-dot-active'

    bg_color = '#F5EEE6' if is_selected else SURFACE
    inactive_cls = 'asz-list-row-inactive' if is_inactive else ''
    flash_cls = 'asz-flash-warning' if date_changed else ''

    with ui.element('div').style(
        f'border-left: 3px solid {border_color}; background: {bg_color}; '
        f'padding: 10px 12px; cursor: pointer; min-height: 48px; '
        f'border-bottom: 1px solid {BORDER};'
    ).classes(f'{inactive_cls} {flash_cls}'.strip()).on('click', lambda wid=wo.id: on_select(wid)):
        with ui.row().style('align-items: center; gap: 8px; flex-wrap: nowrap;'):
            # Státusz-dot
            ui.element('span').classes(f'asz-status-dot {dot_cls}').props('aria-hidden=true')

            # Szöveg oszlop
            with ui.element('div').style('flex: 1; min-width: 0;'):
                ui.label(wo.description[:60]).style(
                    f'font-size: 14px; font-weight: 600; color: {TEXT_PRIMARY}; '
                    f'white-space: nowrap; overflow: hidden; text-overflow: ellipsis; display: block;'
                )
                if wo.client:
                    ui.label(wo.client.name).style(
                        f'font-size: 13px; color: {TEXT_SECONDARY}; display: block;'
                    )
                # Hátralévő órák (fázisok összege)
                total_remaining = sum(
                    (p.remaining_hours or 0.0)
                    for p in (getattr(wo, 'phases', None) or [])
                    if not p.is_complete
                )
                if total_remaining > 0:
                    ui.label(f'{total_remaining:.1f} óra').style(
                        f'font-size: 12px; color: {TEXT_SECONDARY}; display: block;'
                    )
                if planned_date:
                    date_color = '#B84040' if is_danger else TEXT_SECONDARY
                    ui.label(f'Tervezett: {planned_date}').style(
                        f'font-size: 12px; color: {date_color}; display: block;'
                    )
                if is_danger and wo.quote_deadline:
                    ui.label(f'⚠️ Határidő: {wo.quote_deadline}').style(
                        'font-size: 12px; color: #B84040; font-weight: 600; display: block;'
                    )

            # FázisBadge
            badge_phase = (
                'felfüggesztve'
                if wo.status == WORK_STATUS_FELFUGGESZTETT
                else wo.current_phase
            )
            render_phase_badge(badge_phase)
