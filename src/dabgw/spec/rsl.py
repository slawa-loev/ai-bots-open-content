"""RSL 1.0 documents: render provider terms, parse documents and licences.

The gateway renders each provider's terms as one RSL document. Bots parse it,
pick a ``<license>`` and send that element to ``/token`` as the ``license``
parameter (OLP, RSL 1.0 section 5). The gateway parses it back and compares it
with what it offers.

Supported: ``<content>`` with ``url`` and ``server``; ``<license>`` with
``<permits>``, ``<prohibits>``, ``<payment>`` (``<standard>`` only) and
``<reporting>``; ``<alternate>`` and ``<copyright>``. Other elements, such as
``<legal>`` or ``<amount>``, are refused when parsing; the PoC does not offer them.

Bot input is untrusted. Parsing goes through ``defusedxml``, which refuses DTDs
and entity tricks, and is capped at :data:`MAX_XML_BYTES`.
"""

import xml.etree.ElementTree as ET  # noqa: S405 - building only; parsing uses defusedxml
from dataclasses import dataclass, field

import defusedxml.ElementTree as DET
from defusedxml import DefusedXmlException
from pydantic import ValidationError

from dabgw.terms.models import (
    Alternate,
    CollectionTerms,
    Licence,
    Payment,
    ProviderTerms,
    Reporting,
    Scope,
)

RSL_NAMESPACE = "https://rslstandard.org/rsl"
RSL_MEDIA_TYPE = "application/rsl+xml"
MAX_XML_BYTES = 64 * 1024
MAX_AGE_DAYS = 1
"""Short, so terms changes reach bots quickly (scenario S5). RSL's default is 30."""

_SCOPE_TYPES = ("usage", "user", "geo")

ET.register_namespace("", RSL_NAMESPACE)


class RslError(ValueError):
    """An RSL document or licence is malformed or uses unsupported parts."""


@dataclass(frozen=True)
class RslContent:
    """One parsed ``<content>`` element."""

    url: str
    server: str | None
    licences: list[Licence]
    alternates: list[Alternate] = field(default_factory=list)


@dataclass(frozen=True)
class RslDocument:
    """A parsed RSL document."""

    contents: list[RslContent]


# --- Rendering ---------------------------------------------------------------


def _tag(name: str) -> str:
    return f"{{{RSL_NAMESPACE}}}{name}"


def _sub(parent: ET.Element, name: str, text: str | None = None, **attrs: str) -> ET.Element:
    element = ET.SubElement(parent, _tag(name), attrs)
    element.text = text
    return element


def _scope(parent: ET.Element, name: str, scope: Scope) -> None:
    for scope_type in _SCOPE_TYPES:
        tokens = getattr(scope, scope_type)
        if tokens:
            _sub(parent, name, " ".join(tokens), type=scope_type)


def license_element(licence: Licence) -> ET.Element:
    """Return the ``<license>`` element for ``licence``."""
    element = ET.Element(_tag("license"))
    _scope(element, "permits", licence.permits)
    _scope(element, "prohibits", licence.prohibits)
    if licence.payment is not None:
        payment = _sub(element, "payment", type=licence.payment.type)
        if licence.payment.standard is not None:
            _sub(payment, "standard", licence.payment.standard)
    for reporting in licence.reporting:
        attrs = {"type": reporting.type, "profile": reporting.profile}
        if reporting.endpoint is not None:
            attrs["endpoint"] = reporting.endpoint
        _sub(element, "reporting", **attrs)
    return element


def license_xml(licence: Licence) -> str:
    """Return ``licence`` as a standalone ``<license>`` element, as bots send it."""
    return ET.tostring(license_element(licence), encoding="unicode")


def _content(parent: ET.Element, terms: ProviderTerms, collection: CollectionTerms) -> None:
    content = _sub(parent, "content", url=collection.url, server=terms.server)
    for licence in collection.licences:
        content.append(license_element(licence))
    for alternate in collection.alternates:
        attrs = {"type": alternate.type} if alternate.type else {}
        _sub(content, "alternate", alternate.url, **attrs)
    if terms.copyright is not None:
        attrs = {}
        if terms.copyright.type:
            attrs["type"] = terms.copyright.type
        if terms.copyright.contact_url:
            attrs["contactUrl"] = terms.copyright.contact_url
        _sub(content, "copyright", terms.copyright.holder, **attrs)
    if terms.terms_url is not None:
        _sub(content, "terms", terms.terms_url)


def render_rsl(terms: ProviderTerms) -> bytes:
    """Render a provider's terms as an RSL 1.0 document (UTF-8 XML)."""
    root = ET.Element(_tag("rsl"), {"max-age": str(MAX_AGE_DAYS)})
    for collection in terms.collections:
        _content(root, terms, collection)
    ET.indent(root)
    document: bytes = ET.tostring(root, encoding="utf-8", xml_declaration=True)
    return document


# --- Parsing -----------------------------------------------------------------


def _local(element: ET.Element) -> str:
    """Return the tag without the RSL namespace; refuse other namespaces."""
    tag = element.tag
    if tag.startswith("{"):
        namespace, _, name = tag[1:].partition("}")
        if namespace != RSL_NAMESPACE:
            raise RslError(f"unexpected namespace {namespace}")
        return name
    return tag


def _parse_xml(xml: str | bytes) -> ET.Element:
    if len(xml) > MAX_XML_BYTES:
        raise RslError("RSL input is too large")
    try:
        return DET.fromstring(xml, forbid_dtd=True)
    except (ET.ParseError, DefusedXmlException) as exc:
        raise RslError("malformed XML") from exc


def _text(element: ET.Element) -> str:
    return (element.text or "").strip()


def _read_payment(element: ET.Element) -> Payment:
    standard = next((s for s in element if _local(s) == "standard"), None)
    return Payment.model_validate(
        {"type": element.get("type"), "standard": None if standard is None else _text(standard)}
    )


def _read_licence(element: ET.Element) -> Licence:
    scopes: dict[str, dict[str, list[str]]] = {"permits": {}, "prohibits": {}}
    payments: list[ET.Element] = []
    reporting: list[dict[str, str]] = []
    for child in element:
        name = _local(child)
        if name in scopes:
            scope_type = child.get("type", "")
            if scope_type not in _SCOPE_TYPES:
                raise RslError(f"unsupported {name} type {scope_type!r}")
            scopes[name][scope_type] = _text(child).split()
        elif name == "payment":
            payments.append(child)
        elif name == "reporting":
            reporting.append(dict(child.attrib))
        else:
            raise RslError(f"unsupported license element <{name}>")
    if len(payments) > 1:
        raise RslError("at most one payment per license")
    try:
        return Licence(
            permits=Scope.model_validate(scopes["permits"]),
            prohibits=Scope.model_validate(scopes["prohibits"]),
            payment=_read_payment(payments[0]) if payments else None,
            reporting=[Reporting.model_validate(r) for r in reporting],
        )
    except ValidationError as exc:
        raise RslError(f"invalid license: {exc.errors()[0]['msg']}") from exc


def parse_license(xml: str) -> Licence:
    """Parse a standalone ``<license>`` element, with or without the RSL namespace.

    Raises
    ------
    RslError
        If the XML is malformed, too large, or uses unsupported elements.
    """
    element = _parse_xml(xml)
    if _local(element) != "license":
        raise RslError("expected a <license> element")
    return _read_licence(element)


def parse_rsl(xml: str | bytes) -> RslDocument:
    """Parse an RSL document. Raises RslError like :func:`parse_license`."""
    root = _parse_xml(xml)
    if _local(root) != "rsl":
        raise RslError("expected an <rsl> root element")
    contents = []
    for content in root:
        if _local(content) != "content":
            continue
        children = [(_local(child), child) for child in content]
        contents.append(
            RslContent(
                url=content.get("url", ""),
                server=content.get("server"),
                licences=[_read_licence(c) for name, c in children if name == "license"],
                alternates=[
                    Alternate(url=_text(c), type=c.get("type"))
                    for name, c in children
                    if name == "alternate"
                ],
            )
        )
    return RslDocument(contents=contents)
