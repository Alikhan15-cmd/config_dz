"""Behavioral tests for every variant 1 construct and nesting."""

import sys
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from config_converter import ConfigSyntaxError, convert  # noqa: E402


class ConverterTests(unittest.TestCase):
    """Check valid conversion and actionable syntax errors."""

    def test_nested_values_and_constants(self) -> None:
        """Resolve scalar and dictionary constants inside nested dictionaries."""
        source = '''
*> comment
{a multiline
comment}
var port = +80.5
var nested = table([host = @"example.org", port = #(port)])
table([service = #(nested), copy = table([value = #(port)])])
'''
        root = ET.fromstring(convert(source))
        self.assertEqual(root.findtext("service/host"), "example.org")
        self.assertEqual(root.findtext("service/port"), "+80.5")
        self.assertEqual(root.findtext("copy/value"), "+80.5")

    def test_xml_escaping(self) -> None:
        """Escape XML metacharacters in string content."""
        xml = convert('table([message = @"A < B & C"])')
        self.assertIn("A &lt; B &amp; C", xml)

    def test_empty_and_trailing_comma(self) -> None:
        """Accept empty dictionaries and an optional final comma."""
        self.assertEqual(len(ET.fromstring(convert("table([])"))), 0)
        self.assertEqual(
            ET.fromstring(convert("table([key = -1.25,])")).findtext("key"),
            "-1.25",
        )

    def test_invalid_inputs(self) -> None:
        """Reject unknown names, malformed values, duplicates, and trailing data."""
        cases = [
            "table([key = #(missing)])",
            "table([key = 42])",
            "table([key = @\"unterminated])",
            "table([key = 1.0, key = 2.0])",
            "table([key = 1.0]) garbage",
            "{unfinished",
            "var x = 1.0 var x = 2.0 table([])",
        ]
        for source in cases:
            with self.subTest(source=source):
                with self.assertRaisesRegex(ConfigSyntaxError, r"\d+:\d+:"):
                    convert(source)


if __name__ == "__main__":
    unittest.main()
