import pytest

from pydictionaria.preprocess_lib import *
from pydictionaria.sfm_lib import Entry


@pytest.mark.parametrize(
    'in_',
    [
        [('src', 'stuff')],
        [('target', ''), ('src', 'stuff')],
        [('src', 'other'), ('target', 'stuff')],
    ]
)
def test_marker_fallback_entry(in_):
    e = Entry(in_)
    res = marker_fallback_entry(e, 'target', 'src')
    assert res.get('target') == 'stuff'


@pytest.mark.parametrize(
    'in_',
    [
        [('sn', ''), ('src', 'stuff'), ('sn', '')],
    ]
)
def test_marker_fallback_sense(in_):
    e = Entry(in_)
    res = marker_fallback_sense(e, 'target', 'src')
    assert res.get('target') == 'stuff'


def test_merge_markers():
    e = merge_markers(Entry([('x', 'x'), ('a', 'a'), ('b', 'b')]), old_markers=['a', 'b'], new_marker='c')
    assert e.get('c') == 'a: b'

    e = merge_markers(Entry([('a', 'a'), ('a', 'y'), ('b', 'b')]), old_markers=['a', 'b'], new_marker='c')
    assert e.get('c') == 'a', 'adjacent old markers are required'

    e = merge_markers(Entry([('a', 'a'), ('x', 'x'), ('b', 'b')]), old_markers=['a', 'b'], new_marker='c')
    assert e.get('c') == 'a', 'adjacent old markers are required'

    e = merge_markers(
        Entry([('a', 'a'), ('b', 'b')]),
        old_markers=['a', 'b'],
        new_marker='c',
        format_fn=lambda d: '*'.join(d.values()))
    assert e.get('c') == 'a*b'
