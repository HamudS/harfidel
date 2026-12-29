"""Command line interface."""

import argparse
import json
import os
import sys
from collections.abc import Sequence
from dataclasses import asdict
from pathlib import Path

from . import __version__
from .cleaning import clean
from .counting import WordCount, count_words
from .latin import to_ethiopic, to_latin
from .spelling import RULES, normalize
from .tokens import sentences, tokenize

BAR_WIDTH = 16


def _parser() -> argparse.ArgumentParser:
    shared = argparse.ArgumentParser(add_help=False)
    shared.add_argument("text", nargs="*", help="the text; read from standard input if left out")
    shared.add_argument("-f", "--file", type=Path, help="read the text from a UTF-8 file")

    rules = argparse.ArgumentParser(add_help=False)
    rules.add_argument(
        "--skip",
        action="append",
        default=[],
        choices=RULES,
        metavar="RULE",
        help=f"leave a spelling rule out; repeatable ({', '.join(RULES)})",
    )

    as_json = argparse.ArgumentParser(add_help=False)
    as_json.add_argument("--json", action="store_true", help="print JSON")

    parser = argparse.ArgumentParser(
        prog="harfidel", description="Tools for Arabic and Amharic text."
    )
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    commands = parser.add_subparsers(dest="command", required=True, metavar="COMMAND")

    def add(name: str, about: str, *parents: argparse.ArgumentParser) -> argparse.ArgumentParser:
        return commands.add_parser(
            name, help=about, description=f"{about.capitalize()}.", parents=[shared, *parents]
        )

    add("clean", "remove leftovers of copying and typing, and keep the spelling")
    add("normalize", "give spelling variants of a word one spelling", rules)
    latin = add("latin", "write Ethiopic letters in the Latin alphabet")
    latin.add_argument("--exact", action="store_true", help="use the form that can be reversed")
    ethiopic = add("ethiopic", "write Latin letters in the Ethiopic script")
    ethiopic.add_argument(
        "--exact", action="store_true", help="read the output of 'latin --exact', not typed keys"
    )
    add("tokens", "split text into words, numbers and punctuation", as_json)
    add("sentences", "print one sentence to a line")
    count = add("count", "count words, with spelling variants together", rules, as_json)
    count.add_argument("-n", "--top", type=int, default=10, help="how many to show (10; 0 for all)")
    count.add_argument("--no-group", action="store_true", help="count every spelling on its own")
    return parser


def _read(args: argparse.Namespace) -> str:
    if args.file and args.text:
        raise ValueError("give a text or --file, not both")
    if args.file:
        return str(args.file.read_text(encoding="utf-8-sig"))
    if args.text:
        return " ".join(args.text)
    return sys.stdin.read()


def render_counts(counts: Sequence[WordCount], *, color: bool = False) -> str:
    """Draw counts as bars. The word comes last, so Arabic can't disturb the columns."""
    if not counts:
        return "no words"
    highest = max(entry.count for entry in counts)
    width = len(str(highest))
    lines = []
    for entry in counts:
        bar = "█" * max(1, round(BAR_WIDTH * entry.count / highest))
        bar = f"{bar:<{BAR_WIDTH}}"
        if color:
            bar = f"\x1b[33m{bar}\x1b[0m"
        line = f"{entry.count:>{width}}  {bar}  {entry.word}"
        if len(entry.spellings) > 1:
            others = "  ".join(f"{word} {count}" for word, count in entry.spellings.items())
            line += f"\x1b[2m   {others}\x1b[0m" if color else f"   {others}"
        lines.append(line)
    return "\n".join(lines)


def _run(args: argparse.Namespace) -> str:
    text = _read(args)
    if args.command == "clean":
        return clean(text)
    if args.command == "normalize":
        return normalize(text, skip=args.skip)
    if args.command == "latin":
        return to_latin(text, "exact" if args.exact else "simple")
    if args.command == "ethiopic":
        return to_ethiopic(text, "exact" if args.exact else "typed")
    if args.command == "sentences":
        return "\n".join(" ".join(sentence.split()) for sentence in sentences(text))
    if args.command == "tokens":
        found = tokenize(text)
        if args.json:
            return json.dumps([asdict(token) for token in found], ensure_ascii=False, indent=2)
        return "\n".join(f"{token.kind:<7} {token.text}" for token in found)
    if args.top < 0:
        raise ValueError("--top can't be negative")
    counts = count_words(text, group=not args.no_group, skip=args.skip)[: args.top or None]
    if args.json:
        return json.dumps([asdict(entry) for entry in counts], ensure_ascii=False, indent=2)
    return render_counts(counts, color=sys.stdout.isatty() and "NO_COLOR" not in os.environ)


def main(argv: Sequence[str] | None = None) -> int:
    for stream in (sys.stdin, sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")
    args = _parser().parse_args(argv)
    try:
        output = _run(args)
    except UnicodeDecodeError:
        print("harfidel: the text is not UTF-8", file=sys.stderr)
        return 2
    except (OSError, ValueError) as error:
        print(f"harfidel: {error}", file=sys.stderr)
        return 2
    print(output.removesuffix("\n"))
    return 0
