import src.root_bricks.core.tech_stack.frontend.vue as vue

def test_vue_setup(mock_subprocess_run):
    vue.setup()
    mock_subprocess_run.assert_called()

def test_vue_docker_configuration():
    config = vue.docker_configuration()
    assert "RUN npm run build" in config
    assert "CMD [\"npm\", \"run\", \"serve\"]" in config
