"""Command-line interface for the Senthamil-marabu v6 engine."""

import argparse
import json
import sys

from .ai_console_bridge import UnifiedAIConsole


def main(argv=None):
    parser = argparse.ArgumentParser(prog="senthamil-marabu-cli")
    parser.add_argument("--json", action="store_true")
    sub = parser.add_subparsers(dest="cmd", required=True)
    kel = sub.add_parser("kel")
    kel.add_argument("query")
    inspect = sub.add_parser("inspect")
    inspect.add_argument("text")
    audit = sub.add_parser("audit-mt")
    audit.add_argument("--en", required=True)
    audit.add_argument("--ta", required=True)
    poetry = sub.add_parser("poetry")
    poetry.add_argument("poem")
    essay = sub.add_parser("essay")
    essay.add_argument("text")
    ask = sub.add_parser("ask")
    ask.add_argument("query")
    args = parser.parse_args(argv)
    console = UnifiedAIConsole()
    if args.cmd == "kel":
        out = console.bilingual.kel(args.query)
    elif args.cmd == "inspect":
        out = console.inspector.inspect_and_transform(args.text)
    elif args.cmd == "audit-mt":
        out = console.translator.audit_and_correct_external_translation(args.en, args.ta)
    elif args.cmd == "poetry":
        out = console.studio.validate_poetry(args.poem)
    elif args.cmd == "essay":
        out = console.studio.validate_essay_or_prose(args.text)
    else:
        out = console.handle(args.query)
    print(json.dumps(out, ensure_ascii=False, indent=None if args.json else 2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
