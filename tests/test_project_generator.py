import src.root_bricks.core.project_generator as generator

def test_generate_project(mock_subprocess_run):
    details = {
        'project_name': 'TestProject',
        'frontend': 'React',
        'backend': 'Django',
        'database': 'PostgreSQL',
        'environment': 'development'
    }

    generator.generate_project(details)
    mock_subprocess_run.assert_called()
