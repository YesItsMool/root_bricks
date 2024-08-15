import src.root_bricks.core.tech_stack.backend.express as express

def test_express_setup(mock_subprocess_run):
    express.setup()
    mock_subprocess_run.assert_called()

def test_express_docker_configuration():
    config = express.docker_configuration()
    assert "COPY package.json" in config
    assert "CMD [\"node\", \"index.js\"]" in config
