import src.root_bricks.core.tech_stack.backend.flask as flask

def test_flask_setup(mock_subprocess_run):
    flask.setup()
    mock_subprocess_run.assert_called()

def test_flask_docker_configuration():
    config = flask.docker_configuration()
    assert "COPY requirements.txt" in config
    assert "CMD [\"python\", \"app.py\"]" in config
