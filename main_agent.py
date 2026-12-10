
import networkx as nx
from copy import deepcopy

FLOW = 20
PACKET_LOSS_THRESHOLD = 3

WEIGHT_LATENCY = 0.4
WEIGHT_BANDWIDTH = 0.3
WEIGHT_PACKET_LOSS = 0.3

MAX_LATENCY = 30


def create_network():
    network = nx.Graph()

    network.add_edge(
        "R1", "R2",
        capacity=100, traffic=40, latency=5, packet_loss=1
    )

    network.add_edge(
        "R2", "R4",
        capacity=100, traffic=95, latency=20, packet_loss=8
    )

    network.add_edge(
        "R1", "R3",
        capacity=100, traffic=30, latency=8, packet_loss=0.5
    )

    network.add_edge(
        "R3", "R4",
        capacity=100, traffic=25, latency=7, packet_loss=1
    )

    return network


def display_network(network):
    print("\n--- ETAT DU RESEAU ---")

    for u, v, data in network.edges(data=True):
        utilization = data["traffic"] / data["capacity"] * 100

        print(
            f"{u}-{v} : "
            f"Utilisation={utilization:.1f}% | "
            f"Latence={data['latency']} ms | "
            f"Pertes={data['packet_loss']}%"
        )


def calculate_latency(network, path):
    total = 0

    for i in range(len(path) - 1):
        u, v = path[i], path[i + 1]
        total += network[u][v]["latency"]

    return total


def calculate_available_bandwidth(network, path):
    values = []

    for i in range(len(path) - 1):
        u, v = path[i], path[i + 1]
        data = network[u][v]

        values.append(data["capacity"] - data["traffic"])

    return min(values)


def calculate_path_packet_loss(network, path):
    success_rate = 1

    for i in range(len(path) - 1):
        u, v = path[i], path[i + 1]
        loss = network[u][v]["packet_loss"]

        success_rate *= (1 - loss / 100)

    return (1 - success_rate) * 100


def calculate_score(network, path):
    latency = calculate_latency(network, path)
    bandwidth = calculate_available_bandwidth(network, path)
    packet_loss = calculate_path_packet_loss(network, path)

    latency_score = latency / 50
    bandwidth_score = 1 - bandwidth / 100
    loss_score = packet_loss / PACKET_LOSS_THRESHOLD

    return (
        WEIGHT_LATENCY * latency_score
        + WEIGHT_BANDWIDTH * bandwidth_score
        + WEIGHT_PACKET_LOSS * loss_score
    )


def find_best_path(network, source, destination):
    paths = nx.all_simple_paths(network, source, destination)
    valid_paths = []

    print("\n--- COMPARAISON DES CHEMINS ---")

    for path in paths:
        suitable = True

        for i in range(len(path) - 1):
            u, v = path[i], path[i + 1]
            data = network[u][v]

            remaining = data["capacity"] - data["traffic"]
            loss = data["packet_loss"]

            if remaining < FLOW or loss >= PACKET_LOSS_THRESHOLD:
                suitable = False
                break

        if suitable:
            score = calculate_score(network, path)
            valid_paths.append((score, path))

            print(f"Chemin {path} : score = {score:.4f}")
        else:
            print(f"Chemin {path} : non retenu")

    if not valid_paths:
        return None

    valid_paths.sort(key=lambda item: item[0])

    return valid_paths[0][1]


def apply_correction(network, scenario, path):
    if scenario in ("congestion", "pertes", "test_rollback"):
        network["R2"]["R4"]["traffic"] -= FLOW

    for i in range(len(path) - 1):
        u, v = path[i], path[i + 1]
        network[u][v]["traffic"] += FLOW

    print("Correction appliquee dans la simulation.")



def measure_performance(network, path):
    return {
        "latency": calculate_latency(network, path),
        "bandwidth": calculate_available_bandwidth(network, path),
        "packet_loss": calculate_path_packet_loss(network, path)
    }


def display_comparison(before, after):
    print("\n--- COMPARAISON AVANT / APRES ---")

    print(
        f"Latence : {before['latency']} ms "
        f"-> {after['latency']} ms"
    )

    print(
        f"Bande passante : {before['bandwidth']} Mbps "
        f"-> {after['bandwidth']} Mbps"
    )

    print(
        f"Pertes : {before['packet_loss']:.3f}% "
        f"-> {after['packet_loss']:.3f}%"
    )

    if before["latency"] > 0:
        gain = (
            (before["latency"] - after["latency"])
            / before["latency"] * 100
        )
        print(f"Evolution de la latence : {gain:.2f}%")

    if before["bandwidth"] > 0:
        gain = (
            (after["bandwidth"] - before["bandwidth"])
            / before["bandwidth"] * 100
        )
        print(f"Evolution de la bande passante : {gain:.2f}%")

    if before["packet_loss"] > 0:
        gain = (
            (before["packet_loss"] - after["packet_loss"])
            / before["packet_loss"] * 100
        )
        print(f"Reduction des pertes : {gain:.2f}%")


def verify_correction(network, path):
    latency = calculate_latency(network, path)
    bandwidth = calculate_available_bandwidth(network, path)
    packet_loss = calculate_path_packet_loss(network, path)

    print("\n--- VERIFICATION DES PERFORMANCES ---")
    print("Latence :", latency, "ms")
    print("Debit disponible :", bandwidth, "Mbps")
    print("Pertes estimees :", round(packet_loss, 3), "%")

    valid = (
        latency <= MAX_LATENCY
        and bandwidth >= 0
        and packet_loss < PACKET_LOSS_THRESHOLD
    )

    return valid


def run_scenario(scenario):
    network = create_network()

    print("\n================================")
    print("SCENARIO :", scenario.upper())
    print("================================")

    if scenario == "normal":
        network["R2"]["R4"]["traffic"] = 50
        network["R2"]["R4"]["packet_loss"] = 1

    elif scenario == "pertes":
        network["R2"]["R4"]["traffic"] = 60

    elif scenario == "panne":
        network.remove_edge("R2", "R4")

    elif scenario == "test_rollback":
        print("Test d'une correction volontairement degradee.")

    display_network(network)

    source = "R1"
    destination = "R4"

    if not nx.has_path(network, source, destination):
        print("Aucun chemin disponible.")
        return

    path = find_best_path(network, source, destination)

    if path is None:
        print("Aucun chemin adapte disponible.")
        return

    print("\n--- DECISION DE L'AGENT ---")

    # Sauvegarde avant correction
    backup = deepcopy(network)

    # Mesures avant correction
    before = measure_performance(network, path)

    print("\nPerformances avant correction :")
    print(before)

    # Application de la correction
    apply_correction(network, scenario, path)

    # Simulation volontaire d'un echec
    if scenario == "test_rollback":
        network["R1"]["R3"]["packet_loss"] = 5
        print("Anomalie simulee apres la correction.")

    # Mesures apres correction
    after = measure_performance(network, path)

    display_comparison(before, after)

    # Verification
    if verify_correction(network, path):
        print("\nCORRECTION VALIDEE.")
        print("Le nouvel etat du reseau est conserve.")

    else:
        print("\nECHEC DE LA CORRECTION.")
        print("Activation du ROLLBACK...")

        network = backup

        print("Retour a l'etat precedent effectue.")

    print("\n--- ETAT FINAL DU RESEAU ---")
    display_network(network)
    run_scenario("normal")
    run_scenario("congestion")
    run_scenario("pertes")
    run_scenario("panne")
    run_scenario("test_rollback")