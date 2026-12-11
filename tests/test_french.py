"""The Ken French plugin, run against the library installed beside it: its tables read, its class on
the plugin contract, and the app loading it from this package with its own version and the datasets
it declared as a built-in."""
from __future__ import annotations

from datetime import date, datetime, timezone
from importlib.metadata import version
from pathlib import Path

import pytest

from liminal_libs.sources import publishers, registry
from liminal_libs.sources.dataset import ms
from liminal_libs.sources.publisher import PublisherPlugin

import plugin_integrator_french as french
from plugin_integrator_french import FrenchLibrary, parse_french

FRENCH_DAILY = """This file was created by CMPT_ME_BEME_RETS_DAILY using the 202608 CRSP database.
The Tbill return is the simple daily rate.

,Mkt-RF,SMB,HML,RF
19260701,    0.10,   -0.25,   -0.27,    0.01
19260702,    0.45,   -0.33,   -0.06,    0.01
19260706,  -99.99,    0.12,   -0.11,    0.01

Copyright 2026 Kenneth R. French
"""

FRENCH_MONTHLY = """This file was created by CMPT_ME_BEME_RETS using the 202608 CRSP database.

,Mkt-RF,SMB,HML,RF
192607,    2.89,   -2.55,   -2.39,    0.22
192608,    2.64,   -1.14,    3.81,    0.25

 Annual Factors: January-December
,Mkt-RF,SMB,HML,RF
1927,   29.47,   -2.04,   -3.81,    3.12
"""

def own_version(p) -> str:
    """The version the app shows for it: its checkout's pyproject.toml when it is loaded from the workspace's
    plugin directory (an editable install's metadata can lag behind a release), else its installed
    distribution's."""
    if p.origin.startswith("plugins/"):
        import tomllib

        pyproject = Path(__file__).resolve().parents[1] / "pyproject.toml"
        return tomllib.loads(pyproject.read_text(encoding="utf-8"))["project"]["version"]
    return version("plugin-integrator-french")


INDUSTRIES = """  Average Equal Weighted Returns -- Daily
,Agric,Food ,Soda
19260701,    9.99,    9.99,    9.99

  Average Value Weighted Returns -- Daily
,Agric,Food ,Soda
19260701,    0.56,   -0.12,  -99.99
19260702,    1.20,    0.34,    0.10
"""


def test_french_tables():
    daily = parse_french("x.CSV", FRENCH_DAILY.encode())
    assert daily.series["Mkt-RF"] == ("Mkt-RF", "%", "day")
    mkt = [(ts, v) for s, ts, v in daily.values if s == "Mkt-RF"]
    assert [v for _, v in mkt] == [0.10, 0.45]  # -99.99 is the library's missing value
    assert mkt[0][0] == int(datetime(1926, 7, 1, 4, tzinfo=timezone.utc).timestamp() * 1000)  # ET midnight
    monthly = parse_french("x.CSV", FRENCH_MONTHLY.encode())
    assert {s: f for s, (_, _, f) in monthly.series.items()} == {"Mkt-RF": "month", "SMB": "month", "HML": "month", "RF": "month"}
    assert len(monthly.values) == 8  # the annual table after it is left out
    vw = parse_french("x.CSV", INDUSTRIES.encode(), section="Average Value Weighted Returns")
    assert sorted(vw.series) == ["Agric", "Food", "Soda"]
    assert ("Agric", vw.values[0][1], 0.56) in vw.values and not any(v == 9.99 for *_, v in vw.values)


def test_requested_section_required_and_non_empty():
    """cx-integrators-15: a requested section heading must be present and hold values; an absent
    or empty value-weighted section must never fall back to the equal-weighted table."""
    industries_ds = next(d for d in french.DATASETS if d.name == "french-49-industries-daily")

    # Positive case: two sections with distinct values, each read cleanly by its own heading.
    vw = industries_ds.parse("x.CSV", INDUSTRIES.encode())
    ew = parse_french("x.CSV", INDUSTRIES.encode(), section="Average Equal Weighted Returns")
    assert [v for s, _, v in vw.values if s == "Agric"] == [0.56, 1.20]
    assert not any(v == 9.99 for *_, v in vw.values)
    assert [v for s, _, v in ew.values if s == "Agric"] == [9.99]
    assert not any(v == 0.56 for *_, v in ew.values)

    # Remove only the value-weighted heading and table from the two-section fixture.
    equal_only, sep, _ = INDUSTRIES.partition("  Average Value Weighted Returns")
    assert sep and "Average Value Weighted Returns" not in equal_only
    with pytest.raises(ValueError, match="Average Value Weighted Returns"):
        parse_french("x.CSV", equal_only.encode(), section="Average Value Weighted Returns")
    with pytest.raises(ValueError, match="Average Value Weighted Returns"):
        industries_ds.parse("x.CSV", equal_only.encode())

    # Empty requested section: trailing header without rows, or an empty/missing-only section
    # followed by the equal-weighted table must be rejected instead of reading the next section.
    empty_cases = [
        equal_only + "  Average Value Weighted Returns -- Daily\n,Agric,Food ,Soda\n",
        "  Average Value Weighted Returns -- Daily\n\n" + equal_only,
        "  Average Value Weighted Returns -- Daily\n,Agric,Food ,Soda\n\n" + equal_only,
        "  Average Value Weighted Returns -- Daily\n,Agric,Food ,Soda\n19260701,  -99.99,  -99.99,  -99.99\n\n" + equal_only,
    ]
    for blob_text in empty_cases:
        with pytest.raises(ValueError, match="Average Value Weighted Returns"):
            parse_french("x.CSV", blob_text.encode(), section="Average Value Weighted Returns")


def test_it_is_a_class_on_the_plugin_contract():
    """The publisher is an instance of its class (plugin API 2.2), what it declares its class's
    attributes, its hooks the contract's defaults; the app loads it as that class."""
    p = french.PUBLISHER
    assert type(p) is FrenchLibrary and issubclass(FrenchLibrary, PublisherPlugin) and not p.is_record
    assert p.api == "2.2" and FrenchLibrary.api == "2.2" and p.KIND == "publisher"
    assert not p.has_moments and not p.has_calendar and not p.reads_itself and not p.has_settings
    assert p.moments(date(2026, 11, 3)) == () and p.calendar(date(2026, 11, 3)) == []  # the contract's defaults
    assert FrenchLibrary.datasets is french.DATASETS and p.datasets == french.DATASETS
    moved = p.with_(order=1)  # a changed copy, the registry's way (its origin and version)
    assert type(moved) is FrenchLibrary and moved.order == 1 and p.order == 400 and moved.datasets == p.datasets
    registry.reload()
    loaded = publishers()["french"]
    assert type(loaded) is FrenchLibrary and loaded.api == "2.2" and loaded.version == own_version(loaded)
    assert registry.api_refusal(loaded.api, record=loaded.is_record) is None
    assert not [why for where, why in registry.errors() if "french" in where or "french" in why]


def test_the_app_loads_it_from_this_package_with_its_own_version():
    registry.reload()
    p = publishers().get("french")
    assert p is not None, dict(registry.errors())
    assert p.origin in {"package: plugin-integrator-french (plugin_integrator_french:PUBLISHER)", "plugins/plugin-integrator-french (plugin_integrator_french:PUBLISHER)"}  # its package, or its checkout in the workspace\'s plugin directory
    assert p.version == own_version(p) and french.PUBLISHER.version == ""
    assert registry.api_refusal(p.api) is None and p.api == "2.2"
    assert not [why for where, why in registry.errors() if "french" in where or "french" in why]
    assert (p.title, p.kind, p.feeds) == ("Ken French Data Library", "research", ())
    assert [d.name for d in p.datasets] == ["french-3-factors-daily", "french-3-factors-monthly",
                                            "french-5-factors-daily", "french-49-industries-daily"]
    assert {d.provider for d in p.datasets} == {"french"} and p.policy.hosts == ("mba.tuck.dartmouth.edu",)
    files = [url for d in p.datasets for url, _ in d.files(date(2026, 11, 1))]
    assert all(url.startswith(french.FRENCH) and url.endswith("_CSV.zip") for url in files) and len(files) == 4
    # the library's revisions come about two months after a month: a first import is dated the 15th after
    assert p.datasets[0].published(ms(date(2026, 8, 31))) == ms(date(2026, 10, 15))
