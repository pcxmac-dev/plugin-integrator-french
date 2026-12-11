"""Kenneth R. French Data Library (Tuck School of Business, Dartmouth) for Liminal: the Fama/French
factors and the 49 industry portfolios, daily and monthly from 1926 (1963 for the 5 factors), returns
in percent. Datasets only (PublisherPlugin.datasets): each a zipped CSV from the library's own server,
fetched with the app's `datasets fetch` and again every 30 days. The library updates its files about
two months after a month ends, so a first import's values are dated the 15th of the second month
after theirs.

A Liminal plugin released on its own: FrenchLibrary, a PublisherPlugin subclass (plugin API 2.2, the
class contract of liminal_libs.sources.publisher), and PUBLISHER its instance, registered under the
entry point group `liminal.providers` as `french`. It relies on the contract (datasets declared by a
publisher; what it attaches to, apis.py: the library's sections and files, its pages) and nothing of the
app outside it (docs/ARCHITECTURE.md in liminal: "Providers are plugins"); its version is this
distribution's (pyproject.toml), so FrenchLibrary.version is left empty.
"""
from __future__ import annotations

from datetime import date

from liminal_libs.sources.dataset import Dataset, Parsed, months_after, ms, num, text
from liminal_libs.sources.publisher import Policy, PublisherPlugin

from .apis import APIS, FILES

FRENCH = FILES  # "https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/ftp/": the library's files
LICENCE = "Kenneth R. French Data Library"


def parse_french(url: str, blob: bytes, section: str | None = None, unit: str = "%") -> Parsed:
    """A French data library CSV: the first table (or the one after a heading containing
    `section`, which must be present and non-empty): a header row then rows of YYYYMMDD / YYYYMM
    and values in percent."""
    lines = text(blob, url).splitlines()
    out = Parsed()
    start = 0
    if section:
        match = next((i for i, l in enumerate(lines) if section.lower() in l.lower()), None)
        if match is None:
            raise ValueError(f"section {section!r} not found in {url}")
        start = match + 1
    header, freq, saw_rows = None, None, False
    for line in lines[start:]:
        cells = [c.strip() for c in line.split(",")]
        if header is None:
            if len(cells) > 1 and cells[0] == "" and any(cells[1:]):
                header = cells
            elif section and line.strip():
                break  # another heading or text before this section's table
            continue
        if not cells[0].isdigit():
            if saw_rows or line.strip():
                break  # the end of this table, or a new section before any rows
            continue
        saw_rows = True
        key = cells[0]
        if len(key) == 8:
            d, freq = date(int(key[:4]), int(key[4:6]), int(key[6:])), "day"
        elif len(key) == 6:
            d, freq = date(int(key[:4]), int(key[4:]), 1), "month"
        else:
            break  # the annual table that follows the monthly one
        for name, cell in zip(header[1:], cells[1:]):
            v = num(cell)
            if v is None or v in (-99.99, -999):
                continue  # the library's missing-value markers
            out.values.append((name, ms(d), v))
    if section and not out.values:
        raise ValueError(f"section {section!r} has no values in {url}")
    for name in (header or [])[1:]:
        out.series[name] = (name, unit, freq or "")
    return out


def _library(name: str, title: str, file: str, parse=parse_french) -> Dataset:
    return Dataset(name, title, LICENCE, lambda today: [(FRENCH + file, False)], parse, 30, "french", "research",
                   published=months_after(2, 15))


DATASETS = (
    _library("french-3-factors-daily", "Fama/French 3 factors, daily (from 1926)",
             "F-F_Research_Data_Factors_daily_CSV.zip"),
    _library("french-3-factors-monthly", "Fama/French 3 factors, monthly (from 1926)", "F-F_Research_Data_Factors_CSV.zip"),
    _library("french-5-factors-daily", "Fama/French 5 factors (2x3), daily (from 1963)",
             "F-F_Research_Data_5_Factors_2x3_daily_CSV.zip"),
    _library("french-49-industries-daily", "49 industry portfolios, value-weighted daily returns (from 1926)",
             "49_Industry_Portfolios_daily_CSV.zip",
             lambda url, blob: parse_french(url, blob, section="Average Value Weighted Returns")),
)


class FrenchLibrary(PublisherPlugin):
    """Ken French's data library as a publisher: a researcher's own library (kind research) with no
    feeds, its four datasets fetched from the library's server alone, inside its scrape checks. What
    it declares are class attributes (what it attaches to among them: `apis`, the library's card); it
    has no hook of its own (no release moments, no calendar, no read of its own, nothing learned for
    api_facts: the contract's defaults)."""

    api = "2.2"  # the contract it needs (2.2: what it attaches to); its version: the distribution's
    name = "french"
    title = "Ken French Data Library"
    order = 400
    kind = "research"
    about = "Fama/French 3 and 5 factors and 49 industry portfolios, daily and monthly from 1926 (datasets)"
    feeds = ()
    datasets = DATASETS
    apis = APIS  # the library, its sections and files, its pages (apis.py)
    policy = Policy(hosts=("mba.tuck.dartmouth.edu",), min_minutes=60, per_day=20,
                    terms="the library's files are free to download for research; cite the library",
                    terms_url="https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/data_library.html")


PUBLISHER = FrenchLibrary()
