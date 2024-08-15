import src.root_bricks.core.tech_stack.backend.django as django

def test_django_setup(mock_subprocess_run):
    django.setup()
    mock_subprocess_run.assert_called()

def test_django_docker_configuration():
    config = django.docker_configuration()
    assert "COPY requirements.txt" in config
    assert "CMD [\"python\", \"manage.py\", \"migrate\"]" in config
