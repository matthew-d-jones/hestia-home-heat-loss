from unittest.mock import MagicMock

from hestia.ui import charts as heat_loss_charts
from hestia.domain.materials import MaterialType


def test_horizontal_charts_render_in_three_columns(monkeypatch):
    chart_columns = [MagicMock(), MagicMock(), MagicMock()]
    monkeypatch.setattr(heat_loss_charts.st, "columns", lambda count: chart_columns)

    heat_loss_charts.display_heat_loss_pie_charts(
        key_prefix="test",
        room_names=["Living room"],
        heat_loss_by_room=[100.0],
        air_change_heat_loss=60.0,
        conduction_heat_loss=40.0,
        heat_loss_by_material_type={MaterialType.WALL: 40.0},
        horizontal=True,
    )

    assert [column.plotly_chart.call_count for column in chart_columns] == [1, 1, 1]
    assert [column.text.call_count for column in chart_columns] == [1, 1, 1]
