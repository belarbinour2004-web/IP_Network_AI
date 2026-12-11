
import streamlit as st
import networkx as nx
import matplotlib.pyplot as plt
from copy import deepcopy
from datetime import datetime

# ============================================================
# CONFIGURATION DE LA PAGE
# ============================================================

st.set_page_config(
    page_title="IP Network AI",
    page_icon="logo.png",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.title("IP Network AI")
st.subheader("Intelligent IP Network Management System")
st.write(
    "Plateforme intelligente de supervision, de diagnostic "
    "et de correction d'un réseau IP simulé."
)

# ============================================================
# HISTORIQUE
# ============================================================

if "historique" not in st.session_state:
    st.session_state.historique = []


def enregistrer_evenement(action, resultat):
    st.session_state.historique.append({
        "Date et heure": datetime.now().strftime("%d/%m/%Y %H:%M:%S"),
        "Action": action,
        "Résultat": resultat
    })


# ============================================================
# CONFIGURATION DU SCENARIO
# ============================================================

st.sidebar.header("Configuration du réseau")

scenario = st.sidebar.selectbox(
    "Choisir un scénario :",
    [
        "Réseau normal",
        "Congestion",
        "Perte de paquets",
        "Panne d'une liaison"
    ]
)

test_rollback = st.sidebar.checkbox(
    "Tester le rollback (simuler un échec)"
)

# ============================================================
# CREATION DU RESEAU
# ============================================================

def create_network():
    network = nx.Graph()

    network.add_edge(
        "R1", "R2",
        capacity=100,
        traffic=40,
        latency=5,
        packet_loss=1.0
    )

    network.add_edge(
        "R2", "R4",
        capacity=100,
        traffic=50,
        latency=20,
        packet_loss=1.0
    )

    network.add_edge(
        "R1", "R3",
        capacity=100,
        traffic=30,
        latency=8,
        packet_loss=0.5
    )

    network.add_edge(
        "R3", "R4",
        capacity=100,
        traffic=25,
        latency=7,
        packet_loss=1.0
    )

    return network


G = create_network()

# Sauvegarde de l'état initial
initial_network = deepcopy(G)

# ============================================================
# APPLICATION DES SCENARIOS
# ============================================================

if scenario == "Congestion":
    G["R2"]["R4"]["traffic"] = 95

elif scenario == "Perte de paquets":
    G["R2"]["R4"]["packet_loss"] = 8.0

elif scenario == "Panne d'une liaison":
    G.remove_edge("R2", "R4")


# ============================================================
# RECHERCHE DU MEILLEUR CHEMIN
# ============================================================

def edge_is_usable(data):
    available = data["capacity"] - data["traffic"]
    utilization = data["traffic"] / data["capacity"]

    return (
        available > 0
        and data["packet_loss"] < 3
        and utilization < 0.80
    )


def find_best_path(network):
    possible_paths = nx.all_simple_paths(
        network, "R1", "R4"
    )

    valid_paths = []

    for path in possible_paths:
        valid = True

        for i in range(len(path) - 1):
            data = network[path[i]][path[i + 1]]

            if not edge_is_usable(data):
                valid = False
                break

        if valid:
            valid_paths.append(path)

    if not valid_paths:
        return None

    return min(
        valid_paths,
        key=lambda path: sum(
            network[path[i]][path[i + 1]]["latency"]
            for i in range(len(path) - 1)
        )
    )


# ============================================================
# CALCUL DES PERFORMANCES
# ============================================================

def calculate_metrics(network, path):

    if path is None:
        return None

    latency = 0
    available_bandwidth = float("inf")
    success_probability = 1.0

    for i in range(len(path) - 1):

        u = path[i]
        v = path[i + 1]

        if not network.has_edge(u, v):
            return None

        data = network[u][v]

        latency += data["latency"]

        available = data["capacity"] - data["traffic"]

        available_bandwidth = min(
            available_bandwidth,
            available
        )

        success_probability *= (
            1 - data["packet_loss"] / 100
        )

    packet_loss = (
        1 - success_probability
    ) * 100

    return {
        "latency": latency,
        "bandwidth": available_bandwidth,
        "packet_loss": packet_loss
    }


# ============================================================
# AFFICHAGE DE LA TOPOLOGIE
# ============================================================

def display_network(network, title):

    fig, ax = plt.subplots(figsize=(8, 5))

    positions = {
        "R1": (0, 1),
        "R2": (1, 2),
        "R3": (1, 0),
        "R4": (2, 1)
    }

    edge_colors = []

    for u, v, data in network.edges(data=True):

        utilization = (
            data["traffic"] / data["capacity"]
        ) * 100

        if utilization >= 80 or data["packet_loss"] >= 3:
            edge_colors.append("red")
        else:
            edge_colors.append("green")

    nx.draw(
        network,
        positions,
        with_labels=True,
        node_color="lightblue",
        edge_color=edge_colors,
        node_size=2000,
        width=3,
        font_size=12,
        ax=ax
    )

    ax.set_title(title)
    st.pyplot(fig)
    plt.close(fig)


# ============================================================
# INTERFACE PRINCIPALE
# ============================================================

st.header("1. État du réseau")

display_network(G, "Topologie du réseau IP")

st.header("2. Diagnostic du réseau")

initial_path = find_best_path(G)

if initial_path is not None:

    st.success(
        "Chemin disponible : " + " → ".join(initial_path)
    )

    before = calculate_metrics(G, initial_path)

    st.write("Performances initiales :")
    st.json(before)

else:

    st.error("Aucun chemin valide entre R1 et R4.")
    before = None


# ============================================================
# ANALYSE ET CORRECTION
# ============================================================

st.header("3. Analyse intelligente")

if scenario == "Réseau normal":

    st.success("Le réseau fonctionne normalement.")

elif scenario == "Congestion":

    st.warning(
        "Congestion détectée sur la liaison R2-R4."
    )

elif scenario == "Perte de paquets":

    st.warning(
        "Perte de paquets détectée sur la liaison R2-R4."
    )

elif scenario == "Panne d'une liaison":

    st.error(
        "Panne détectée sur la liaison R2-R4."
    )

enregistrer_evenement(
    "Diagnostic",
    "Scénario analysé : " + scenario
)

st.header("4. Recherche d'une solution")

corrected_network = deepcopy(G)
corrected_path = find_best_path(corrected_network)

if corrected_path is not None:

    st.info(
        "Meilleur chemin trouvé : "
        + " → ".join(corrected_path)
    )

else:

    st.error(
        "Aucun chemin alternatif utilisable n'a été trouvé."
    )

# ============================================================
# APPLICATION DE LA CORRECTION SIMULEE
# ============================================================

backup_network = deepcopy(G)

if st.button("Lancer la correction automatique"):

    if scenario == "Réseau normal":

        st.success(
            "Le réseau est normal. Aucune correction nécessaire."
        )

    elif corrected_path is None:

        st.error(
            "Correction impossible : aucun chemin alternatif."
        )

    else:

        corrected_network = deepcopy(G)

        # Réacheminement simulé du trafic
        if corrected_network.has_edge("R2", "R4"):
            corrected_network["R2"]["R4"]["traffic"] = max(
                0,
                corrected_network["R2"]["R4"]["traffic"] - 20
            )

        for i in range(len(corrected_path) - 1):

            u = corrected_path[i]
            v = corrected_path[i + 1]

            corrected_network[u][v]["traffic"] += 20

        # Vérification du chemin après correction
        path_after = find_best_path(corrected_network)

        success = (
            path_after is not None
            and not test_rollback
        )

        if success:

            st.success(
                "Correction simulée et validée."
            )

            enregistrer_evenement(
                "Correction automatique",
                "Correction validée"
            )

            st.header("5. Réseau après correction")

            display_network(
                corrected_network,
                "Réseau après correction"
            )

            metrics_after = calculate_metrics(
                corrected_network,
                path_after
            )

            st.write("Performances après correction :")
            st.json(metrics_after)

        else:

            st.error("Correction non validée.")

            st.warning(
                "Activation du rollback automatique."
            )

            corrected_network = deepcopy(backup_network)

            enregistrer_evenement(
                "Rollback",
                "État initial restauré"
            )

            st.success(
                "Rollback effectué : état initial restauré."
            )

            display_network(
                corrected_network,
                "Réseau restauré"
            )


# ============================================================
# HISTORIQUE
# ============================================================

st.header("6. Historique des actions de l'agent")

if st.session_state.historique:

    st.dataframe(
        st.session_state.historique,
        use_container_width=True
    )

    if st.button("Effacer l'historique"):

        st.session_state.historique = []
        st.rerun()

else:

    st.info(
        "Aucune action enregistrée pour le moment."
    )
