import networkx as nx
import matplotlib.pyplot as plt
import pandas as pd

# Simuloidaan LAN-kytkimet ja laitteet
# Solmut ovat kytkimiä, reunat kaapeleita
G = nx.Graph()
G.add_edges_from([
    ('SW1', 'SW2'),
    ('SW2', 'SW3'),
    ('SW3', 'SW1'),  # Silmukka
    ('SW1', 'HostA'),
    ('SW2', 'HostB'),
    ('SW3', 'HostC')
])

hosts = ['HostA', 'HostB', 'HostC']

# Funktio simuloi broadcastin ilman STP:tä
def simulate_broadcast_no_stp(graph, source, max_hops=10):
    messages = 0
    visited = {}
    queue = [(source, 0)]

    while queue:
        node, hop = queue.pop(0)
        messages += 1
        if hop >= max_hops:
            continue
        for neighbor in graph.neighbors(node):
            # ilman STP:tä paketti voidaan lähettää uudelleen samaan kytkimeen
            queue.append((neighbor, hop+1))
    return messages

# Funktio simuloi broadcastin STP:n kanssa (silmukat poistettu)
def simulate_broadcast_stp(graph, source):
    tree = nx.minimum_spanning_tree(graph)
    messages = 0
    visited = set()
    queue = [source]

    while queue:
        node = queue.pop(0)
        messages += 1
        visited.add(node)
        for neighbor in tree.neighbors(node):
            if neighbor not in visited:
                queue.append(neighbor)
    return messages

# Simulointi
results = []
for host in hosts:
    msgs_no_stp = simulate_broadcast_no_stp(G, host, max_hops=5)
    msgs_stp = simulate_broadcast_stp(G, host)
    results.append({'Host': host, 'No STP': msgs_no_stp, 'With STP': msgs_stp})

# DataFrame ja tulokset
df = pd.DataFrame(results)
print(df)

# Piirretään kuvaaja
x = df['Host']
plt.bar(x, df['No STP'], alpha=0.7, label='No STP')
plt.bar(x, df['With STP'], alpha=0.7, label='With STP')
plt.ylabel('Broadcast messages sent')
plt.title('Simulated Broadcast Traffic in LAN')
plt.legend()
plt.show()

# Piirretään verkko, jossa näkyy silmukka
pos = nx.spring_layout(G)
nx.draw(G, pos, with_labels=True, node_color='lightblue', node_size=1000)
nx.draw_networkx_edges(G, pos)
plt.show()

