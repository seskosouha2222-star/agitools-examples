"""List the plain (unquoted) values of a YAML file that a YAML 1.1 reader such as PyYAML reads differently from a
YAML 1.2 reader, with their line. Quote each one listed, and every reader gets the same text.
Usage: py yaml_traps.py <file.yaml>"""
import re
import sys

import yaml

CORE_1_2 = [("null", r"~|null|Null|NULL|"),                                    # the YAML 1.2 core schema
            ("bool", r"true|True|TRUE|false|False|FALSE"),
            ("int", r"[-+]?[0-9]+|0o[0-7]+|0x[0-9a-fA-F]+"),
            ("float", r"[-+]?(\.[0-9]+|[0-9]+(\.[0-9]*)?)([eE][-+]?[0-9]+)?|[-+]?\.(inf|Inf|INF)|\.(nan|NaN|NAN)")]
resolver = yaml.resolver.Resolver()                                            # PyYAML's YAML 1.1 rules


def read_1_2(text):
    for kind, pattern in CORE_1_2:
        if re.fullmatch(pattern, text):
            if kind == "int":
                return kind, int(text, 0) if text[:2] in ("0o", "0x") else int(text)
            if kind == "float":                                         # .inf and .nan: float() wants inf and nan
                return kind, float(text.lower().replace(".inf", "inf").replace(".nan", "nan"))
            return kind, yaml.safe_load(text)
    return "str", text


def read_1_1(text):
    kind = resolver.resolve(yaml.ScalarNode, text, (True, False)).rsplit(":", 1)[-1]
    return ("str", text) if kind in ("str", "merge", "value") else (kind, yaml.safe_load(text))


with open(sys.argv[1], encoding="utf-8") as f:
    events = list(yaml.parse(f))
found = 0
for event in events:
    if isinstance(event, yaml.ScalarEvent) and event.style is None:    # plain: no quotes, no | or > block
        text = event.value
        new, old = read_1_2(text), read_1_1(text)
        if (new[0], repr(new[1])) != (old[0], repr(old[1])):
            found += 1
            print(f"line {event.start_mark.line + 1}: {text}  YAML 1.2: {new[0]} {new[1]!r}  "
                  f"YAML 1.1 (PyYAML): {old[0]} {old[1]!r}")
print(f"{found} value(s) read differently")
