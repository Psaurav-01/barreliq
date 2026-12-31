"""Every dashboard page opens without an error, before and after the real curve ends."""
from pathlib import Path

import pytest

testing = pytest.importorskip("streamlit.testing.v1")
APP = str(Path(__file__).resolve().parent.parent / "app.py")
PAGES = ["Overview", "Blotter", "Market data", "Positions", "Valuation", "P&L", "Risk and limits", "Refinery hedge", "Settlement"]


@pytest.fixture(scope="module")
def app():
    return testing.AppTest.from_file(APP, default_timeout=120).run()


@pytest.mark.parametrize("day", ["2024-03-08", "2024-04-05", "2024-05-13", "2024-07-08"])
@pytest.mark.parametrize("page", PAGES)
def test_page_opens(app, page, day):
    app.sidebar.radio[0].set_value(page)
    app.sidebar.select_slider[0].set_value(day).run()
    assert not app.exception


def test_filters_reduce_the_blotter(app):
    app.sidebar.radio[0].set_value("Blotter")
    app.sidebar.select_slider[0].set_value("2024-03-08").run()
    everything = len(app.dataframe[0].value)
    app.sidebar.multiselect[0].set_value(["PRODUCTS"]).run()
    shown = app.dataframe[0].value
    app.sidebar.multiselect[0].set_value([]).run()
    assert 0 < len(shown) < everything and set(shown.book) == {"PRODUCTS"}
