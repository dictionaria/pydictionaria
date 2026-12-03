from pydictionaria.util import split_ids


def test_split_ids():
    assert split_ids('c, b; b, a.') == ['a.', 'b', 'c']
