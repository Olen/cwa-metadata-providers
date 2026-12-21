"""Daily check that the Bokkilden and Forrigebok providers still work against the real sites,
and that neither is marked broken or retired in upstream's index.json."""
import importlib.util
import json
import os
from pathlib import Path

import pytest

UPSTREAM = Path(os.environ["UPSTREAM_DIR"])


def load_provider(name, class_name):
    path = UPSTREAM / "providers" / name / "provider.py"
    spec = importlib.util.spec_from_file_location(f"live_{name}", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return getattr(module, class_name)()


def search(provider, query):
    results = provider.search(query, "generic.svg", "en")
    assert results, f"{provider.__id__} returned nothing for {query!r}"
    return results


@pytest.fixture(scope="module")
def bokkilden():
    return load_provider("bokkilden", "Bokkilden")


@pytest.fixture(scope="module")
def forrigebok():
    # The provider falls back to this env var when no setting is saved.
    assert os.environ.get("FORRIGEBOK_CONTACT_EMAIL"), "set the FORRIGEBOK_CONTACT_EMAIL repository secret"
    return load_provider("forrigebok", "ForrigeBok")


def test_bokkilden_isbn_search(bokkilden):
    [match] = search(bokkilden, "9788205631724")

    assert match.title == "Tvunget til taushet"
    assert "Camilla Läckberg" in match.authors
    assert match.publisher == "Gyldendal"
    assert (match.series, match.series_index) == ("Spesialenheten", 1.0)
    assert match.languages
    assert match.tags
    assert match.description
    assert match.cover.startswith("https://www.bokkilden.no/")
    assert match.identifiers["isbn"] == "9788205631724"


def test_bokkilden_isbn10_search(bokkilden):
    [match] = search(bokkilden, "820336244X")

    assert match.title == "Snømannen"
    assert match.identifiers["isbn"] == "9788203362446"


def test_bokkilden_text_search(bokkilden):
    results = search(bokkilden, "snømannen nesbø")

    titles = [match.title for match in results]
    assert "Snømannen" in titles


def test_forrigebok_isbn_search(forrigebok):
    results = search(forrigebok, "9788203362446")

    match = results[0]
    assert match.title == "Snømannen"
    assert "Jo Nesbø" in match.authors
    assert match.identifiers["isbn"] == "9788203362446"
    assert match.languages


def test_forrigebok_text_search(forrigebok):
    results = search(forrigebok, "Snømannen")

    titles = [match.title for match in results]
    assert "Snømannen" in titles


@pytest.mark.parametrize("provider_id", ["bokkilden", "forrigebok"])
def test_not_marked_broken_or_retired_upstream(provider_id):
    index = json.loads((UPSTREAM / "index.json").read_text(encoding="utf-8"))
    entries = [entry for entry in index["providers"] if entry["id"] == provider_id]
    assert entries, f"{provider_id} is no longer in upstream's index.json"

    entry = entries[0]
    assert not entry["broken"], f"{provider_id} marked broken upstream: {entry['broken_reason']}"
    assert not entry["retired"], f"{provider_id} retired upstream: {entry['retired']}"
