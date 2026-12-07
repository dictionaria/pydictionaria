"""
Create CLDF release version of a submission in its own repository
"""
import re
import mimetypes

from bs4 import BeautifulSoup
from cldfbench.dataset import Dataset
from cldfbench.cli_util import with_dataset, add_dataset_spec
from clldutils import jsonlib

LICENSE = "CC-BY-4.0"

ORG_URL = "https://github.com/dictionaria"
README_TEMPLATE = """\
# {{title}}

> by {{authors}}

This repository contains the data underlying the published version of the dictionary
at [Dictionaria]({{url}}) as [CLDF](https://cldf.clld.org)
[Dictionary](cldf)
[![CLDF validation]({0}/{{id}}/workflows/CLDF-validation/badge.svg)]({0}/{{id}}/actions?query=workflow%3ACLDF-validation)

Releases of this repository are archived with and accessible through
[ZENODO](https://zenodo.org/communities/dictionaria) and the latest release
is published on the [Dictionaria website](https://dictionaria.clld.org).

{{intro}}
""".format(ORG_URL)


def register(parser):
    add_dataset_spec(parser)


def igt_to_table(soup, div):
    """
    """
    morphemes, glosses = [], []
    ot = div.find('div', class_='object-language')
    tt = div.find('div', class_='translation')
    sn = div.find('div', class_='sentence-number')

    def coalesce(e):
        return e or soup.new_tag('td')

    for d in div.find_all('div', class_='gloss-unit'):
        morphemes.append(coalesce(d.find('div', class_='morpheme')))
        glosses.append(coalesce(d.find('div', class_='gloss')))

    table = soup.new_tag('table')
    tbody = soup.new_tag('tbody')
    tbody.append('\n')

    tr = soup.new_tag('tr')
    if sn:
        nr = soup.new_tag('td')
        s = soup.new_tag('strong')
        s.string = div.find('div', class_='sentence-number').string
        nr.append(s)
        tr.append(nr)
    ot.name = 'td'
    ot['colspan'] = len(morphemes)
    tr.append(ot)
    tbody.append(tr)
    tbody.append('\n')

    tr = soup.new_tag('tr')
    if sn:
        tr.append(soup.new_tag('td'))
    for m in morphemes:
        m.name = 'td'
        tr.append(m)
    tbody.append(tr)
    tbody.append('\n')

    tr = soup.new_tag('tr')
    if sn:
        tr.append(soup.new_tag('td'))
    for m in glosses:
        m.name = 'td'
        tr.append(m)
    tbody.append(tr)
    tbody.append('\n')

    tr = soup.new_tag('tr')
    if sn:
        tr.append(soup.new_tag('td'))
    tt.name = 'td'
    tt['colspan'] = len(morphemes)
    tr.append(tt)
    tbody.append(tr)
    tbody.append('\n')

    table.append(tbody)
    div.replace_with(table)


class MediaRefToUrl:
    pattern = re.compile('MediaTable#cldf:(?P<id>[0-9a-fA-F]{32})')

    def __init__(self, dataset: Dataset):
        self.dataset = dataset

    def __call__(self, match):
        media = self.dataset.media_catalog[match.group('id')]
        fname = f'{media.id}{mimetypes.guess_extension(media.mediaType)}'
        return f"https://s3.nexus.mpcdf.mpg.de/eva-dlce-dictionaria-{self.dataset.id}/{fname}"

    def replace(self, text):
        return re.sub(self.pattern, self, text)


def release(dataset: Dataset, _args):
    intro = BeautifulSoup(
        (dataset.raw_dir / 'intro.md').read_text(encoding='utf-8'),
        'html.parser')

    for div in intro.find_all('div', class_='sentence-wrapper'):
        igt_to_table(intro, div)

    md = jsonlib.load(dataset.etc_dir / 'md.json')
    metadata_json = dataset.dir / 'metadata.json'
    cb_metadata = jsonlib.load(metadata_json)

    id_ = dataset.id
    url = 'https://dictionaria.clld.org/contributions/' + dataset.id
    title = (
        md['properties'].get('title')
        or cb_metadata.get('title')
        or md['language']['name'] + ' dictionary')

    cb_metadata['id'] = id_
    cb_metadata['title'] = title
    cb_metadata['license'] = LICENSE
    cb_metadata['url'] = url
    jsonlib.dump(cb_metadata, metadata_json, indent=4)

    readme_kwargs = {
        'id': id_,
        'url': url,
        'intro': MediaRefToUrl(dataset).replace(str(intro)),
        'title': title,
        'authors': dataset.md.format_authors(),
    }
    (dataset.dir / 'README.md').write_text(
        README_TEMPLATE.format(**readme_kwargs), encoding='utf-8')

    zenodo_md = {
        "title": f"dictionaria/{id_}: {title}",
        "access_right": "open",
        "keywords": ["cldf:Dictionary", "linguistics"],
        "creators": [{"name": a['name'] if isinstance(a, dict) else a} for a in md['authors']],
        "communities": [
            {"identifier": "cldf-datasets"},
            {"identifier": "clld"},
            {"identifier": "dictionaria"},
        ],
        "upload_type": "dataset",
        "license": {
            "id": LICENSE,
        },
    }
    if cb_metadata.get('citation'):
        zenodo_md['description'] = cb_metadata['citation']
    jsonlib.dump(zenodo_md, dataset.dir / '.zenodo.json', indent=4)


def run(args):
    with_dataset(args, release)
