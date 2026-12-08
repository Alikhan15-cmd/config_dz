"""Convert variant 1 configuration files to XML using the Lark parser."""

from __future__ import annotations

import xml.etree.ElementTree as ET
from pathlib import Path

from lark import Lark, Transformer, UnexpectedInput, v_args
from lark.exceptions import VisitError


GRAMMAR = Path(__file__).with_name("config.lark")
PARSER = Lark(
    GRAMMAR.read_text(encoding="utf-8"),
    parser="lalr",
    propagate_positions=True,
    maybe_placeholders=False,
)


class ConfigSyntaxError(ValueError):
    """An invalid configuration with a one-based source position."""


@v_args(meta=True)
class ConfigTransformer(Transformer):
    """Evaluate Lark's parse tree and resolve translation-time constants."""

    def __init__(self) -> None:
        super().__init__()
        self.constants: dict[str, object] = {}

    def number(self, meta, children):
        """Preserve the exact spelling of a decimal number."""
        return str(children[0])

    def string(self, meta, children):
        """Remove the @ prefix and surrounding quotation marks."""
        return str(children[0])[2:-1]

    def reference(self, meta, children):
        """Replace a reference with an already declared constant."""
        name = str(children[0])
        if name not in self.constants:
            raise ConfigSyntaxError(
                f"{meta.line}:{meta.column}: неизвестная константа {name!r}"
            )
        return self.constants[name]

    def entry(self, meta, children):
        """Keep the source position for a duplicate-key error."""
        return str(children[0]), children[1], meta.line, meta.column

    def dictionary(self, meta, children):
        """Assemble a dictionary, rejecting duplicate names."""
        result: dict[str, object] = {}
        for name, value, line, column in children:
            if name in result:
                raise ConfigSyntaxError(
                    f"{line}:{column}: повторяющееся имя {name!r}"
                )
            result[name] = value
        return result

    def declaration(self, meta, children):
        """Record a constant for later references."""
        name = str(children[0])
        if name in self.constants:
            raise ConfigSyntaxError(
                f"{meta.line}:{meta.column}: повторное объявление {name!r}"
            )
        self.constants[name] = children[1]
        return None

    def start(self, meta, children):
        """Return the root dictionary after processing declarations."""
        return children[-1]


def to_xml(data: dict[str, object]) -> str:
    """Serialize nested dictionaries and scalar values as readable XML."""
    root = ET.Element("config")

    def add(parent: ET.Element, values: dict[str, object]) -> None:
        for name, value in values.items():
            child = ET.SubElement(parent, name)
            if isinstance(value, dict):
                add(child, value)
            else:
                child.text = str(value)

    add(root, data)
    ET.indent(root, space="  ")
    return ET.tostring(root, encoding="unicode", xml_declaration=True) + "\n"


def convert(source: str) -> str:
    """Parse configuration text with Lark and convert it into XML."""
    try:
        tree = PARSER.parse(source)
    except UnexpectedInput as error:
        raise ConfigSyntaxError(
            f"{error.line}:{error.column}: синтаксическая ошибка"
        ) from error
    try:
        data = ConfigTransformer().transform(tree)
    except VisitError as error:
        if isinstance(error.orig_exc, ConfigSyntaxError):
            raise error.orig_exc from error
        raise
    return to_xml(data)


def convert_file(path: Path) -> str:
    """Read a UTF-8 input file and convert its contents."""
    return convert(path.read_text(encoding="utf-8"))
