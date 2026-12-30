from unittest.mock import patch

import pytest


@pytest.fixture(autouse=True)
def mock_subprocess_run():
    with patch('subprocess.run') as mock_run:
        yield mock_run
