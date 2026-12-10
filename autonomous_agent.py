

import networkx as nx

# 1. Creation du reseau
network = nx.Graph()

network.add_edge("R1", "R2", traffic=40)
network.add_edge("R2", "R4", traffic=50)
network.add_edge("R1", "R3", traffic=30)
network.add_edge("R3", "R4", traffic=25)

print("=== AGENT DE DETECTION DES PANNES ===\n")

# 2. Simulation d'une panne
print("Simulation : panne de la liaison R2-R4")

network.remove_edge("R2", "R4")

# 3. Detection et diagnostic
print("\nDIAGNOSTIC DU RESEAU")

if not network.has_edge("R2", "R4"):
    print("ALERTE : liaison R2-R4 indisponible !")

# 4. Recherche d'un chemin alternatif
print("\nRECHERCHE D'UN CHEMIN ALTERNATIF")

try:
    path = nx.shortest_path(network, "R1", "R4")

    print("Nouveau chemin trouve :", path)

    # 5. Verification
    print("\nVERIFICATION")

    if nx.has_path(network, "R1", "R4"):
        print("SUCCES : R1 peut toujours communiquer avec R4.")
        print("Le chemin alternatif est disponible.")
    else:
        print("ECHEC : aucune communication possible.")

except nx.NetworkXNoPath:
    print("ECHEC : aucun chemin alternatif disponible.")

print("\n=== FIN DE LA SIMULATION ===")
