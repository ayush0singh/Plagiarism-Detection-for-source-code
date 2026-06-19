"""Preprocessing helpers for Python source code."""

from __future__ import annotations

import io
import tokenize


def _remove_comments_and_docstrings(source: str) -> str:
    """Remove comments and standalone docstrings without breaking code layout."""
    reader = io.StringIO(source).readline
    cleaned_tokens: list[tokenize.TokenInfo] = []
    previous_significant_type = None

    for token in tokenize.generate_tokens(reader):
        if token.type == tokenize.COMMENT:
            continue

        is_docstring = (
            token.type == tokenize.STRING
            and previous_significant_type in {None, tokenize.INDENT, tokenize.NEWLINE}
        )
        if is_docstring:
            continue

        cleaned_tokens.append(token)

        if token.type not in {
            tokenize.NL,
            tokenize.NEWLINE,
            tokenize.INDENT,
            tokenize.DEDENT,
        }:
            previous_significant_type = token.type

    return tokenize.untokenize(cleaned_tokens)


def preprocess_source(content: str) -> str:
    """Return normalized source code for downstream token analysis.

    Steps:
    - remove comments and standalone docstrings
    - drop empty lines
    - normalize tabs and trailing whitespace
    """
    without_comments = _remove_comments_and_docstrings(content)

    cleaned_lines: list[str] = []
    for line in without_comments.splitlines():
        normalized = line.expandtabs(4).rstrip()
        if normalized.strip():
            cleaned_lines.append(normalized)

    return "\n".join(cleaned_lines)
