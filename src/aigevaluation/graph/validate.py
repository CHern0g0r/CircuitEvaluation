import networkx as nx


_NODE_TYPES = {'INPUT', 'OUTPUT', 'AND', 'NOT'}
_EDGE_TYPES = {'REG', 'INV'}


def validate_graph(graph: nx.DiGraph) -> bool:
    if not nx.is_directed_acyclic_graph(graph):
        return False, 'Not a DAG'
    for _, data in graph.nodes(data=True):
        type = None
        if 'type' in data:
            type = data['type']
        elif 'node_type' in data:
            type = data['node_type']
        else:
            return False, 'Node type not found'
        if type not in _NODE_TYPES:
            return False, 'Invalid node type'

    for _, _, data in graph.edges(data=True):
        type = None
        if 'type' in data:
            type = data['type']
        elif 'edge_type' in data:
            type = data['edge_type']
        else:
            return True, 'Non-typed edges'
        if type not in _EDGE_TYPES:
            return False, 'Invalid edge type'
    return True, ''


def validate_graph_batch(graphs: list[nx.DiGraph]) -> list[bool]:
    return [validate_graph(graph)[0] for graph in graphs]
