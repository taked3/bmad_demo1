"""Lezárt munkák becsült vs. tényleges idő összefoglaló — Story 4.4."""
from nicegui import ui

# Design tokenek
ACCENT = '#7C5C3E'
BORDER = '#E8E0D5'
TEXT_PRIMARY = '#2C2420'
TEXT_SECONDARY = '#7A6B5E'
COLOR_BETTER = '#5A8A5A'   # actual < estimated → zöld
COLOR_WORSE = '#B84040'    # actual > estimated → piros
COLOR_EQUAL = TEXT_SECONDARY


def render_history_panel(wo) -> None:
    """Becsült vs. tényleges idő összefoglaló szekció renderelése.

    Args:
        wo: WorkOrder objektum eager-loaded phases-szel.
    """
    if not wo.phases:
        ui.label('Nincsenek fázisadatok.').style(
            f'font-size: 14px; color: {TEXT_SECONDARY}; display: block;'
        )
        return

    phases_sorted = sorted(wo.phases, key=lambda p: p.sequence)

    total_estimated = 0.0
    total_actual = 0.0

    with ui.element('div').style('width: 100%;'):
        # ── Fejléc sor ─────────────────────────────────────────────────────
        with ui.element('div').style(
            f'display: grid; grid-template-columns: 2fr 1fr 1fr 1fr; '
            f'gap: 0; border-bottom: 2px solid {BORDER}; padding-bottom: 6px; '
            f'margin-bottom: 6px;'
        ):
            ui.label('Fázis').style(
                f'font-size: 13px; font-weight: 600; color: {TEXT_SECONDARY};'
            )
            ui.label('Becsült (h)').style(
                f'font-size: 13px; font-weight: 600; color: {TEXT_SECONDARY}; text-align: right;'
            )
            ui.label('Tényleges (h)').style(
                f'font-size: 13px; font-weight: 600; color: {TEXT_SECONDARY}; text-align: right;'
            )
            ui.label('Különbség').style(
                f'font-size: 13px; font-weight: 600; color: {TEXT_SECONDARY}; text-align: right;'
            )

        # ── Fázis sorok ────────────────────────────────────────────────────
        for phase in phases_sorted:
            est = phase.estimated_hours or 0.0
            act = phase.actual_hours or 0.0
            diff = act - est
            total_estimated += est
            total_actual += act

            if diff < 0:
                diff_color = COLOR_BETTER
                diff_text = f'−{abs(diff):.1f}'
                diff_prefix = '−'
            elif diff > 0:
                diff_color = COLOR_WORSE
                diff_text = f'+{diff:.1f}'
                diff_prefix = '+'
            else:
                diff_color = COLOR_EQUAL
                diff_text = '0.0'
                diff_prefix = ''

            row_bg = '' if phase.sequence % 2 == 0 else 'background: #FAFAF8;'
            with ui.element('div').style(
                f'display: grid; grid-template-columns: 2fr 1fr 1fr 1fr; '
                f'gap: 0; padding: 4px 0; {row_bg}'
            ):
                ui.label(phase.phase_name).style(
                    f'font-size: 14px; color: {TEXT_PRIMARY};'
                )
                ui.label(f'{est:.1f}').style(
                    f'font-size: 14px; color: {TEXT_PRIMARY}; text-align: right;'
                )
                ui.label(f'{act:.1f}').style(
                    f'font-size: 14px; color: {TEXT_PRIMARY}; text-align: right;'
                )
                ui.label(diff_text).style(
                    f'font-size: 14px; font-weight: 600; color: {diff_color}; text-align: right;'
                )

        # ── Összesítő sor ──────────────────────────────────────────────────
        total_diff = total_actual - total_estimated
        if total_diff < 0:
            total_diff_color = COLOR_BETTER
            total_diff_text = f'−{abs(total_diff):.1f}'
        elif total_diff > 0:
            total_diff_color = COLOR_WORSE
            total_diff_text = f'+{total_diff:.1f}'
        else:
            total_diff_color = COLOR_EQUAL
            total_diff_text = '0.0'

        with ui.element('div').style(
            f'display: grid; grid-template-columns: 2fr 1fr 1fr 1fr; '
            f'gap: 0; border-top: 2px solid {BORDER}; padding-top: 6px; margin-top: 6px;'
        ):
            ui.label('Összesen').style(
                f'font-size: 14px; font-weight: 700; color: {TEXT_PRIMARY};'
            )
            ui.label(f'{total_estimated:.1f}').style(
                f'font-size: 14px; font-weight: 700; color: {TEXT_PRIMARY}; text-align: right;'
            )
            ui.label(f'{total_actual:.1f}').style(
                f'font-size: 14px; font-weight: 700; color: {TEXT_PRIMARY}; text-align: right;'
            )
            ui.label(total_diff_text).style(
                f'font-size: 14px; font-weight: 700; color: {total_diff_color}; text-align: right;'
            )
