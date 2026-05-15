import networkx as nx

_NODE_TYPES = {'INPUT', 'OUTPUT', 'AND', 'NOT'}
_EDGE_TYPES = {'REG', 'INV'}


def convert_to_edge_inverted(graph: nx.DiGraph) -> nx.DiGraph:
    converted = nx.DiGraph()
    node_data = graph.nodes

    converted.add_nodes_from(
        (node, data.copy())
        for node, data in graph.nodes(data=True)
        if data.get('type') != 'NOT'
    )

    for source, target, data in graph.edges(data=True):
        if node_data[target].get('type') == 'NOT':
            edge_data = data.copy()
            edge_data['type'] = 'INV'
            for not_successor in graph.successors(target):
                converted.add_edge(source, not_successor, **edge_data)
        elif node_data[source].get('type') != 'NOT':
            edge_data = data.copy()
            edge_data.setdefault('type', 'REG')
            converted.add_edge(source, target, **edge_data)

    return converted


def convert_to_node_inverted(graph: nx.DiGraph) -> nx.DiGraph:
    converted = nx.DiGraph()
    i = 0

    def next_node_id():
        nonlocal i
        while i in converted:
            i += 1
        node_id = i
        i += 1
        return node_id

    converted.add_nodes_from(
        (node, data.copy())
        for node, data in graph.nodes(data=True)
    )

    for node, data in graph.nodes(data=True):
        out_edges = list(graph.out_edges(node, data=True))
        # print('--'*5)
        # print(node, out_edges)
        inv_children = []
        for s, t, edata in out_edges:
            if edata.get('type') == 'INV':
                inv_children.append(t)
            else:
                converted.add_edge(node, t, type='REG')

        if len(inv_children) > 0:
            # print('add NOT')
            not_node = next_node_id()
            converted.add_node(not_node, type='NOT')
            for child in inv_children:
                converted.add_edge(node, not_node, type='REG')
                converted.add_edge(not_node, child, type='REG')

        # for s, t, edata in converted.edges(data=True):
        #     print(s, t, edata)

    return converted
