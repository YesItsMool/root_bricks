import src.root_bricks.core.tech_stack.database.mysql as mysql

def test_mysql_setup(mock_subprocess_run):
    mysql.setup()
    mock_subprocess_run.assert_called()

def test_mysql_docker_configuration():
    config = mysql.docker_configuration()
    assert "RUN apt-get install -y mysql-server" in config
    assert "CMD [\"mysqld\"]" in config
