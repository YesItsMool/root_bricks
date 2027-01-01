import platform
from unittest.mock import patch

import pytest

# On Windows with Python 3.10/3.11, platform.system() invokes subprocess
# ("ver") on its first call; cache uname before the autouse mock intercepts it.
platform.uname()


@pytest.fixture(autouse=True)
def mock_subprocess_run():
    with patch('subprocess.run') as mock_run:
        yield mock_run
