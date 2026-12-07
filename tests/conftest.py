from pathlib import Path

import shutil
import pytest


@pytest.fixture
def test_data():
    return Path(__file__).parent / 'test_data'
