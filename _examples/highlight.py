#!/usr/bin/env python3
"""Syntax highlighting for the code on divengine.org, done once when a page is built.

A block opts in with its language: <pre data-lang="php">...</pre>. apply() replaces the
escaped text of every such block with Pygments' spans (classes start with "tk-"; the
colours are in projects/project.css). A block that already holds markup is left alone,
so running it twice changes nothing. Pages built by a build.py call apply() on the
finished page; hand-written pages can be highlighted in place:

    python3 _examples/highlight.py projects/divide/index.html

Languages: php, py, yaml, json, sql, ts, md, html, bash, and div (Div's tags in a template,
over any text). Needs Pygments (pip install pygments); written with Pygments 2.19.
"""
import html
import re
import sys
from pathlib import Path

from pygments import highlight
from pygments.formatters import HtmlFormatter
from pygments.lexer import RegexLexer
from pygments.lexers import (BashLexer, HtmlLexer, JsonLexer, MarkdownLexer, PhpLexer,
                             PythonLexer, SqlLexer, TypeScriptLexer, YamlLexer)
from pygments.token import Keyword, Name, Text


class DivLexer(RegexLexer):
    """Div's tags, whatever the text around them: variables, loops, conditions,
    formulas, includes, capsules, ignored parts and the dialect line."""

    name = "Div"
    tokens = {
        "root": [
            (r"@_DIALECT\b", Keyword),
            (r"\{/?ignore\}", Keyword),
            (r"\{\?\(|\)\?\}|\{/\?\}|@else@", Keyword),
            (r"\(#|#\)", Keyword),
            (r"\{%[^%\n]*%\}", Name.Tag),
            (r"\[/?\$(?:\{\$[\w.]+\}|[\w.]+)\]", Name.Tag),
            (r"\[\[\w+|\w+\]\]", Name.Tag),
            (r"\{\{\s*[\w.]+\s*\}\}", Name.Variable),
            (r"\{[$_^][\w.]+\}", Name.Variable),
            (r"[^{\[(@)#\w\]]+", Text),
            (r"\w+|.", Text),
            (r"\n", Text),
        ]
    }


LEXERS = {
    "php": lambda **o: PhpLexer(startinline=True, **o),
    "py": PythonLexer,
    "yaml": YamlLexer,
    "json": JsonLexer,
    "sql": SqlLexer,
    "ts": TypeScriptLexer,
    "md": MarkdownLexer,
    "html": HtmlLexer,
    "bash": BashLexer,
    "div": DivLexer,
}

FORMATTER = HtmlFormatter(nowrap=True, classprefix="tk-")
BLOCK = re.compile(r'(<pre\b[^>]*\bdata-lang="([\w-]+)"[^>]*>)(.*?)(</pre>)', re.S)


def code(text: str, lang: str) -> str:
    """The highlighted HTML of text (plain, not escaped) in lang."""
    if lang not in LEXERS:
        raise SystemExit(f"highlight.py: no lexer for data-lang=\"{lang}\"")
    out = highlight(text, LEXERS[lang](stripnl=False), FORMATTER)  # keep leading blank lines
    return out[:-1] if out.endswith("\n") and not text.endswith("\n") else out


def apply(page: str) -> str:
    """page with every <pre data-lang="..."> block highlighted."""

    def block(m: re.Match) -> str:
        start, lang, body, end = m.groups()
        if "<" in body:  # already highlighted, or hand-made markup
            return m.group(0)
        return start + code(html.unescape(body), lang) + end

    return BLOCK.sub(block, page)


if __name__ == "__main__":
    for name in sys.argv[1:]:
        path = Path(name)
        before = path.read_text(encoding="utf-8")
        after = apply(before)
        if after != before:
            path.write_text(after, encoding="utf-8")
        print(name, "highlighted" if after != before else "unchanged")
