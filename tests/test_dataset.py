import shutil

import pytest
from pycldf import Dictionary

from pydictionaria.dataset import *


@pytest.fixture
def dataset(tmp_path, test_data):
    etc_dir = tmp_path / 'etc'
    etc_dir.mkdir()
    shutil.copy(test_data / 'media.json', etc_dir)
    shutil.copy(test_data / 'sub_sfm' / 'md.json', etc_dir)
    raw_dir = tmp_path / 'raw'
    raw_dir.mkdir()
    shutil.copy(test_data / 'sub_sfm' / 'db.sfm', raw_dir)

    class DS(Dataset):
        id = 'test'
        dir = tmp_path

    return DS()


def test_media_catalog(dataset):
    assert dataset.media_catalog


def test_cldf_log(dataset):
    with dataset.cldf_log() as log:
        log.info('test')
    assert dataset.dir.joinpath('cldf.log').exists()


def test_process(dataset, tmp_path):
    sfm = dataset.get_sfm(preprocessor=lambda e: e, reorganize=lambda e: e)
    with dataset.cldf_log() as log:
        tables = dataset.process_sfm(sfm, log)
    cldf = Dictionary.in_dir(tmp_path)
    dataset.make_schema(cldf, tables)
    dataset.add_properties(cldf)
    assert dataset.md.language_row()
