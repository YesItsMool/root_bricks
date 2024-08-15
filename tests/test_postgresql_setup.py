import src.root_bricks.core.tech_stack.database.postgresql as postgresql

def test_postgresql_setup(mock_subprocess_run):
    postgresql.setup()
    mock_subprocess_run.assert_called()

def test_postgresql_docker_configuration():
    config = postgresql.docker_configuration()
    assert "RUN apt-get install -y postgresql" in config
    assert "CMD [\"postgres\"]" in config
