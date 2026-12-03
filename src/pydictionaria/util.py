import re

ID_SEP_PATTERN = re.compile(r',|;')


def split_ids(s, sep=ID_SEP_PATTERN):
    return sorted({id_.strip() for id_ in sep.split(s) if id_.strip()})
