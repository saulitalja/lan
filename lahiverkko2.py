#!/usr/bin/env python3
import subprocess
import re
import platform
import networkx as nx
import matplotlib.pyplot as plt

ARP_FILE = "arp.txt"

def read_arp_table():
    """Lukee järjestelmän arp-taulun ja palauttaa listan (ip, mac)."""
    osn = platform.system().lower()
    cmd = ["arp", "-a"] if "windows" in osn else ["arp", "-n"]
    try:
        output = subprocess.check_output(cmd, text=True, stderr=subprocess.DEVNULL)
    except Exception as e:
        print(f"Virhe arp-taulun luvussa: {e}")
        return []

    # Etsitään IP- ja MAC-osoitteet
    entries = []
    for line in output.splitlines():
        ip_match = re.search(r"(\d{1,3}(?:\.\d{1,3}){3})", line)
        mac_match = re.search(r"([0-9a-fA-F]{2}[-:]){5}[0-9a-fA-F]{2}", line)
        if ip_match and mac_match:
            ip = ip_match.group(1)
            mac = mac_match.group(0)
            entries.append((ip, mac.lower()))
    return entries

def save_to_file(entries):
    """Tallentaa arp-taulun tiedostoon."""
    with open(ARP_FILE, "w") as f:
        for ip, mac in entries:
            f.write(f"{ip}\t{mac}\n")
    print(f"Tallennettu {len(entries)} merkintää tiedostoon {ARP_FILE}")

def draw_topology(entries):
    """Piirtää yksinkertaisen verkon topologiakuvan."""
    G = nx.Graph()

    # Oletetaan, että paikallinen kone on 'Local Host'
    local_node = "Local Host"
    G.add_node(local_node)

    for ip, mac in entries:
        G.add_node(ip, label=f"{ip}\n{mac}")
        G.add_edge(local_node, ip)

    pos = nx.spring_layout(G, seed=42)
    labels = {n: G.nodes[n].get("label", n) for n in G.nodes}

    plt.figure(figsize=(10, 6))
    nx.draw(
        G, pos,
        with_labels=True,
        labels=labels,
        node_size=1800,
        node_color="#99ccff",
        font_size=8,
        font_weight="bold",
        edge_color="#333333"
    )
    plt.title("Lähiverkon ARP-topologia", fontsize=14)
    plt.axis("off")
    plt.show()

def main():
    entries = read_arp_table()
    if not entries:
        print("ARP-taulu on tyhjä tai sitä ei voitu lukea.")
        return
    save_to_file(entries)
    draw_topology(entries)

if __name__ == "__main__":
    main()
