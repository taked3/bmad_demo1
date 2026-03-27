from datetime import date

from nicegui import ui

from services.time_service import log_time, update_remaining_estimate, update_waiting_days
from utils.date_utils import calculate_end_date, add_working_days
from models.work_order import PHASE_ANYAGBESZERZES
from pages.history_page import render_history_panel
from pages.quote_page import render_quote_panel
from services.work_order_service import (
    add_extra_work_item,
    advance_phase,
    cancel_work_order,
    close_work_order,
    get_work_order_by_id,
    reactivate_work_order,
    revert_phase,
    suspend_work_order,
    PHASE_ORDER,
    WORK_STATUS_AKTIV,
    WORK_STATUS_FELFUGGESZTETT,
    WORK_STATUS_LEZART,
    WORK_STATUS_LEMONDOTT,
)

# Design tokenek
ACCENT = '#7C5C3E'
BG = '#FAF7F2'
SURFACE = '#FFFFFF'
BORDER = '#E8E0D5'
TEXT_PRIMARY = '#2C2420'
TEXT_SECONDARY = '#7A6B5E'

_BADGE_STYLES: dict[str, str] = {
    "felmérés":       "background:#EEF3F8; color:#3A6A9E;",
    "tervezés":       "background:#F0EDF8; color:#5A3A9E;",
    "anyagbeszerzés": "background:#FFF3E0; color:#C4873A;",
    "gyártás":        "background:#EDF5EE; color:#3A7A40;",
    "kiszállítás":    "background:#EAF7F5; color:#2A7A6E;",
    "felfüggesztve":  "background:#F0F0F0; color:#7A7A7A;",
}


def render_phase_badge(phase_name: str) -> ui.element:
    """Pill stílusú FázisBadge a fázis nevével és megfelelő háttérszínnel."""
    style = _BADGE_STYLES.get(phase_name, "background:#F0F0F0; color:#7A7A7A;")
    return ui.label(phase_name).style(
        f'{style} border-radius:4px; padding:2px 10px; font-size:12px; font-weight:500;'
    )


def render_work_order_detail(on_work_updated=None) -> dict:
    """Jobb panel: munka részletei, fázisléptető és státuszváltó gombok.

    Args:
        on_work_updated: callback() — minden sikeres módosítás után hívódik
            (a bal lista frissítéséhez).

    Returns:
        {'show_work_order': fn} — hívd fn(work_order_id)-vel a panel feltöltéséhez.
    """
    state = {'work_order_id': None}

    # ── Megerősítő dialógusok (egyszer létrehozva, újrahasznosítva) ─────────────
    with ui.dialog() as _confirm_close_dialog, ui.card().style('min-width: 320px;'):
        ui.label('Biztosan le szeretnéd zárni ezt a munkát?').style(
            f'font-size: 14px; color: {TEXT_PRIMARY}; margin-bottom: 16px;'
        )
        with ui.row().style('justify-content: flex-end; gap: 8px;'):
            ui.button('Mégsem', on_click=_confirm_close_dialog.close).props('flat no-caps')
            ui.button(
                'Lezárás',
                on_click=lambda: _do_close(state['work_order_id']),
            ).classes('asz-btn-primary').props('unelevated no-caps')

    with ui.dialog() as _confirm_cancel_dialog, ui.card().style('min-width: 320px;'):
        ui.label(
            'Biztosan lemondottnak jelölöd ezt a munkát? Az előzmény megmarad.'
        ).style(f'font-size: 14px; color: {TEXT_PRIMARY}; margin-bottom: 16px;')
        with ui.row().style('justify-content: flex-end; gap: 8px;'):
            ui.button('Mégsem', on_click=_confirm_cancel_dialog.close).props('flat no-caps')
            ui.button(
                'Lemondott',
                on_click=lambda: _do_cancel(state['work_order_id']),
            ).classes('asz-btn-primary').props('unelevated no-caps')

    # ── Fő konténer ─────────────────────────────────────────────────────────────
    with ui.element('div').style('width: 100%;'):
        placeholder = ui.label('Válassz egy munkát a listából').style(
            f'color: {TEXT_SECONDARY}; font-size: 14px; display: block; '
            f'text-align: center; padding: 48px 24px;'
        )
        detail_container = ui.element('div').style('width: 100%;')
        detail_container.set_visibility(False)

    # ── Belső függvények ─────────────────────────────────────────────────────────

    def _refresh():
        if state['work_order_id'] is not None:
            _show_work_order(state['work_order_id'])

    def _notify_and_refresh(ok: bool, err, success_msg: str, success_type: str = 'positive'):
        if ok:
            ui.notify(success_msg, type=success_type)
            _refresh()
            if on_work_updated:
                on_work_updated()
        else:
            ui.notify(err or 'Hiba történt', type='negative')

    def _do_advance(work_order_id: int):
        ok, err = advance_phase(work_order_id)
        _notify_and_refresh(ok, err, 'Fázis előreléptetve', 'positive')

    def _do_revert(work_order_id: int):
        ok, err = revert_phase(work_order_id)
        _notify_and_refresh(ok, err, 'Fázis visszaállítva', 'info')

    def _do_suspend(work_order_id: int):
        ok, err = suspend_work_order(work_order_id)
        _notify_and_refresh(ok, err, 'Munka felfüggesztve', 'info')

    def _do_close(work_order_id: int):
        _confirm_close_dialog.close()
        ok, err = close_work_order(work_order_id)
        _notify_and_refresh(ok, err, 'Munka lezárva', 'positive')

    def _do_cancel(work_order_id: int):
        _confirm_cancel_dialog.close()
        ok, err = cancel_work_order(work_order_id)
        _notify_and_refresh(ok, err, 'Munka lemondottnak jelölve', 'warning')

    def _do_reactivate(work_order_id: int):
        ok, err = reactivate_work_order(work_order_id)
        _notify_and_refresh(ok, err, 'Munka aktiválva', 'positive')

    def _render_detail_content(wo):
        """Feltölti a detail_container-t a munka adataival."""
        detail_container.clear()
        work_order_id = wo.id

        with detail_container:
            # Fejléc
            with ui.element('div').style('margin-bottom: 16px;'):
                ui.label(wo.description).style(
                    f'font-size: 16px; font-weight: 700; color: {TEXT_PRIMARY}; display: block;'
                )
                if wo.client:
                    ui.label(wo.client.name).style(
                        f'font-size: 14px; color: {TEXT_SECONDARY}; '
                        f'display: block; margin-top: 4px;'
                    )
                if wo.created_at:
                    created_str = wo.created_at.strftime('%Y. %m. %d.')
                    ui.label(f'Létrehozva: {created_str}').style(
                        f'font-size: 13px; color: {TEXT_SECONDARY}; display: block; margin-top: 2px;'
                    )

            # FázisBadge
            with ui.element('div').style('margin-bottom: 16px;'):
                badge_phase = (
                    'felfüggesztve'
                    if wo.status == WORK_STATUS_FELFUGGESZTETT
                    else wo.current_phase
                )
                render_phase_badge(badge_phase)

            # Gombsáv (státuszfüggő)
            if wo.status == WORK_STATUS_AKTIV:
                current_idx = PHASE_ORDER.index(wo.current_phase)
                is_first = current_idx == 0
                is_last = current_idx >= len(PHASE_ORDER) - 1

                with ui.row().style('gap: 8px; flex-wrap: wrap; margin-bottom: 8px;'):
                    back_btn = ui.button(
                        'Visszalép',
                        on_click=lambda wid=work_order_id: _do_revert(wid),
                    ).props('outline no-caps').style(
                        f'color: {ACCENT}; border-color: {ACCENT};'
                    )
                    if is_first:
                        back_btn.props(add='disabled')

                    fwd_btn = ui.button(
                        'Fázist lép',
                        on_click=lambda wid=work_order_id: _do_advance(wid),
                    ).classes('asz-btn-primary').props('unelevated no-caps')
                    if is_last:
                        fwd_btn.props(add='disabled')

                with ui.row().style('gap: 8px; flex-wrap: wrap;'):
                    ui.button(
                        'Felfüggeszt',
                        on_click=lambda wid=work_order_id: _do_suspend(wid),
                    ).props('outline no-caps').style(
                        f'color: {ACCENT}; border-color: {ACCENT};'
                    )
                    ui.button(
                        'Lezár',
                        on_click=lambda: _confirm_close_dialog.open(),
                    ).props('outline no-caps').style(
                        'color: #B84040; border-color: #B84040;'
                    )
                    ui.button(
                        'Lemondott',
                        on_click=lambda: _confirm_cancel_dialog.open(),
                    ).props('outline no-caps').style(
                        'color: #7A7A7A; border-color: #7A7A7A;'
                    )

                # ── IdőNaplóPanel ──────────────────────────────────────────────
                current_phase_obj = next(
                    (p for p in wo.phases if p.phase_name == wo.current_phase), None
                )
                if current_phase_obj is not None:
                    with ui.element('div').style(
                        f'margin-top: 16px; border-top: 1px solid {BORDER}; padding-top: 16px;'
                    ):
                        ui.label('Időnaplózás').style(
                            f'font-size: 16px; font-weight: 700; color: {TEXT_PRIMARY}; '
                            f'display: block; margin-bottom: 12px;'
                        )
                        ui.label(
                            f'{current_phase_obj.phase_name}: '
                            f'{current_phase_obj.remaining_hours:.1f} / '
                            f'{current_phase_obj.estimated_hours:.1f} óra'
                        ).style(
                            f'font-size: 13px; color: {TEXT_SECONDARY}; '
                            f'display: block; margin-bottom: 8px;'
                        )

                        initial_end = calculate_end_date(
                            date.today(), current_phase_obj.remaining_hours
                        )
                        end_date_label = ui.label(
                            f'Befejezési dátum: {initial_end.strftime("%Y. %m. %d.")}'
                        ).style(
                            f'font-size: 13px; color: {TEXT_SECONDARY}; '
                            f'display: block; margin-bottom: 12px;'
                        )

                        error_label = ui.label('').style(
                            'color: #B84040; font-size: 13px; '
                            'display: block; margin-bottom: 4px;'
                        )
                        error_label.set_visibility(False)

                        spent_input = (
                            ui.number('Ma eltöltött idő (óra)', min=0, step=0.5, format='%.1f')
                            .props('outlined dense autofocus')
                            .style('width: 100%; max-width: 240px;')
                        )

                        remaining_input = (
                            ui.number(
                                'Hátralévő becslés (óra)',
                                min=0, step=0.5, format='%.1f',
                                value=current_phase_obj.remaining_hours,
                            )
                            .props('outlined dense')
                            .style('width: 100%; max-width: 240px; margin-top: 8px;')
                        )

                        # Várakozási napok (anyagbszerzési fázishoz, mindig látható)
                        anyag_phase = next(
                            (p for p in wo.phases
                             if p.phase_name == PHASE_ANYAGBESZERZES), None
                        )
                        current_waiting = anyag_phase.waiting_days if anyag_phase else 0
                        waiting_input = (
                            ui.number(
                                'Várakozási napok',
                                min=0, step=1, format='%.0f',
                                value=current_waiting,
                            )
                            .props('outlined dense')
                            .style('width: 100%; max-width: 240px; margin-top: 8px;')
                        )
                        ui.label(
                            'Anyag megérkezéséig várt napok (nem von le munkakapacitást)'
                        ).style(
                            f'font-size: 12px; color: {TEXT_SECONDARY}; '
                            f'display: block; margin-top: 2px; margin-bottom: 4px;'
                        )

                        with ui.row().style(
                            'align-items: center; gap: 8px; margin-top: 12px;'
                        ):
                            save_btn = (
                                ui.button('Rögzítés')
                                .classes('asz-btn-primary')
                                .props('unelevated no-caps')
                            )
                            feedback_label = ui.label('✓ Rögzítve').style(
                                'color: #5A8A5A; font-size: 13px;'
                            )
                            feedback_label.set_visibility(False)

                        def _do_save(
                            wid=work_order_id, pname=wo.current_phase
                        ):
                            error_label.set_visibility(False)
                            spent_input.props(remove='error')
                            val = spent_input.value
                            if val is None or val <= 0:
                                spent_input.props(add='error')
                                error_label.text = (
                                    'Az időnek pozitív számnak kell lennie'
                                )
                                error_label.set_visibility(True)
                                return
                            ok, err = log_time(wid, pname, float(val))
                            if ok:
                                spent_input.set_value(None)
                                feedback_label.set_visibility(True)
                                ui.timer(2.0, lambda: _refresh(), once=True)
                                if on_work_updated:
                                    on_work_updated()
                            else:
                                spent_input.props(add='error')
                                error_label.text = err or 'Hiba történt'
                                error_label.set_visibility(True)

                        def _on_remaining_change(
                            e, wid=work_order_id, pname=wo.current_phase
                        ):
                            new_rem = e.value
                            if new_rem is None or new_rem < 0:
                                return
                            new_end = calculate_end_date(date.today(), float(new_rem))
                            end_date_label.text = (
                                f'Befejezési dátum: {new_end.strftime("%Y. %m. %d.")}'
                            )
                            update_remaining_estimate(wid, pname, float(new_rem))
                            if on_work_updated:
                                on_work_updated()

                        def _on_waiting_change(e, wid=work_order_id):
                            new_days = e.value
                            if new_days is None or new_days < 0:
                                return
                            update_waiting_days(wid, int(new_days))
                            new_rem = remaining_input.value or 0.0
                            new_end = calculate_end_date(date.today(), float(new_rem))
                            w = int(new_days)
                            if w > 0:
                                new_end = add_working_days(new_end, w)
                            end_date_label.text = (
                                f'Befejezési dátum: {new_end.strftime("%Y. %m. %d.")}'
                            )
                            if on_work_updated:
                                on_work_updated()

                        save_btn.on_click(_do_save)
                        spent_input.on('keydown.enter', lambda e: _do_save())
                        remaining_input.on_change(_on_remaining_change)
                        waiting_input.on_change(_on_waiting_change)

                # ── Pótmunkák szekció ─────────────────────────────────────────
                with ui.element('div').style(
                    f'margin-top: 16px; border-top: 1px solid {BORDER}; padding-top: 16px;'
                ):
                    ui.label('Pótmunkák').style(
                        f'font-size: 16px; font-weight: 700; color: {TEXT_PRIMARY}; '
                        f'display: block; margin-bottom: 12px;'
                    )

                    # Meglévő pótmunkák listája
                    extra_items_container = ui.element('div').style('margin-bottom: 8px;')
                    with extra_items_container:
                        if wo.extra_items:
                            for ei in wo.extra_items:
                                with ui.element('div').style(
                                    f'padding: 6px 0; border-bottom: 1px solid {BORDER};'
                                ):
                                    ui.label(ei.description).style(
                                        f'font-size: 14px; color: {TEXT_PRIMARY}; display: block;'
                                    )
                                    created_str = (
                                        ei.created_at.strftime('%Y. %m. %d.')
                                        if ei.created_at else ''
                                    )
                                    ui.label(
                                        f'{ei.hours:.1f} óra' +
                                        (f' — {created_str}' if created_str else '')
                                    ).style(
                                        f'font-size: 13px; color: {TEXT_SECONDARY}; display: block;'
                                    )
                        else:
                            ui.label('Még nincs pótmunka rögzítve.').style(
                                f'font-size: 14px; color: {TEXT_SECONDARY}; display: block;'
                            )

                    # „+ Pótmunka” gomb és inline bevíteli mezők
                    add_form_container = ui.element('div')
                    add_form_container.set_visibility(False)

                    add_btn = ui.button('+ Pótmunka').props('outline no-caps').style(
                        f'color: {ACCENT}; border-color: {ACCENT}; margin-top: 8px;'
                    )

                    with add_form_container:
                        extra_error_label = ui.label('').style(
                            'color: #B84040; font-size: 13px; display: block; margin-bottom: 4px;'
                        )
                        extra_error_label.set_visibility(False)

                        extra_desc_input = (
                            ui.input('Pótmunka leírása')
                            .props('outlined dense')
                            .style('width: 100%; margin-top: 8px;')
                        )
                        extra_hours_input = (
                            ui.number('Becsült idő (óra)', min=0, step=0.5, format='%.1f')
                            .props('outlined dense')
                            .style('width: 100%; max-width: 240px; margin-top: 8px;')
                        )

                        with ui.row().style('align-items: center; gap: 8px; margin-top: 12px;'):
                            save_extra_btn = (
                                ui.button('Hozzáadás')
                                .classes('asz-btn-primary')
                                .props('unelevated no-caps')
                            )
                            ui.button('Mégsem').props('flat no-caps').on_click(
                                lambda: add_form_container.set_visibility(False)
                            )

                    extra_feedback_label = ui.label('✓ Rögzítve').style(
                        'color: #5A8A5A; font-size: 13px;'
                    )
                    extra_feedback_label.set_visibility(False)

                    def _toggle_add_form():
                        extra_desc_input.set_value('')
                        extra_hours_input.set_value(None)
                        extra_error_label.set_visibility(False)
                        extra_feedback_label.set_visibility(False)
                        extra_desc_input.props(remove='error')
                        extra_hours_input.props(remove='error')
                        add_form_container.set_visibility(True)

                    def _do_add_extra(wid=work_order_id):
                        extra_error_label.set_visibility(False)
                        extra_desc_input.props(remove='error')
                        extra_hours_input.props(remove='error')

                        desc = extra_desc_input.value
                        hrs = extra_hours_input.value

                        if not desc or not desc.strip():
                            extra_desc_input.props(add='error')
                            extra_error_label.text = 'A leírás megadása kötelező'
                            extra_error_label.set_visibility(True)
                            return
                        if hrs is None or hrs <= 0:
                            extra_hours_input.props(add='error')
                            extra_error_label.text = 'Az időnek pozitív számnak kell lennie'
                            extra_error_label.set_visibility(True)
                            return

                        ok, err = add_extra_work_item(wid, desc, float(hrs))
                        if ok:
                            extra_desc_input.set_value('')
                            extra_hours_input.set_value(None)
                            add_form_container.set_visibility(False)
                            extra_feedback_label.set_visibility(True)
                            ui.timer(2.0, lambda: _refresh(), once=True)
                            if on_work_updated:
                                on_work_updated()
                        else:
                            extra_error_label.text = err or 'Hiba történt'
                            extra_error_label.set_visibility(True)

                    add_btn.on_click(_toggle_add_form)
                    save_extra_btn.on_click(_do_add_extra)

                # ── Árajánlat gomb (aktív munka) ──────────────────────────────
                with ui.element('div').style(
                    f'margin-top: 16px; border-top: 1px solid {BORDER}; padding-top: 16px;'
                ):
                    def _open_quote(wid=work_order_id, woo=wo):
                        render_quote_panel(
                            work_order_id=wid,
                            client_name=woo.client.name if woo.client else '',
                            client_contact=woo.client.contact_info if woo.client else '',
                            description=woo.description,
                        )
                    ui.button('Árajánlat', on_click=_open_quote).props('outline no-caps').style(
                        f'color: {ACCENT}; border-color: {ACCENT};'
                    )

            elif wo.status == WORK_STATUS_FELFUGGESZTETT:
                with ui.row().style('gap: 8px; flex-wrap: wrap;'):
                    ui.button(
                        'Aktivál',
                        on_click=lambda wid=work_order_id: _do_reactivate(wid),
                    ).classes('asz-btn-primary').props('unelevated no-caps')
                    ui.button(
                        'Lezár',
                        on_click=lambda: _confirm_close_dialog.open(),
                    ).props('outline no-caps').style(
                        'color: #B84040; border-color: #B84040;'
                    )
                    ui.button(
                        'Lemondott',
                        on_click=lambda: _confirm_cancel_dialog.open(),
                    ).props('outline no-caps').style(
                        'color: #7A7A7A; border-color: #7A7A7A;'
                    )
            # lezárt / lemondott → Becsült vs. tényleges szekció + Árajánlat gomb
            if wo.status in (WORK_STATUS_LEZART, WORK_STATUS_LEMONDOTT):
                # ── Becsült vs. tényleges összefoglaló ────────────────────────
                with ui.element('div').style(
                    f'margin-top: 16px; border-top: 1px solid {BORDER}; padding-top: 16px;'
                ):
                    ui.label('Becsült vs. tényleges idő').style(
                        f'font-size: 16px; font-weight: 700; color: {TEXT_PRIMARY}; '
                        f'display: block; margin-bottom: 12px;'
                    )
                    render_history_panel(wo)

                with ui.element('div').style('margin-top: 16px;'):
                    def _open_quote_closed(wid=work_order_id, woo=wo):
                        render_quote_panel(
                            work_order_id=wid,
                            client_name=woo.client.name if woo.client else '',
                            client_contact=woo.client.contact_info if woo.client else '',
                            description=woo.description,
                        )
                    ui.button('Árajánlat', on_click=_open_quote_closed).props('outline no-caps').style(
                        f'color: {ACCENT}; border-color: {ACCENT};'
                    )

    def _show_work_order(work_order_id: int):
        state['work_order_id'] = work_order_id
        wo = get_work_order_by_id(work_order_id)
        if wo is None:
            placeholder.set_visibility(True)
            detail_container.set_visibility(False)
            return
        placeholder.set_visibility(False)
        detail_container.set_visibility(True)
        _render_detail_content(wo)

    return {'show_work_order': _show_work_order}
