import logging

from pydictionaria import log


def test_log(caplog):
    with caplog.at_level(logging.INFO):
        log.info('entry', 'stuff', marker='xy', content='test')
    assert caplog.records
    assert 'xy' in caplog.records[-1].message
