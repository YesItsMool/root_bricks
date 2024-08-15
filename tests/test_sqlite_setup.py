import src.root_bricks.core.tech_stack.database.sqlite as sqlite

def test_sqlite_setup(mock_subprocess_run):
    sqlite.setup()
    mock_subprocess_run.assert_called()

def test_sqlite_docker_configuration():
    config = sqlite.docker_configuration()
    assert "RUN apt-get install -y sqlite3" in config
