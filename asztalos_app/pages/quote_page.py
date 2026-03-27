"""Árajánlat panel — Story 4.2 + 4.3.

A `render_quote_panel()` függvény egy NiceGUI dialógust épít fel az árajánlat
adatainak megjelenítéséhez, szerkesztéséhez és nyomtatásához / PDF mentéséhez.

Nyomtatás: böngésző natív window.print() hívás — nincs külön Python PDF könyvtár.
"""
from nicegui import ui

from services.capacity_service import calculate_earliest_start
from services.quote_service import create_quote, get_quote

# Design tokenek
ACCENT = '#7C5C3E'
BORDER = '#E8E0D5'
TEXT_PRIMARY = '#2C2420'
TEXT_SECONDARY = '#7A6B5E'
SURFACE = '#FFFFFF'


def render_quote_panel(work_order_id: int, client_name: str, client_contact: str,
                       description: str, on_close=None) -> None:
    """Árajánlat szerkesztő / megtekintő dialog megnyitása.

    Args:
        work_order_id: A munka azonosítója.
        client_name: Ügyfél neve (előre kitöltve, csak olvasható).
        client_contact: Ügyfél elérhetősége (előre kitöltve, csak olvasható).
        description: Munka leírása (előre kitöltve, csak olvasható).
        on_close: Callback meghívása a dialog bezárásakor.
    """
    existing = get_quote(work_order_id)
    earliest = calculate_earliest_start()
    default_deadline = earliest.isoformat() if earliest else ""

    with ui.dialog() as dialog, ui.card().classes('asz-print-area').style('min-width: 480px; max-width: 640px;'):
        ui.label('Árajánlat').style(
            f'font-size: 18px; font-weight: 700; color: {TEXT_PRIMARY}; '
            f'display: block; margin-bottom: 16px;'
        )

        # ── Csak olvasható ügyfél / munka adatok ──────────────────────────────
        with ui.element('div').style(
            f'background: #F7F3EE; border: 1px solid {BORDER}; '
            f'border-radius: 6px; padding: 12px 16px; margin-bottom: 16px;'
        ):
            ui.label(client_name).style(
                f'font-size: 15px; font-weight: 600; color: {TEXT_PRIMARY}; display: block;'
            )
            if client_contact:
                ui.label(client_contact).style(
                    f'font-size: 13px; color: {TEXT_SECONDARY}; display: block;'
                )
            ui.label(description).style(
                f'font-size: 14px; color: {TEXT_PRIMARY}; '
                f'margin-top: 8px; display: block;'
            )

        # ── Szerkeszthető mezők ────────────────────────────────────────────────
        initial_material = existing['material_cost'] if existing else 0.0
        initial_labor = existing['labor_cost'] if existing else 0.0
        initial_deadline = existing['deadline'] if existing else default_deadline

        material_input = (
            ui.number('Anyagköltség (Ft)', min=0, step=1000, format='%.0f',
                      value=initial_material)
            .props('outlined dense')
            .style('width: 100%; margin-bottom: 8px;')
        )
        labor_input = (
            ui.number('Munkadíj (Ft)', min=0, step=1000, format='%.0f',
                      value=initial_labor)
            .props('outlined dense')
            .style('width: 100%; margin-bottom: 8px;')
        )

        # Összesen (csak olvasható, dinamikusan frissül)
        total_label = ui.label(
            f'Összesen: {int(initial_material + initial_labor):,} Ft'
        ).style(
            f'font-size: 14px; font-weight: 600; color: {ACCENT}; '
            f'display: block; margin-bottom: 8px;'
        )

        def _update_total():
            m = material_input.value or 0
            l_ = labor_input.value or 0
            total_label.text = f'Összesen: {int(m + l_):,} Ft'

        material_input.on_change(lambda e: _update_total())
        labor_input.on_change(lambda e: _update_total())

        deadline_input = (
            ui.input('Vállalt határidő (ÉÉÉÉ-HH-NN)', value=initial_deadline)
            .props('outlined dense')
            .style('width: 100%; margin-bottom: 8px;')
        )
        ui.label('Alapértelmezett: legkorábbi vállalható dátum — szerkeszthető').style(
            f'font-size: 12px; color: {TEXT_SECONDARY}; display: block; margin-bottom: 12px;'
        )

        # Visszajelzés
        error_label = ui.label('').style(
            'color: #B84040; font-size: 13px; display: block; margin-bottom: 4px;'
        )
        error_label.set_visibility(False)
        feedback_label = ui.label('✓ Mentve').style(
            'color: #5A8A5A; font-size: 13px; display: block;'
        )
        feedback_label.set_visibility(False)

        def _save():
            error_label.set_visibility(False)
            feedback_label.set_visibility(False)
            m = material_input.value
            l_ = labor_input.value
            dl = deadline_input.value
            if m is None or m < 0:
                error_label.text = 'Az anyagköltség nem lehet negatív'
                error_label.set_visibility(True)
                return
            if l_ is None or l_ < 0:
                error_label.text = 'A munkadíj nem lehet negatív'
                error_label.set_visibility(True)
                return
            if not dl or not dl.strip():
                error_label.text = 'A vállalt határidő megadása kötelező'
                error_label.set_visibility(True)
                return
            ok, err = create_quote(work_order_id, float(m), float(l_), dl.strip())
            if ok:
                feedback_label.set_visibility(True)
                ui.timer(2.0, lambda: feedback_label.set_visibility(False), once=True)
            else:
                error_label.text = err or 'Hiba történt'
                error_label.set_visibility(True)

        def _close():
            dialog.close()
            if on_close:
                on_close()

        def _print():
            """Böngésző natív nyomtatási párbeszédablak megnyitása."""
            ui.run_javascript("window.print()")

        with ui.row().style('justify-content: flex-end; gap: 8px; margin-top: 8px;'):
            ui.button('Bezár', on_click=_close).props('flat no-caps')
            ui.button('Nyomtatás', on_click=_print).props('outline no-caps').style(
                f'color: {ACCENT}; border-color: {ACCENT};'
            )
            ui.button('PDF mentése', on_click=_print).props('outline no-caps').style(
                f'color: {ACCENT}; border-color: {ACCENT};'
            )
            save_btn = (
                ui.button('Mentés', on_click=_save)
                .classes('asz-btn-primary')
                .props('unelevated no-caps')
            )

        # Ha már van mentett adat, mutatjuk mikor készült
        if existing and existing.get('generated_at'):
            gen_str = existing['generated_at'].strftime('%Y. %m. %d. %H:%M')
            ui.label(f'Utoljára mentve: {gen_str}').style(
                f'font-size: 12px; color: {TEXT_SECONDARY}; margin-top: 8px; display: block;'
            )

    # ── Nyomtatási CSS injektálása ────────────────────────────────────────────
    ui.add_head_html('''<style>
@media print {
  /* A dialógus alapú UI elemek elrejtése nyomtatásnál */
  .q-dialog__backdrop,
  .q-layout,
  .q-header,
  .q-drawer,
  .q-footer,
  .q-page-container > *:not(.asz-print-area) {
    display: none !important;
  }
  /* Csak a nyomtatási terület jelenik meg */
  .asz-print-area {
    display: block !important;
    position: fixed;
    top: 0; left: 0;
    width: 100%;
    padding: 24px;
    font-family: "Segoe UI", system-ui, sans-serif;
    font-size: 13pt;
    color: #000;
  }
  /* Gombok ne jelenjenek meg */
  .q-btn { display: none !important; }
  /* Beviteli mezők csak olvasható értékként jelennek meg */
  .q-field__control { border: none !important; box-shadow: none !important; }
}
</style>''')

    dialog.open()
