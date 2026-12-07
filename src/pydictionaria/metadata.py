import dataclasses

from clldutils.jsonlib import load


@dataclasses.dataclass
class Author:
    name: str
    affiliation: str | None = None
    primary: bool = True
    email: str | None = None
    url: str | None = None


@dataclasses.dataclass(frozen=True)
class Language:
    id: str
    name: str
    glottocode: str
    isocode: str | None = None

    @classmethod
    def from_json(cls, d):
        if 'id' not in d:
            d['id'] = d.get('isocode') or d.get('glottocode')
        assert d['id'], 'No valid language id'
        return cls(**d)


@dataclasses.dataclass
class Properties:
    marker_map: dict[str, str] = dataclasses.field(default_factory=dict)

    sense_map: dict[str, str] = dataclasses.field(default_factory=dict)
    entry_map: dict[str, str] = dataclasses.field(default_factory=dict)
    example_map: dict[str, str] = dataclasses.field(default_factory=dict)

    custom_fields: list[str] = dataclasses.field(default_factory=list)
    labels: dict[str, str] = dataclasses.field(default_factory=dict)
    metalanguages: dict[str, str] = dataclasses.field(default_factory=dict)
    entry_sep: str | None = None
    sense_sep: str | None = None
    second_tab: list[str] = dataclasses.field(default_factory=list)
    entry_custom_order: list[str] = dataclasses.field(default_factory=list)
    title: str | None = None
    link_regex: str | None = None
    process_links_in_markers: list[str] = dataclasses.field(default_factory=list)
    media_lookup: list[str] = dataclasses.field(default_factory=list)
    flexref_map: dict[str, str] = dataclasses.field(default_factory=dict)
    entry_id: str | None = None
    example_id: str | None = None
    custom_example_fields: list[str] = dataclasses.field(default_factory=list)
    sense_custom_order: list[str] = dataclasses.field(default_factory=list)
    media_caption_marker: str | None = None
    cross_references: list[str] = dataclasses.field(default_factory=list)
    sources: dict[str, str] = dataclasses.field(default_factory=dict)
    link_label_marker: str | None = None
    encoding: str | None = None
    gloss_ref: str | None = None
    example_custom_order: list[str] = dataclasses.field(default_factory=list)
    image: dict[str, str] = dataclasses.field(default_factory=dict)

    def get(self, key, default=None):
        return getattr(self, key, default)

    def __contains__(self, item):
        return hasattr(self, item)

    def __getitem__(self, item):
        try:
            return getattr(self, item)
        except AttributeError:  # pragma: no cover
            raise KeyError(item)

    def __setitem__(self, key, value):
        assert hasattr(self, key), key
        setattr(self, key, value)


@dataclasses.dataclass(frozen=True)
class Metadata:
    authors: list[Author]
    language: Language
    properties: Properties
    doi: str | None = None
    number: int | None = None
    date_published: str | None = None

    @classmethod
    def from_json(cls, p):
        d = load(p)
        d['authors'] = [Author(**{'name': o} if isinstance(o, str) else o) for o in d['authors']]
        d['language'] = Language.from_json(d['language'])
        d['properties'] = Properties(**d['properties'])
        return cls(**d)

    def format_authors(self) -> str:
        res, in_with = [], False
        for i, a in enumerate(self.authors):
            assert (in_with and not a.primary) or (not in_with)
            if i > 0:
                sep = 'and'
                if (not a.primary) and (not in_with):
                    in_with = True
                    sep = 'with'
                res.append(sep)
            res.append(a.name)
        return ' '.join(res)

    def language_row(self):
        return {
            'ID': self.language.id,
            'Name': self.language.name,
            'ISO639P3code': self.language.isocode,
            'Glottocode': self.language.glottocode,
        }
