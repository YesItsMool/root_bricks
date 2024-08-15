import src.root_bricks.core.tech_stack.frontend.angular as angular

def test_angular_setup(mock_subprocess_run):
    angular.setup()
    mock_subprocess_run.assert_called()

def test_angular_docker_configuration():
    config = angular.docker_configuration()
    assert "RUN npm install -g @angular/cli" in config
    assert "CMD [\"ng\", \"serve\"]" in config
