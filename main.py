"""Command-line runner for the plagiarism detection project."""

from __future__ import annotations

import argparse
from collections import Counter
from pathlib import Path
from typing import Sequence

from clustering import (
    build_similarity_graph,
    list_weighted_edges,
    summarize_clusters,
)
from similarity import FileProfile, PairReport, build_pair_reports, build_profiles


def load_python_files(dataset_dir: Path) -> list[Path]:
    """Load every Python file from the dataset recursively."""
    return sorted(path for path in dataset_dir.rglob("*.py") if path.is_file())


def print_dataset_overview(profiles: Sequence[FileProfile]) -> None:
    """Print category-level dataset counts."""
    print("\nDATASET OVERVIEW")
    print("-" * 60)
    print(f"Total Python files: {len(profiles)}")

    counts = Counter(profile.category for profile in profiles)
    for category in sorted(counts):
        print(f"- {category}: {counts[category]} files")


def print_similarity_reports(pair_reports: Sequence[PairReport], threshold: float) -> None:
    """Print explainable high-similarity pairs."""
    print("\nEXPLAINABLE SIMILARITY REPORT")
    print("-" * 60)
    high_pairs = [report for report in pair_reports if report.score >= threshold]

    if not high_pairs:
        print("No file pairs crossed the selected threshold.")
        return

    for report in high_pairs:
        print(f"\n{report.file_a} vs {report.file_b}")
        print(f"Similarity: {report.score:.2f}% using jaccard")
        print("Common structures:")
        if report.common_ngrams:
            for ngram in report.common_ngrams:
                print(f"- {ngram}")
        else:
            print("- No common n-grams in the top list")
        print("Conclusion:")
        print(report.conclusion)


def _report_lookup(pair_reports: Sequence[PairReport]) -> dict[frozenset[str], PairReport]:
    return {frozenset((report.file_a, report.file_b)): report for report in pair_reports}


def print_structural_vs_semantic_demo(pair_reports: Sequence[PairReport]) -> None:
    """Demonstrate what this detector can and cannot infer."""
    print("\nSTRUCTURAL VS SEMANTIC DEMO")
    print("-" * 60)
    print("This system detects structural similarity, not semantic equivalence.")

    lookup = _report_lookup(pair_reports)
    demo_pairs = [
        (
            "Case 1: Same structure -> high similarity",
            "sorting/bubble_sort_clean.py",
            "sorting/bubble_sort_renamed.py",
        ),
        (
            "Case 2: Same logic but different structure -> lower similarity",
            "math/gcd_loop.py",
            "math/gcd_recursive.py",
        ),
    ]

    for title, left, right in demo_pairs:
        report = lookup.get(frozenset((left, right)))
        print(f"\n{title}")
        if report is None:
            print(f"Pair not found: {left} vs {right}")
            continue
        print(f"{left} vs {right}: {report.score:.2f}% (jaccard)")
        print(report.conclusion)


def print_graph_summary(pair_reports: Sequence[PairReport], threshold: float) -> None:
    """Print cluster details, leaders, and weighted edges."""
    print("\nGRAPH SUMMARY")
    print("-" * 60)
    graph = build_similarity_graph(pair_reports, threshold=threshold)
    clusters, uniques = summarize_clusters(graph)

    if not clusters:
        print("No plagiarism clusters formed at the current threshold.")
    else:
        for cluster in clusters:
            print(f"\nCluster {cluster.cluster_id}")
            print(f"Cluster size: {cluster.size}")
            print(f"Representative file (leader): {cluster.leader}")
            print("Members:")
            for member in cluster.members:
                print(f"- {member}")
            print("Edges with similarity weights:")
            for edge in cluster.edges:
                print(f"- {edge}")

    print("\nUnique files:")
    if uniques:
        for name in uniques:
            print(f"- {name}")
    else:
        print("- None")

    print("\nAll weighted graph edges:")
    weighted_edges = list_weighted_edges(graph)
    if weighted_edges:
        for edge in weighted_edges:
            print(f"- {edge}")
    else:
        print("- None")


def parse_args(argv: Sequence[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Source code plagiarism detector for Python files.")
    parser.add_argument("--dataset", default="dataset", help="Dataset root directory")
    parser.add_argument("--n", type=int, default=3, help="N-gram size")
    parser.add_argument("--threshold", type=float, default=70.0, help="Similarity threshold in percent")
    return parser.parse_args(argv)


def main(argv: Sequence[str] | None = None) -> int:
    args = parse_args(argv)
    dataset_dir = Path(args.dataset)
    if not dataset_dir.exists() or not dataset_dir.is_dir():
        print(f"Dataset folder not found: {dataset_dir}")
        return 1

    file_paths = load_python_files(dataset_dir)
    if not file_paths:
        print(f"No Python files found in {dataset_dir}")
        return 1

    profiles = build_profiles(file_paths, dataset_dir=dataset_dir, n=args.n)
    pair_reports = build_pair_reports(profiles)

    print("PLAGIARISM DETECTION SYSTEM FOR PYTHON SOURCE CODE")
    print("=" * 60)
    print("Similarity method: jaccard")
    print(f"N-gram size: {args.n}")
    print(f"Threshold: {args.threshold:.2f}%")

    print_dataset_overview(profiles)
    print_similarity_reports(pair_reports, threshold=args.threshold)
    print_structural_vs_semantic_demo(pair_reports)
    print_graph_summary(pair_reports, threshold=args.threshold)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
