"""Unit tests for RSL 1.0 rendering and parsing."""

from pathlib import Path

import defusedxml.ElementTree as DET
import pytest

from dabgw.spec.rsl import (
    RSL_NAMESPACE,
    RslError,
    license_xml,
    parse_license,
    parse_rsl,
    render_rsl,
)
from dabgw.terms.models import Alternate, Copyright, Licence, Payment, Reporting, Scope
from dabgw.terms.registry import load_terms

TERMS = load_terms(Path(__file__).parents[3] / "fixtures" / "terms" / "toy-repo.yaml")
NS = {"rsl": RSL_NAMESPACE}


def test_render_rsl_has_one_content_per_collection_with_server():
    # Act
    root = DET.fromstring(render_rsl(TERMS))

    # Assert
    contents = root.findall("rsl:content", NS)
    assert [c.get("url") for c in contents] == [
        "/files/open-data/",
        "/files/green-oa/",
        "/files/dvnl-cc0/",
        "/files/dvnl-cc-by/",
    ]
    assert {c.get("server") for c in contents} == {"http://gateway:8000/olp/toy-repo"}
    assert root.get("max-age") == "1"


def test_render_rsl_writes_permits_prohibits_payment_and_reporting():
    # Act
    root = DET.fromstring(render_rsl(TERMS))

    # Assert
    green = root.findall("rsl:content", NS)[1].find("rsl:license", NS)
    assert green.find("rsl:permits[@type='usage']", NS).text == "ai-index ai-input search"
    assert green.find("rsl:prohibits[@type='usage']", NS).text == "ai-train"
    assert green.find("rsl:payment", NS).get("type") == "free"
    reporting = green.find("rsl:reporting", NS)
    assert reporting.get("profile") == "urn:dabgw:profile:usage-receipt:0"
    assert reporting.get("endpoint") == "http://gateway:8000/reports"


def test_render_rsl_writes_copyright_and_standard():
    # Act
    root = DET.fromstring(render_rsl(TERMS))

    # Assert
    content = root.find("rsl:content", NS)
    standard = content.find("rsl:license/rsl:payment/rsl:standard", NS)
    assert standard.text == "https://creativecommons.org/licenses/by/4.0/"
    copyright_ = content.find("rsl:copyright", NS)
    assert copyright_.get("type") == "organization"
    assert copyright_.get("contactUrl") == "http://gateway:8000/providers/toy-repo"


def test_parse_rsl_round_trips_rendered_terms():
    # Act
    document = parse_rsl(render_rsl(TERMS))

    # Assert
    for content, collection in zip(document.contents, TERMS.collections, strict=True):
        assert content.url == collection.url
        assert content.server == TERMS.server
        assert content.licences == collection.licences


def test_parse_rsl_reads_alternates():
    # Arrange
    collection = TERMS.collections[0].model_copy(
        update={"alternates": [Alternate(url="http://bulk/s.json", type="application/json")]}
    )
    terms = TERMS.model_copy(update={"collections": [collection]})

    # Act
    document = parse_rsl(render_rsl(terms))

    # Assert
    assert document.contents[0].alternates == collection.alternates


def test_parse_license_round_trips_license_xml():
    # Arrange
    licence = Licence(
        permits=Scope(usage=["ai-train", "search"], user=["education"], geo=["NL"]),
        prohibits=Scope(user=["commercial"]),
        payment=Payment(type="attribution", standard="https://example.org/l"),
    )

    # Act / Assert
    assert parse_license(license_xml(licence)) == licence


def test_parse_license_without_namespace_is_accepted():
    # Arrange: a bot that copied the element out of its document
    xml = '<license><permits type="usage">search</permits><payment type="free"/></license>'

    # Act
    licence = parse_license(xml)

    # Assert
    assert licence == Licence(permits=Scope(usage=["search"]), payment=Payment(type="free"))


@pytest.mark.parametrize(
    ("xml", "message"),
    [
        ("<license>", "malformed"),
        ("<content url='/'/>", "license"),
        ('<x:license xmlns:x="urn:other"/>', "namespace"),
        ("<license><legal type='contact'>a</legal></license>", "unsupported"),
        ("<license><permits type='usage'>everything</permits></license>", "invalid"),
        ("<license><permits type='colour'>red</permits></license>", "unsupported"),
        ("<license>" + "<payment type='free'/>" * 2 + "</license>", "payment"),
        ("<license>" + " " * 70_000 + "</license>", "too large"),
    ],
)
def test_parse_license_bad_input_raises(xml, message):
    # Act / Assert
    with pytest.raises(RslError, match=message):
        parse_license(xml)


def test_parse_license_entity_expansion_is_refused():
    # Arrange
    xml = '<!DOCTYPE l [<!ENTITY a "aaaa">]><license>&a;</license>'

    # Act / Assert
    with pytest.raises(RslError, match="malformed"):
        parse_license(xml)


def test_parse_rsl_wrong_root_raises():
    # Act / Assert
    with pytest.raises(RslError, match="rsl"):
        parse_rsl(f'<license xmlns="{RSL_NAMESPACE}"/>')


def test_render_rsl_minimal_terms_leave_out_optional_parts():
    # Arrange
    collection = TERMS.collections[1].model_copy(
        update={
            "licences": [Licence(reporting=[Reporting(type="audit", profile="urn:p")])],
            "alternates": [Alternate(url="/dump.zip")],
        }
    )
    terms = TERMS.model_copy(
        update={
            "collections": [collection],
            "copyright": Copyright(holder="Someone"),
            "terms_url": "http://gateway:8000/terms",
        }
    )

    # Act
    content = DET.fromstring(render_rsl(terms)).find("rsl:content", NS)

    # Assert
    licence = content.find("rsl:license", NS)
    assert licence.find("rsl:payment", NS) is None
    assert licence.find("rsl:reporting", NS).get("endpoint") is None
    assert content.find("rsl:alternate", NS).get("type") is None
    assert content.find("rsl:copyright", NS).attrib == {}
    assert content.find("rsl:terms", NS).text == "http://gateway:8000/terms"


def test_parse_rsl_skips_unknown_root_children():
    # Arrange
    xml = f'<rsl xmlns="{RSL_NAMESPACE}"><note/><content url="/a/"><license/></content></rsl>'

    # Act
    document = parse_rsl(xml)

    # Assert
    assert [c.url for c in document.contents] == ["/a/"]
    assert document.contents[0].server is None


def test_render_rsl_without_copyright_writes_no_copyright_element():
    # Arrange
    terms = TERMS.model_copy(update={"copyright": None})

    # Act
    root = DET.fromstring(render_rsl(terms))

    # Assert
    assert root.find("rsl:content/rsl:copyright", NS) is None
