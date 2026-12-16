from streamlit.testing.v1 import AppTest

def test_app_loads():
    at = AppTest.from_file("../app.py", default_timeout=60).run()
    assert not at.exception, at.exception
