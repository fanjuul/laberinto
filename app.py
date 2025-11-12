from __future__ import annotations

import json
from dataclasses import dataclass
from typing import Dict, List, Tuple

import streamlit as st
from graphviz import Graph


DEFAULT_GRAPH: Dict[str, List[str]] = {
    "A": ["B", "C", "D"],
    "B": ["A"],
    "C": ["A", "D"],
    "D": ["A", "C", "E"],
    "E": ["D"],
}


@dataclass
class BFSResult:
    visited_order: List[str]
    shortest_path: List[str]
    reached_goal: bool


def breadth_first_search(graph: Dict[str, List[str]], start: str, goal: str) -> BFSResult:

    if start not in graph:
        raise ValueError(f"El nodo inicial '{start}' no existe en el grafo")
    if goal not in graph:
        raise ValueError(f"El nodo objetivo '{goal}' no existe en el grafo")

    queue: List[str] = [start]
    parents: Dict[str, str | None] = {start: None}
    visited_order: List[str] = []

    while queue:
        node = queue.pop(0)
        visited_order.append(node)

        if node == goal:
            break

        for neighbor in graph.get(node, []):
            if neighbor not in parents:
                parents[neighbor] = node
                queue.append(neighbor)

    path: List[str] = []
    reached_goal = goal in parents
    if reached_goal:
        cursor: str | None = goal
        while cursor is not None:
            path.append(cursor)
            cursor = parents[cursor]
        path.reverse()

    return BFSResult(visited_order=visited_order, shortest_path=path, reached_goal=reached_goal)


def parse_graph(raw: str) -> Tuple[Dict[str, List[str]], str | None]:

    try:
        data = json.loads(raw)
        graph = {str(node): [str(neigh) for neigh in neighbours] for node, neighbours in data.items()}
        return graph, None
    except Exception as exc:  # noqa: BLE001 - show friendly error in UI
        return DEFAULT_GRAPH, f"No se pudo interpretar el grafo personalizado: {exc}"


def build_graphviz(graph: Dict[str, List[str]], path: List[str]) -> Graph:

    dot = Graph(engine="dot")
    path_set = set(path)
    highlighted_edges = set(zip(path, path[1:])) if len(path) >= 2 else set()

    for node in graph:
        color = "#1985A1" if node in path_set else "#CCCCCC"
        dot.node(node, node, style="filled", fillcolor=color, fontcolor="#FFFFFF")

    for node, neighbours in graph.items():
        for neighbour in neighbours:
            edge = tuple(sorted((node, neighbour)))
            color = "#F39C12" if edge in highlighted_edges or tuple(reversed(edge)) in highlighted_edges else "#999999"
            dot.edge(node, neighbour, color=color)

    return dot


def main() -> None:
    st.title("Laberinto FanJul - Buscador BFS")
    st.write(
        "Carga o edita el grafo del laberinto, elige los nodos inicial y objetivo,"
        " y ejecuta BFS para encontrar la ruta más corta."
    )

    st.sidebar.header("Configuración del grafo")
    graph_text = st.sidebar.text_area(
        "Grafo (JSON)",
        value=json.dumps(DEFAULT_GRAPH, indent=2, ensure_ascii=False),
        height=200,
    )

    graph, error = parse_graph(graph_text)
    if error:
        st.sidebar.error(error)

    nodes = sorted(graph.keys())
    if not nodes:
        st.error("El grafo está vacío. Agrega nodos válidos en la configuración.")
        return

    start = st.selectbox("Nodo inicial", nodes, index=0)
    goal = st.selectbox("Nodo objetivo", nodes, index=min(1, len(nodes) - 1))

    if st.button("Resolver laberinto"):
        try:
            result = breadth_first_search(graph, start, goal)
        except ValueError as err:
            st.error(str(err))
            return

        col1, col2 = st.columns(2)
        with col1:
            st.subheader("Orden de visita")
            st.write(" → ".join(result.visited_order) or "Sin nodos visitados")

        with col2:
            st.subheader("Ruta encontrada")
            if result.reached_goal:
                st.success(" → ".join(result.shortest_path))
            else:
                st.warning("No se pudo llegar al nodo objetivo con BFS.")

        st.graphviz_chart(build_graphviz(graph, result.shortest_path))

    st.caption(
        "Tip: usa JSON para describir el grafo. Ejemplo: { 'A': ['B', 'C'], 'B': ['A'] }"
    )


if __name__ == "__main__":
    main()
