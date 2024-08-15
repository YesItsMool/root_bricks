import src.root_bricks.core.tech_stack.frontend.react as react

def test_react_setup(mock_subprocess_run):
    react.setup()
    mock_subprocess_run.assert_called()

def test_react_docker_configuration():
    config = react.docker_configuration()
    assert "RUN npm run build" in config
    assert "CMD [\"npm\", \"start\"]" in config
