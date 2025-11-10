"""
ARP-pohjainen LAN-simulaatio

Ohjelma lukee järjestelmän ARP-taulun (tai tiedostosta annetun arp -a -tuloksen),
käyttää IP-osoitteita verkon solmuina ja simuloi broadcast-liikennettä
ilman STP:tä ja STP:n kanssa. Tulokset näytetään taulukkona ja pylväsdiagrammina.

Käyttö:
  python arp_broadcast_sim_ip.py           # käyttää järjestelmän `arp -a` -komentoa
  python arp_broadcast_sim_ip.py arp.txt  # lukee arp -a -tuloksen tiedostosta

HUOM: Tämä on simulaatio. Ohjelma EI lähetä oikeita verkko-broadcasteja.
"""

import subprocess
import re
import networkx as nx
import matplotlib.pyplot as plt
import pandas as pd
import sys


def read_arp_entries_from_system():
    """Käyttää järjestelmän arp -a komentoa ja palauttaa listan IP-osoitteita."""
    try:
        proc = subprocess.run(['arp', '-a'], capture_output=True, text=True, check=True)
        out = proc.stdout
    except Exception as e:
        raise RuntimeError(f"Failed to run 'arp -a': {e}")
    return extract_ips_from_arp_output(out)


def read_arp_entries_from_file(path):
    with open(path, 'r', encoding='utf-8') as f:
        return extract_ips_from_arp_output(f.read())


def extract_ips_from_arp_output(output):
    # Etsi IPv4-osoitteet muodossa d.d.d.d
    ips = re.findall(r"(\d{1,3}(?:\.\d{1,3}){3})", output)
    # Poistetaan duplikaatit säilyttäen järjestys
    seen = set()
    uniq = []
    for ip in ips:
        if ip not in seen:
            seen.add(ip)
            uniq.append(ip)
    return uniq


# Rakennetaan verkko arp-osoitteista
# Lähestymistapa:
# - Jos ARP-listassa on vähintään 3 IP-osoitetta, käytetään ensimmäisiä 3 "kytkiminä" (hallinta-IP:t)
# - Loput IP:t liitetään isänniksi näihin kytkimiin ympyrän mukaisesti
# - Jos IP-osoitteita on vähemmän kuin 3, generoidaan tarvittavat "kytkimet" paikannimillä

def build_network_from_arp(ips):
    switches = []
    hosts = []
    if len(ips) >= 3:
        switches = ips[:3]
        hosts = ips[3:]
    else:
        # Luo muutama paikallinen "kytkin" ja aseta kaikki IP:t isänniksi
        switches = ['SW1', 'SW2', 'SW3']
        hosts = ips

    G = nx.Graph()
    # Lisää kytkinten välinen silmukka
    for s in switches:
        G.add_node(s, kind='switch')
    for i in range(len(switches)):
        a = switches[i]
        b = switches[(i+1) % len(switches)]
        G.add_edge(a, b)

    # Liitä hostit kytkimiin round-robin tavalla
    for idx, h in enumerate(hosts):
        sw = switches[idx % len(switches)]
        G.add_node(h, kind='host')
        G.add_edge(sw, h)

    return G, switches, hosts

# Funktio simuloi broadcastin ilman STP:tä
def simulate_broadcast_no_stp(graph, source, max_hops=10):
    messages = 0
    queue = [(source, 0)]

    while queue:
        node, hop = queue.pop(0)
        messages += 1
        if hop >= max_hops:
            continue
        for neighbor in graph.neighbors(node):
            queue.append((neighbor, hop+1))
    return messages

# Funktio simuloi broadcastin STP:n kanssa (silmukat poistettu)
def simulate_broadcast_stp(graph, source):
    # Poistetaan silmukat muodostamalla vähimmäispainoinen puu (MST)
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


if __name__ == '__main__':
    # Jos käyttäjä antoi tiedostopolun, luetaan se
    if len(sys.argv) > 1:
        path = sys.argv[1]
        ips = read_arp_entries_from_file(path)
    else:
        ips = read_arp_entries_from_system()

    if not ips:
        print("Ei löytynyt ARP-merkintöjä. Voit antaa arp -a -tuloksen tiedostona komennolla: python arp_broadcast_sim_ip.py arp.txt")
        sys.exit(1)

    G, switches, hosts = build_network_from_arp(ips)

    # Simulointi: käytetään isäntiä (IP:t) lähteenä
    results = []
    sources = hosts if hosts else switches  # jos ei hosteja, käytä kytkimiä lähteinä
    for src in sources:
        msgs_no_stp = simulate_broadcast_no_stp(G, src, max_hops=10)
        msgs_stp = simulate_broadcast_stp(G, src)
        results.append({'Source': src, 'No STP': msgs_no_stp, 'With STP': msgs_stp})

    df = pd.DataFrame(results)
    print(df.to_string(index=False))

    # Piirretään pylväsdiagrammi
    x = df['Source']
    plt.figure(figsize=(10,6))
    width = 0.35
    ind = range(len(x))
    plt.bar([i - width/2 for i in ind], df['No STP'], width=width, label='No STP')
    plt.bar([i + width/2 for i in ind], df['With STP'], width=width, label='With STP')
    plt.xticks(ind, x, rotation=45, ha='right')
    plt.ylabel('Broadcast messages sent (simulated)')
    plt.title('Simulated Broadcast Traffic (ARP-based nodes)')
    plt.legend()
    plt.tight_layout()
    plt.show()

    # Piirretään verkon rakenne
    pos = nx.spring_layout(G)
    node_colors = ['lightgreen' if G.nodes[n].get('kind')=='switch' else 'lightblue' for n in G.nodes]
    plt.figure(figsize=(8,6))
    nx.draw(G, pos, with_labels=True, node_color=node_colors, node_size=1000)
    plt.title('Simulated LAN topology (nodes from ARP table)')
    plt.show()