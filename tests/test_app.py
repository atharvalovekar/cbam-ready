from pathlib import Path

from streamlit.testing.v1 import AppTest

APP = str(Path(__file__).resolve().parents[1] / "app.py")


def test_app_runs_and_switches_profile():
    at = AppTest.from_file(APP, default_timeout=60)
    at.run()
    assert not at.exception
    at.sidebar.selectbox[0].select("Coal DRI + EAF billets").run()
    assert not at.exception
    assert at.metric[2].value.startswith("2.45")
