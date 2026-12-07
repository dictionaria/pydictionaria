import functools
import contextlib
import collections
from collections.abc import Callable

from cldfbench import CLDFSpec, Dataset as BaseDataset
from pycldf import Dataset as CLDFDataset

from pydictionaria import sfm2cldf
from .metadata import Metadata
from .media import Catalog
from .sfm_lib import Database, Entry


class Dataset(BaseDataset):
    def cldf_specs(self):
        return CLDFSpec(
            dir=self.cldf_dir,
            module='Dictionary',
            metadata_fname='cldf-metadata.json')

    @functools.cached_property
    def md(self) -> Metadata:
        return Metadata.from_json(self.etc_dir / 'md.json')

    @functools.cached_property
    def media_catalog(self) -> Catalog | None:
        p = self.etc_dir / 'media.json'
        if p.exists():
            return Catalog.from_json(p)
        return None  # pragma: no cover

    @contextlib.contextmanager
    def cldf_log(self):
        with open(self.dir / 'cldf.log', 'w', encoding='utf-8') as log_file:
            yield sfm2cldf.make_log(f'{self.md.language.id}.cldf', log_file)

    def get_sfm(
            self,
            preprocessor: Callable[[Entry], Entry | bool | None] | None = None,
            reorganize: Callable[[Database], Database] | None = None,
    ) -> Database:
        res = Database(
            self.raw_dir / 'db.sfm',
            marker_map=collections.ChainMap(
                self.md.properties.marker_map, sfm2cldf.DEFAULT_MARKER_MAP),
            entry_sep=self.md.properties.entry_sep or sfm2cldf.DEFAULT_ENTRY_SEP)
        if reorganize:
            res = reorganize(res)
        if preprocessor:
            res.visit(preprocessor)
        return res

    def process_sfm(self, sfm, cldf_log):
        return sfm2cldf.process_dataset(
            self.id,
            self.md.language.id,
            self.md.properties,
            sfm,
            sfm2cldf.load_examples(self.raw_dir / 'examples.sfm'),
            media_catalog=self.media_catalog,
            glosses_path=self.raw_dir / 'glosses.flextext',
            examples_log_path=self.dir / 'examples.log',
            glosses_log_path=self.dir / 'glosses.log',
            cldf_log=cldf_log)

    def make_schema(self, cldf: CLDFDataset, tables: sfm2cldf.Tables):
        sfm2cldf.make_cldf_schema(cldf, self.md.properties, tables)
        sfm2cldf.attach_column_titles(cldf, self.md.properties)

    def add_properties(self, cldf: CLDFDataset):
        cldf.properties['dc:creator'] = self.md.format_authors()
        if self.media_catalog:
            cldf.properties['dc:hasPart'] = self.media_catalog.zenodo_dois
