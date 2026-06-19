"""Graph construction and cluster matching for plagiarism analysis."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Sequence

import networkx as nx

from similarity import FileProfile, PairReport, build_pair_report


@dataclass(frozen=True)
class ClusterSummary:
    """Human-readable summary of one connected component."""

    cluster_id: int
    size: int
    leader: str
    members: list[str]
    edges: list[str]


@dataclass(frozen=True)
class NewFileMatch:
    """Result of comparing one new file against existing clusters."""

    file_name: str
    matched_cluster_id: int | None
    matched_cluster_leader: str | None
    best_score: float
    matched_with: str | None
    common_ngrams: list[str]
    conclusion: str


def build_similarity_graph(pair_reports: Sequence[PairReport], threshold: float = 70.0) -> nx.Graph:
    """Build an undirected graph from high-similarity pairs."""
    graph = nx.Graph()

    for report in pair_reports:
        graph.add_node(report.file_a)
        graph.add_node(report.file_b)
        if report.score >= threshold:
            graph.add_edge(
                report.file_a,
                report.file_b,
                weight=report.score,
                shared=report.common_ngrams,
            )

    return graph


def _weighted_degree(graph: nx.Graph, node: str) -> float:
    return sum(data.get("weight", 0.0) for _left, _right, data in graph.edges(node, data=True))


def summarize_clusters(graph: nx.Graph) -> tuple[list[ClusterSummary], list[str]]:
    """Return cluster summaries and isolated files."""
    clusters: list[ClusterSummary] = []
    uniques: list[str] = []

    for cluster_id, component in enumerate(nx.connected_components(graph), start=1):
        members = sorted(component)
        if len(members) == 1:
            uniques.extend(members)
            continue

        leader = max(members, key=lambda name: (_weighted_degree(graph, name), graph.degree(name), name))
        edges: list[str] = []
        for left, right in sorted(graph.subgraph(component).edges()):
            weight = graph[left][right]["weight"]
            edges.append(f"{left} -- {right} ({weight:.2f}%)")

        clusters.append(
            ClusterSummary(
                cluster_id=cluster_id,
                size=len(members),
                leader=leader,
                members=members,
                edges=edges,
            )
        )

    return clusters, sorted(uniques)


def list_weighted_edges(graph: nx.Graph) -> list[str]:
    """Return all graph edges with similarity weights."""
    lines: list[str] = []
    for left, right, data in sorted(graph.edges(data=True)):
        lines.append(f"{left} -- {right} ({data['weight']:.2f}%)")
    return lines


def match_new_files_to_clusters(
    dataset_profiles: Sequence[FileProfile],
    cluster_summaries: Sequence[ClusterSummary],
    new_profiles: Sequence[FileProfile],
    threshold: float,
) -> list[NewFileMatch]:
    """Assign each new file to the most similar existing cluster, if any."""
    profile_lookup = {profile.display_name: profile for profile in dataset_profiles}
    results: list[NewFileMatch] = []

    for new_profile in new_profiles:
        best_cluster: ClusterSummary | None = None
        best_report: PairReport | None = None

        for cluster in cluster_summaries:
            for member_name in cluster.members:
                dataset_profile = profile_lookup[member_name]
                report = build_pair_report(new_profile, dataset_profile)
                if best_report is None or report.score > best_report.score:
                    best_report = report
                    best_cluster = cluster

        if best_cluster is not None and best_report is not None and best_report.score >= threshold:
            results.append(
                NewFileMatch(
                    file_name=new_profile.display_name,
                    matched_cluster_id=best_cluster.cluster_id,
                    matched_cluster_leader=best_cluster.leader,
                    best_score=best_report.score,
                    matched_with=best_report.file_b,
                    common_ngrams=best_report.common_ngrams,
                    conclusion=f"Matches Cluster {best_cluster.cluster_id} based on structural overlap.",
                )
            )
        else:
            score = best_report.score if best_report is not None else 0.0
            common_ngrams = best_report.common_ngrams if best_report is not None else []
            results.append(
                NewFileMatch(
                    file_name=new_profile.display_name,
                    matched_cluster_id=None,
                    matched_cluster_leader=None,
                    best_score=score,
                    matched_with=best_report.file_b if best_report is not None else None,
                    common_ngrams=common_ngrams,
                    conclusion="No existing cluster crosses the Jaccard threshold, so this file is treated as unique.",
                )
            )

    return results
