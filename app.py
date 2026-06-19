"""Organized Streamlit dashboard for Jaccard-based plagiarism detection."""

from __future__ import annotations

from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory

import matplotlib.pyplot as plt
import networkx as nx
import streamlit as st

from clustering import build_similarity_graph, match_new_files_to_clusters, summarize_clusters
from main import load_python_files
from similarity import FileProfile, PairReport, build_pair_reports, build_profiles


st.set_page_config(page_title="Plagiarism Detection System", layout="wide")


def _pretty_name(name: str) -> str:
    return (
        name.replace("_messy", "_student_style")
        .replace("_", " ")
        .replace(".py", "")
        .replace("/", " / ")
        .title()
    )


def _pretty_edge(edge: str) -> str:
    left_part, separator, right_part = edge.partition(" -- ")
    if not separator:
        return edge
    right_name, separator_two, score = right_part.partition(" (")
    if not separator_two:
        return edge
    return f"{_pretty_name(left_part)} -- {_pretty_name(right_name)} ({score}"


def _report_lookup(pair_reports: list[PairReport]) -> dict[frozenset[str], PairReport]:
    return {frozenset((report.file_a, report.file_b)): report for report in pair_reports}


def _load_dataset_analysis(dataset_dir: Path, n_value: int) -> tuple[list[FileProfile], list[PairReport], nx.Graph, list, list[str]]:
    profiles = build_profiles(load_python_files(dataset_dir), dataset_dir=dataset_dir, n=n_value)
    pair_reports = build_pair_reports(profiles)
    graph = build_similarity_graph(pair_reports, threshold=THRESHOLD_DEFAULT)
    clusters, uniques = summarize_clusters(graph)
    return profiles, pair_reports, graph, clusters, uniques


def _draw_graph(graph: nx.Graph) -> plt.Figure:
    figure, axis = plt.subplots(figsize=(10, 6))
    if graph.number_of_nodes() == 0:
        axis.text(0.5, 0.5, "No graph available", ha="center", va="center")
        axis.axis("off")
        return figure

    positions = nx.spring_layout(graph, seed=42, k=1.0)
    labels = {(left, right): f"{data['weight']:.1f}%" for left, right, data in graph.edges(data=True)}
    nx.draw(
        graph,
        positions,
        with_labels=True,
        node_color="#F2C66D",
        edge_color="#475569",
        node_size=2200,
        font_size=8,
        ax=axis,
    )
    if labels:
        nx.draw_networkx_edge_labels(graph, positions, edge_labels=labels, font_size=7, ax=axis)
    axis.set_title("Dataset Cluster Graph")
    axis.axis("off")
    return figure


def _show_dataset_overview(profiles: list[FileProfile], clusters: list, uniques: list[str]) -> None:
    counts = Counter(profile.category for profile in profiles)
    metric_col1, metric_col2, metric_col3, metric_col4 = st.columns(4)
    metric_col1.metric("Dataset files", len(profiles))
    metric_col2.metric("Categories", len(counts))
    metric_col3.metric("Clusters", len(clusters))
    metric_col4.metric("Unique dataset files", len(uniques))

    st.subheader("Category Summary")
    summary_columns = st.columns(len(counts))
    for column, category in zip(summary_columns, sorted(counts)):
        column.metric(category, counts[category])


def _show_cluster_section(clusters: list, uniques: list[str], graph: nx.Graph) -> None:
    left_col, right_col = st.columns([1.15, 1])

    with left_col:
        st.subheader("Dataset Clusters")
        if not clusters:
            st.write("No dataset clusters formed at the current threshold.")
        else:
            for cluster in clusters:
                with st.expander(f"Cluster {cluster.cluster_id} ({cluster.size} files)", expanded=True):
                    st.write(f"Representative file: `{_pretty_name(cluster.leader)}`")
                    st.write("Cluster members:")
                    for member in cluster.members:
                        st.write(f"- {_pretty_name(member)}")
                    st.write("Similarity edges:")
                    for edge in cluster.edges:
                        st.write(f"- {_pretty_edge(edge)}")

        st.subheader("Unique Dataset Files")
        if uniques:
            for name in uniques:
                st.write(f"- {_pretty_name(name)}")
        else:
            st.write("None")

    with right_col:
        st.subheader("Cluster Graph")
        st.pyplot(_draw_graph(graph), use_container_width=True)


def _show_demo(pair_reports: list[PairReport]) -> None:
    st.subheader("Structural vs Semantic Demo")
    st.info("This system detects structural similarity, not semantic equivalence.")

    lookup = _report_lookup(pair_reports)
    demo_pairs = [
        (
            "Case 1: Same structure gives high similarity",
            "sorting/bubble_sort_clean.py",
            "sorting/bubble_sort_renamed.py",
        ),
        (
            "Case 2: Same logic with different structure gives lower similarity",
            "math/gcd_loop.py",
            "math/gcd_recursive.py",
        ),
    ]

    for title, left, right in demo_pairs:
        report = lookup.get(frozenset((left, right)))
        st.markdown(f"**{title}**")
        if report is None:
            st.write("Demo pair not found in dataset.")
            continue
        st.write(f"`{_pretty_name(left)}` vs `{_pretty_name(right)}`")
        st.write(f"Jaccard similarity: `{report.score:.2f}%`")
        st.write(report.conclusion)


def _build_uploaded_profiles(uploaded_files: list, n_value: int) -> list[FileProfile]:
    uploaded_profiles: list[FileProfile] = []
    with TemporaryDirectory() as temp_dir_name:
        temp_dir = Path(temp_dir_name)
        for uploaded_file in uploaded_files:
            temp_path = temp_dir / uploaded_file.name
            temp_path.parent.mkdir(parents=True, exist_ok=True)
            temp_path.write_bytes(uploaded_file.getbuffer())
            uploaded_profiles.append(build_profiles([temp_path], dataset_dir=temp_dir, n=n_value)[0])
    return uploaded_profiles


def _show_new_file_results(dataset_profiles: list[FileProfile], clusters: list, uploaded_profiles: list[FileProfile], threshold: float) -> None:
    st.subheader("New File or Folder Check")
    if not uploaded_profiles:
        st.write("Upload one Python file or multiple Python files to compare them with the existing dataset clusters.")
        return

    results = match_new_files_to_clusters(
        dataset_profiles=dataset_profiles,
        cluster_summaries=clusters,
        new_profiles=uploaded_profiles,
        threshold=threshold,
    )

    for result in results:
        if result.matched_cluster_id is not None:
            with st.expander(f"{_pretty_name(result.file_name)} -> matches Cluster {result.matched_cluster_id}", expanded=True):
                st.success(f"Matched Cluster {result.matched_cluster_id}")
                st.write(f"Representative file: `{_pretty_name(result.matched_cluster_leader or '')}`")
                st.write(f"Best dataset match: `{_pretty_name(result.matched_with or '')}`")
                st.write(f"Jaccard similarity: `{result.best_score:.2f}%`")
                st.write("Common structures:")
                for ngram in result.common_ngrams:
                    st.write(f"- {ngram}")
                st.write(result.conclusion)
        else:
            with st.expander(f"{_pretty_name(result.file_name)} -> unique", expanded=True):
                st.warning("Marked as unique")
                if result.matched_with is not None:
                    st.write(f"Best dataset comparison: `{_pretty_name(result.matched_with)}`")
                    st.write(f"Best Jaccard similarity: `{result.best_score:.2f}%`")
                st.write(result.conclusion)


THRESHOLD_DEFAULT = 70.0
NGRAM_DEFAULT = 3


def main() -> None:
    st.title("Plagiarism Detection System for Python Source Code")
    st.caption("Existing dataset files are clustered using Jaccard similarity. New files are then checked against those clusters.")

    with st.sidebar:
        st.header("Settings")
        dataset_path = st.text_input("Existing dataset folder", value="dataset")
        threshold = st.slider("Jaccard threshold (%)", min_value=0.0, max_value=100.0, value=THRESHOLD_DEFAULT, step=1.0)
        n_value = st.slider("N-gram size", min_value=2, max_value=5, value=NGRAM_DEFAULT, step=1)
        uploaded_files = st.file_uploader(
            "Upload new Python file or folder files",
            type=["py"],
            accept_multiple_files=True,
        )

    dataset_dir = Path(dataset_path)
    if not dataset_dir.exists() or not dataset_dir.is_dir():
        st.error(f"Dataset folder not found: `{dataset_dir}`")
        return

    dataset_file_paths = load_python_files(dataset_dir)
    if not dataset_file_paths:
        st.warning(f"No Python files found in `{dataset_dir}`")
        return

    dataset_profiles = build_profiles(dataset_file_paths, dataset_dir=dataset_dir, n=n_value)
    pair_reports = build_pair_reports(dataset_profiles)
    graph = build_similarity_graph(pair_reports, threshold=threshold)
    clusters, uniques = summarize_clusters(graph)

    st.subheader("How This Works")
    st.write("1. Existing dataset files are tokenized and converted into 3-gram patterns.")
    st.write("2. Jaccard similarity is used to connect structurally similar files.")
    st.write("3. Connected files form plagiarism clusters.")
    st.write("4. Each newly uploaded file is compared against those clusters.")
    st.write("5. If its best Jaccard match crosses the threshold, it is assigned to that cluster. Otherwise it is marked unique.")

    _show_dataset_overview(dataset_profiles, clusters, uniques)
    _show_cluster_section(clusters, uniques, graph)
    _show_demo(pair_reports)

    uploaded_profiles = _build_uploaded_profiles(uploaded_files, n_value) if uploaded_files else []
    _show_new_file_results(dataset_profiles, clusters, uploaded_profiles, threshold)


if __name__ == "__main__":
    main()
