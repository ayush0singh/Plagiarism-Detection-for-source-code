"""Token normalization utilities for structural plagiarism detection."""

from __future__ import annotations

import io
import keyword
import tokenize
from typing import List


def normalize_tokens(cleaned_source: str) -> List[str]:
    """Convert Python source into a normalized token sequence.

    Structural vs Semantic:
    - we compare token patterns, not meaning
    - variable names and literal values are normalized to reduce noise
    """
    tokens: List[str] = []
    reader = io.StringIO(cleaned_source).readline

    for token in tokenize.generate_tokens(reader):
        token_type = token.type
        token_text = token.string

        if token_type in {
            tokenize.ENCODING,
            tokenize.NL,
            tokenize.NEWLINE,
            tokenize.INDENT,
            tokenize.DEDENT,
            tokenize.ENDMARKER,
        }:
            continue

        if token_type == tokenize.NAME:
            tokens.append(token_text if keyword.iskeyword(token_text) else "ID")
            continue

        if token_type == tokenize.NUMBER:
            tokens.append("NUM")
            continue

        if token_type == tokenize.STRING:
            tokens.append("STR")
            continue

        tokens.append(token_text)

    return tokens
