from datetime import date

from nicegui import ui

from services.capacity_service import get_capacity_load_info

# Design tokenek
ACCENT = '#7C5C3E'
SURFACE = '#FFFFFF'
BORDER = '#E8E0D5'
TEXT_PRIMARY = '#2C2420'
TEXT_SECONDARY = '#7A6B5E'

_LOAD_COLORS = {
    'szabad': '#5A8A5A',
    'reszben_telitett': '#C4873A',
    'teli': '#B84040',
}
_LOAD_LABELS = {
    'szabad': 'Szabad kapacitás',
    'reszben_telitett': 'Részben telített',
    'teli': 'Teli',
}


def render_dashboard() -> dict:
    """Dashboard panel rendelése — KapacitásBanner a jobb panelben.

    Returns:
        {'refresh': fn} — a dashboard adatainak frissítéséhez.
    """
    container = ui.element('div').style('width: 100%; padding: 16px;')

    def _render():
        container.clear()
        try:
            info = get_capacity_load_info()
        except Exception:
            with container:
                ui.label('A kapacitásadatok betöltése sikertelen.').style(
                    f'color: {TEXT_SECONDARY}; font-size: 14px;'
                )
            return

        earliest: date = info['earliest_start_date']
        total_hours: float = info['total_remaining_hours']
        working_days: int = info['working_days_remaining']
        load_level: str = info['load_level']
        load_color = _LOAD_COLORS.get(load_level, '#A89E95')
        load_label = _LOAD_LABELS.get(load_level, load_level)

        today = date.today()
        days_from_today = (earliest - today).days

        with container:
            with ui.element('div').style(
                f'background: {SURFACE}; border: 1px solid {BORDER}; '
                f'border-radius: 8px; padding: 20px 24px; '
                f'box-shadow: 0 1px 4px rgba(44,36,32,0.06); margin-bottom: 16px;'
            ):
                # Terhéltési státusz badge
                ui.label(load_label).style(
                    f'font-size: 12px; font-weight: 600; color: {load_color}; '
                    f'background: {load_color}22; border-radius: 4px; '
                    f'padding: 2px 10px; display: inline-block; margin-bottom: 12px;'
                )

                # Főszám: legkorábbi vállalható dátum
                ui.label(earliest.strftime('%Y. %m. %d.')).style(
                    f'font-size: 18px; font-weight: 700; color: {ACCENT}; '
                    f'display: block; margin-bottom: 4px;'
                )

                # Alső sorban: még hány nap
                if days_from_today <= 0:
                    days_text = 'Ma vállalható'
                elif days_from_today == 1:
                    days_text = 'Holnap vállalható'
                else:
                    days_text = f'{days_from_today} nap múlva'
                ui.label(days_text).style(
                    f'font-size: 14px; color: {TEXT_SECONDARY}; '
                    f'display: block; margin-bottom: 12px;'
                )

                # Terhéléscsík (div-alapú progress bar)
                pct = min(working_days / 15, 1.0) * 100
                with ui.element('div').style(
                    f'height: 8px; background: {BORDER}; border-radius: 4px; '
                    f'overflow: hidden; margin-bottom: 12px;'
                ):
                    ui.element('div').style(
                        f'height: 100%; width: {pct}%; '
                        f'background: {load_color}; border-radius: 4px;'
                    )

                # Összegző sor: munkanapok + hátralévő órák
                with ui.row().style('gap: 24px; align-items: flex-start;'):
                    with ui.element('div'):
                        ui.label(f'{working_days} munkanap').style(
                            f'font-size: 14px; font-weight: 600; color: {TEXT_PRIMARY}; '
                            f'display: block;'
                        )
                        ui.label('hátralévő munkanap').style(
                            f'font-size: 12px; color: {TEXT_SECONDARY}; display: block;'
                        )
                    with ui.element('div'):
                        ui.label(f'{total_hours:.1f} óra').style(
                            f'font-size: 14px; font-weight: 600; color: {TEXT_PRIMARY}; '
                            f'display: block;'
                        )
                        ui.label('összes hátralévő munka').style(
                            f'font-size: 12px; color: {TEXT_SECONDARY}; display: block;'
                        )

    _render()
    return {'refresh': _render}
