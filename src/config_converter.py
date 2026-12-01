"""Parser and XML converter for the configuration language in variant 1."""

from __future__ import annotations

import re
import xml.etree.ElementTree as ET
from dataclasses import dataclass
from pathlib import Path


NUMBER = re.compile(r"[+-]?\d+\.\d+(?![\w.])")
NAME = re.compile(r"[_a-zA-Z]+(?![\w])")


class ConfigSyntaxError(ValueError):
    """An invalid token or grammar rule with a source position."""


@dataclass(frozen=True)
class Token:
    """A lexical token with one-based source coordinates."""

    kind: str
    value: str
    line: int
    column: int


def tokenize(source: str) -> list[Token]:
    """Scan source text and discard both supported forms of comment."""
    tokens = []
    index = 0
    line = column = 1

    def advance(fragment: str) -> None:
        nonlocal line, column
        lines = fragment.split("\n")
        if len(lines) == 1:
            column += len(fragment)
        else:
            line += len(lines) - 1
            column = len(lines[-1]) + 1

    while index < len(source):
        start_line, start_column = line, column
        rest = source[index:]
        if rest[0].isspace():
            fragment = rest[0]
            advance(fragment)
            index += 1
            continue
        if rest.startswith("*>"):
            end = rest.find("\n")
            fragment = rest if end == -1 else rest[:end]
            advance(fragment)
            index += len(fragment)
            continue
        if rest.startswith("{"):
            end = rest.find("}", 1)
            if end == -1:
                raise ConfigSyntaxError(
                    f"{line}:{column}: незакрытый многострочный комментарий"
                )
            fragment = rest[:end + 1]
            advance(fragment)
            index += len(fragment)
            continue
        if rest.startswith('@"'):
            end = rest.find('"', 2)
            if end == -1 or "\n" in rest[:end]:
                raise ConfigSyntaxError(f"{line}:{column}: незакрытая строка")
            fragment = rest[:end + 1]
            tokens.append(Token("STRING", fragment[2:-1], line, column))
        else:
            match = NUMBER.match(rest)
            if match:
                fragment = match.group()
                tokens.append(Token("NUMBER", fragment, line, column))
            else:
                match = NAME.match(rest)
                if match:
                    fragment = match.group()
                    tokens.append(Token("NAME", fragment, line, column))
                elif rest.startswith("#("):
                    fragment = "#("
                    tokens.append(Token("#(", fragment, line, column))
                elif rest[0] in "()[]=,":
                    fragment = rest[0]
                    tokens.append(Token(fragment, fragment, line, column))
                else:
                    raise ConfigSyntaxError(
                        f"{line}:{column}: недопустимый символ {rest[0]!r}"
                    )
        advance(fragment)
        index += len(fragment)
    tokens.append(Token("EOF", "", line, column))
    return tokens


class Parser:
    """Recursive descent parser that resolves constants at translation time."""

    def __init__(self, source: str) -> None:
        self.tokens = tokenize(source)
        self.index = 0
        self.constants: dict[str, object] = {}

    @property
    def current(self) -> Token:
        """Return the next unconsumed token."""
        return self.tokens[self.index]

    def fail(self, message: str) -> None:
        """Raise a syntax error at the current token."""
        token = self.current
        raise ConfigSyntaxError(f"{token.line}:{token.column}: {message}")

    def accept(self, kind: str, value: str | None = None) -> Token | None:
        """Consume a token if both its kind and optional value match."""
        token = self.current
        if token.kind == kind and (value is None or token.value == value):
            self.index += 1
            return token
        return None

    def expect(self, kind: str, value: str | None = None) -> Token:
        """Consume a required token or report the expected construct."""
        token = self.accept(kind, value)
        if token is None:
            self.fail(f"ожидалось {value or kind}, получено {self.current.value!r}")
        return token

    def value(self) -> object:
        """Parse one number, string, dictionary, or constant reference."""
        if token := self.accept("NUMBER"):
            return token.value
        if token := self.accept("STRING"):
            return token.value
        if self.accept("#("):
            name = self.expect("NAME").value
            self.expect(")")
            if name not in self.constants:
                self.fail(f"неизвестная константа {name!r}")
            return self.constants[name]
        if self.accept("NAME", "table"):
            self.expect("(")
            self.expect("[")
            result: dict[str, object] = {}
            if not self.accept("]"):
                while True:
                    name = self.expect("NAME").value
                    if name in result:
                        self.fail(f"повторяющееся имя {name!r}")
                    self.expect("=")
                    result[name] = self.value()
                    if self.accept(","):
                        if self.accept("]"):
                            break
                    else:
                        self.expect("]")
                        break
            self.expect(")")
            return result
        self.fail("ожидалось число, строка, словарь или ссылка на константу")

    def parse(self) -> dict[str, object]:
        """Parse declarations followed by one root dictionary."""
        while self.accept("NAME", "var"):
            name = self.expect("NAME").value
            if name in self.constants:
                self.fail(f"повторное объявление константы {name!r}")
            self.expect("=")
            self.constants[name] = self.value()
        root = self.value()
        if not isinstance(root, dict):
            self.fail("корневое значение должно быть словарём")
        self.expect("EOF")
        return root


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
    """Convert configuration source text into XML."""
    return to_xml(Parser(source).parse())


def convert_file(path: Path) -> str:
    """Read a UTF-8 input file and convert its contents."""
    return convert(path.read_text(encoding="utf-8"))
