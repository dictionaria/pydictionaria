import json

from pydictionaria.media import Catalog


def test_Catalog(test_data):
    cat = Catalog.from_json(test_data / 'media.json')
    assert len(list(cat.iter_media_rows('x'))) == 265
    rows = [{'Media_IDs': ['25fea1ddf6feee215b0a722d9fb9f439']}]
    cat.add_derived_media_references(rows)
    assert len(rows[0]['Media_IDs']) == 3
    assert list(cat.entries.values())[0].fname_variants
    assert 'x' not in cat
