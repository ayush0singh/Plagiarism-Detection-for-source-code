"""Jaccard-based similarity functions for structural plagiarism detection."""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable, Sequence

from preprocessing import preprocess_source
from tokenizer_module import normalize_tokens


NGram = tuple[str, ...]
PYTHON_STRUCTURE_WORDS = {
    "and",
    "class",
    "def",
    "elif",
    "else",
    "except",
    "finally",
    "for",
    "if",
    "in",
    "not",
    "or",
    "return",
    "try",
    "while",
    "with",
}


@dataclass(frozen=True)
class FileProfile:
    """Normalized representation of one source file."""

    display_name: str
    path: Path
    category: str
    tokens: list[str]
    ngrams: list[NGram]
    ngram_set: set[NGram]
    ngram_counter: Counter[NGram]


@dataclass(frozen=True)
class PairReport:
    """Explainable similarity report for one file pair."""

    file_a: str
    file_b: str
    score: float
    common_ngrams: list[str]
    conclusion: str


def generate_ngrams(tokens: Sequence[str], n: int = 3) -> list[NGram]:
    """Generate consecutive n-grams from normalized tokens."""
    if n <= 0 or len(tokens) < n:
        return []

    return [tuple(tokens[index : index + n]) for index in range(len(tokens) - n + 1)]


def build_profile(file_path: Path, dataset_dir: Path, n: int = 3) -> FileProfile:
    """Build token, set, and vector representations for one program."""
    cleaned = preprocess_source(file_path.read_text(encoding="utf-8"))
    tokens = normalize_tokens(cleaned)
    ngrams = generate_ngrams(tokens, n=n)

    # Each program is represented as a vector of n-gram features.
    # The Counter stores the frequency of each n-gram in the file.
    vector = Counter(ngrams)
    display_name = file_path.relative_to(dataset_dir).as_posix()
    category = file_path.parent.name

    return FileProfile(
        display_name=display_name,
        path=file_path,
        category=category,
        tokens=tokens,
        ngrams=ngrams,
        ngram_set=set(ngrams),
        ngram_counter=vector,
    )


def build_profiles(file_paths: Sequence[Path], dataset_dir: Path, n: int = 3) -> list[FileProfile]:
    """Build profiles for every file in the dataset."""
    return [build_profile(file_path, dataset_dir=dataset_dir, n=n) for file_path in sorted(file_paths)]


def jaccard_similarity(left: Iterable[NGram], right: Iterable[NGram]) -> float:
    """Return Jaccard similarity percentage on unique n-grams.

    Why Jaccard:
    - works on set overlap
    - robust to variable renaming
    """
    left_set = set(left)
    right_set = set(right)
    union = left_set | right_set

    if not union:
        return 100.0

    intersection = left_set & right_set
    return (len(intersection) / len(union)) * 100


def calculate_similarity(left: FileProfile, right: FileProfile) -> float:
    """Compute Jaccard similarity between two file profiles."""
    return jaccard_similarity(left.ngram_set, right.ngram_set)


def _format_ngram(ngram: NGram) -> str:
    return " ".join(token.upper() for token in ngram)


def _ngram_priority(ngram: NGram, count: int) -> tuple[int, int, int, int, NGram]:
    keyword_hits = sum(1 for token in ngram if token in PYTHON_STRUCTURE_WORDS)
    placeholder_hits = sum(1 for token in ngram if token in {"ID", "NUM", "STR"})
    punctuation_hits = sum(1 for token in ngram if not token.isalnum() and token not in {"ID", "NUM", "STR"})
    return (-keyword_hits, -placeholder_hits, punctuation_hits, -count, ngram)


def extract_common_ngrams(left: FileProfile, right: FileProfile, top_k: int = 5) -> list[str]:
    """Return the most informative shared n-grams for explainable output."""
    shared = left.ngram_counter & right.ngram_counter
    ranked = sorted(shared.items(), key=lambda item: _ngram_priority(item[0], item[1]))
    return [_format_ngram(ngram) for ngram, _count in ranked[:top_k]]


def build_conclusion(score: float) -> str:
    """Convert numeric similarity into a short explanation."""
    if score >= 80:
        return "High structural similarity -> possible plagiarism"
    if score >= 60:
        return "Moderate structural similarity -> similar implementation patterns"
    if score >= 35:
        return "Low to moderate overlap -> inspect manually if context suggests reuse"
    return "Low structural similarity -> likely different implementations"


def build_pair_report(left: FileProfile, right: FileProfile) -> PairReport:
    """Create a readable report for one pair of programs."""
    score = calculate_similarity(left, right)
    common_ngrams = extract_common_ngrams(left, right)
    return PairReport(
        file_a=left.display_name,
        file_b=right.display_name,
        score=score,
        common_ngrams=common_ngrams,
        conclusion=build_conclusion(score),
    )


def build_pair_reports(profiles: Sequence[FileProfile]) -> list[PairReport]:
    """Compare every file pair in the dataset."""
    reports: list[PairReport] = []
    for index, left in enumerate(profiles):
        for right in profiles[index + 1 :]:
            reports.append(build_pair_report(left, right))

    return sorted(reports, key=lambda report: (-report.score, report.file_a, report.file_b))
