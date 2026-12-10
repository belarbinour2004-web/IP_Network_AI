
import networkx as nx

# Creation du reseau
network = nx.Graph()

# Capacite des liaisons en Mbps
network.add_edge("R1", "R2", capacity=100, traffic=40)
network.add_edge("R2", "R4", capacity=100, traffic=95)
network.add_edge("R1", "R3", capacity=100, traffic=30)
network.add_edge("R3", "R4", capacity=100, traffic=25)

print("=== SURVEILLANCE DU RESEAU ===\n")

# Analyse des liaisons
for u, v, data in network.edges(data=True):

    capacity = data["capacity"]
    traffic = data["traffic"]

    utilization = (traffic / capacity) * 100

    print(f"Liaison {u} - {v}")
    print(f"Trafic : {traffic} Mbps")
    print(f"Capacite : {capacity} Mbps")
    print(f"Utilisation : {utilization:.1f}%")

    if utilization >= 80:
        print("ALERTE : CONGESTION DETECTEE !")
    else:
        print("Etat : NORMAL")

    print("-------------------------")
