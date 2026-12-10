import networkx as nx
import matplotlib.pyplot as plt

# Creation du reseau
network = nx.Graph()

# Ajout des routeurs
network.add_nodes_from(["R1", "R2", "R3", "R4"])

# Connexion des routeurs
network.add_edge("R1", "R2", weight=1)
network.add_edge("R2", "R4", weight=2)
network.add_edge("R1", "R3", weight=4)
network.add_edge("R3", "R4", weight=2)

# Recherche du meilleur chemin
path = nx.shortest_path(
    network, "R1", "R4", weight="weight"
)

print("Meilleur chemin :", path)

# Dessin du reseau
positions = nx.spring_layout(network, seed=10)

nx.draw(
    network,
    positions,
    with_labels=True,
    node_size=2000,
    node_color="lightblue"
)

labels = nx.get_edge_attributes(network, "weight")
nx.draw_networkx_edge_labels(
    network, positions, edge_labels=labels
)

plt.title("Notre premier reseau virtuel")

plt.savefig(
    "network_topology.png",
    format="png",
    bbox_inches="tight"
)

print("Image enregistree avec succes !")
# Simulation d'une panne
print("\nSimulation d'une panne entre R2 et R4")

network.remove_edge("R2", "R4")

new_path = nx.shortest_path(
    network, "R1", "R4", weight="weight"
)

print("Nouveau chemin :", new_path)