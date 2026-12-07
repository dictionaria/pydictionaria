"""
Media files associated with dictionaires are supported as follows:

- We expect the files to be deposited on Zenodo (possibly in multiple deposits).
- A catalog of the deposited files should be available in a repo's `etc/media.json`.
- This catalog lists metadata of files keyed by md5sum.
- Derived files must be listed explicitly in the catalog, as "sub-catalogs" nested in a file's
  metadata under the key "derived".
"""
import re
import pathlib
import functools
import dataclasses
import unicodedata

from transliterate import translit
from clldutils.jsonlib import load

DOWNLOAD_URL_PATTERN = re.compile("https://zenodo.org/records/(?P<did>[0-9]+)/files/")
ZENODO_DOI_FORMAT = '10.5281/zenodo.{}'
MD5_TYPE = str


@dataclasses.dataclass(frozen=True)
class CoreEntry:
    id: MD5_TYPE
    downloadUrl: str  # noqa: N815
    pathInZip: str  # noqa: N815
    mediaType: str  # noqa: N815
    fname: str
    type: str | None = None

    @functools.cached_property
    def deposit_id(self):
        "https://zenodo.org/records/24821131/files/daakaka-media.zip"
        return DOWNLOAD_URL_PATTERN.match(self.downloadUrl).group('did')

    def as_media_row(self):
        return {
            'ID': self.id,
            'Name': self.fname,
            'Download_URL': self.downloadUrl,
            'Path_In_Zip': self.pathInZip,
            'Media_Type': self.mediaType,
        }


@dataclasses.dataclass(frozen=True)
class Entry(CoreEntry):
    sid: str | None = None
    size: int | None = None
    derived: dict[MD5_TYPE, CoreEntry] = dataclasses.field(default_factory=dict)

    @functools.cached_property
    def deposit_ids(self) -> set[str]:
        dids = {super().deposit_id}
        for se in self.derived.values():
            dids.add(se.deposit_id)
        return dids

    def iter_media_rows(self, language_id: str):
        row = self.as_media_row()
        row.update(Language_ID=language_id, size=self.size)
        yield row
        for dspec in self.derived.values():
            row = dspec.as_media_row()
            row.update(Main_Entry=self.id)
            yield row

    @functools.cached_property
    def fname_variants(self):
        """Variants of the associated filename which may be used to reference the the media item."""
        fsname = functools.partial(unicodedata.normalize, 'NFC')
        fname = pathlib.Path(self.fname)
        return set([
            fsname(self.fname),
            fsname(fname.stem),
            fsname(fname.stem) + fname.suffix.upper(),
            fsname(fname.stem) + fname.suffix.lower(),
            translit(self.fname, 'ru', reversed=True)])


@dataclasses.dataclass(frozen=True)
class Catalog:
    entries: dict[MD5_TYPE, Entry] = dataclasses.field(default_factory=dict)

    @classmethod
    def from_json(cls, p):
        entries = {}
        for md5, entry in load(p).items():
            if 'derived' in entry:
                entry['derived'] = {k: CoreEntry(id=k, **v) for k, v in entry['derived'].items()}
            entries[md5] = Entry(id=md5, **entry)
        return cls(entries=entries)

    @functools.cached_property
    def zenodo_dois(self) -> list[str]:
        dids = set()
        for e in self.entries.values():
            dids |= e.deposit_ids
        return sorted(f'https://doi.org/{ZENODO_DOI_FORMAT.format(did)}' for did in dids)

    @functools.cached_property
    def _dict(self):
        res = {}
        for k, v in self.entries.items():
            res[k] = v
            for kk, vv in v.derived.items():
                res[kk] = vv
        return res

    def iter_media_rows(self, language_id):
        """Yield rows for MediaTable."""
        for entry in self.entries.values():
            yield from entry.iter_media_rows(language_id)

    def __getitem__(self, item):
        return self._dict[item]

    def __contains__(self, item):
        return item in self._dict

    def __iter__(self):
        return iter(self.entries.values())

    def add_derived_media_references(self, rows, mediaReference_col: str = 'Media_IDs'):
        for row in rows:
            if row.get(mediaReference_col):
                mids = set()
                for mid in row[mediaReference_col]:
                    mids.add(mid)
                    if hasattr(self[mid], 'derived'):
                        mids |= set(self[mid].derived)
                row[mediaReference_col] = sorted(mids)
