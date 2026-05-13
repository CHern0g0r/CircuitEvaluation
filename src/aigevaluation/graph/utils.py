import networkx as nx


def convert_to_edge_inverted(graph: nx.DiGraph) -> nx.DiGraph:
    converted = nx.DiGraph()
    node_data = graph.nodes

    converted.add_nodes_from(
        (node, data.copy())
        for node, data in graph.nodes(data=True)
        if data.get('type', data.get('node_type')) != 'NOT'
    )

    for source, target, data in graph.edges(data=True):
        if node_data[target].get('type',
                                 node_data[target].get('node_type')
                                 ) == 'NOT':
            edge_data = data.copy()
            edge_data['type'] = 'INV'
            for not_successor in graph.successors(target):
                converted.add_edge(source, not_successor, **edge_data)
        elif node_data[source].get('type',
                                   node_data[source].get('node_type')
                                   ) != 'NOT':
            edge_data = data.copy()
            edge_data.setdefault('type', 'REG')
            converted.add_edge(source, target, **edge_data)

    return converted


def convert_to_node_inverted(graph: nx.DiGraph) -> nx.DiGraph:
    converted = nx.DiGraph()
    node_data = graph.nodes
    i = len(node_data)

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
            if edata.get('type', edata.get('edge_type')) == 'INV':
                inv_children.append(t)
            else:
                converted.add_edge(node, t, type='REG')

        if len(inv_children) > 0:
            # print('add NOT')
            converted.add_node(i, type='NOT')
            for child in inv_children:
                converted.add_edge(node, i, type='REG')
                converted.add_edge(i, child, type='REG')
            i += 1

        # for s, t, edata in converted.edges(data=True):
        #     print(s, t, edata)

    return converted
