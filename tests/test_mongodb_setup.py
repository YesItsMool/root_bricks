import src.root_bricks.core.tech_stack.database.mongodb as mongodb

def test_mongodb_setup(mock_subprocess_run):
    mongodb.setup()
    mock_subprocess_run.assert_called()

def test_mongodb_docker_configuration():
    config = mongodb.docker_configuration()
    assert "RUN apt-get install -y mongodb" in config
    assert "CMD [\"mongod\"]" in config
