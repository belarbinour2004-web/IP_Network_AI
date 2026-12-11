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
    """Un lien est utilisable s'il a de la capacité et peu de pertes."""
    available = data["capacity"] - data["traffic"]
    utilization = data["traffic"] / data["capacity"]

    return (
        available > 0
        and data["packet_loss"] < 3
        and utilization < 0.80
    )


def find_best_path(network):
    """Choisit le chemin utilisable ayant la latence totale la plus faible."""
    try:
        possible_paths = nx.all_simple_paths(network, "R1", "R4")
    except (nx.NetworkXNoPath, nx.NodeNotFound):
        return None

    valid_paths = []

    for path in possible_paths:
        valid = True

        for index in range(len(path) - 1):
            data = network[path[index]][path[index + 1]]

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


def get_affected_path(network):
    """Retourne la route habituelle R1-R2-R4 si elle existe."""
    if network.has_edge("R1", "R2") and network.has_edge("R2", "R4"):
        return ["R1", "R2", "R4"]
    return None


# ============================================================
# CALCUL DES PERFORMANCES
# ============================================================
        available_bandwidth = min(available_bandwidth, available)

        success_probability *= (1 - data["packet_loss"] / 100)

    packet_loss = (1 - success_probability) * 100

    return {
        "latency": latency,
        "bandwidth": available_bandwidth,
        "packet_loss": packet_loss
    }


# ============================================================
# APPLICATION DE LA CORRECTION
# ============================================================

def apply_correction(network, path, current_scenario):
    """
    Simule le réacheminement d'un flux de 20 Mbps.
    Le trafic est retiré de R2-R4 quand ce lien existe, puis
    ajouté sur les liens du chemin alternatif.
    """
    FLOW = 20

    if current_scenario == "Réseau normal":
        return False

    # Retirer le flux de la liaison concernée lorsqu'elle existe.
    if network.has_edge("R2", "R4"):
        old_link = network["R2"]["R4"]
        old_link["traffic"] = max(0, old_link["traffic"] - FLOW)

    # Ajouter le flux sur le chemin choisi.
    for index in range(len(path) - 1):
        u = path[index]
        v = path[index + 1]
        network[u][v]["traffic"] += FLOW

    return True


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
        utilization = data["traffic"] / data["capacity"] * 100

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
            improvement = path_valid

        if scenario == "Réseau normal" and not test_rollback:
            success = path_valid
        else:
            success = (
                path_valid
                and avoids_affected_link
                and improvement
                and not test_rollback
            )

        # Résultat final et restauration éventuelle.
        if success:
            if scenario == "Réseau normal":
                st.success(
                    "RÉSEAU NORMAL : aucune correction nécessaire. "
                    "Les performances sont conservées."
                )
            else:
                st.success(
                    "CORRECTION VALIDÉE : le chemin alternatif respecte "
                    "les critères de performance."
                )

            enregistrer_evenement(
                "Vérification",
                "Correction validée"
            )

            st.subheader("6. Réseau après correction")
            display_network(corrected_network, "Réseau après correction")

        else:
            st.error("CORRECTION NON VALIDÉE.")
            enregistrer_evenement(
                "Vérification",
                "Correction non validée"
            )

            st.warning("Activation du rollback automatique.")

            corrected_network = deepcopy(backup_network)

            enregistrer_evenement(
                "Rollback",
                "État initial restauré"
            )

            st.success(
                "Rollback effectué : état initial restauré."
            )

            st.subheader("6. Réseau après rollback")
            display_network(corrected_network, "Réseau restauré")

            # Vérification numérique de la restauration.
            restored_path = initial_path
            restored_metrics = calculate_metrics(
                corrected_network,
                restored_path
            )

            if before is not None and restored_metrics is not None:
                restored_ok = all(
                    abs(restored_metrics[key] - before[key]) < 1e-9
                    for key in ["latency", "bandwidth", "packet_loss"]
                )

                if restored_ok:
                    st.success(
                        "Vérification du rollback réussie : "
                        "les métriques initiales ont été restaurées."
                    )
                else:
                    st.warning(
                        "Les métriques restaurées diffèrent des métriques initiales."
                    )

# ============================================================
# HISTORIQUE
# ============================================================

st.subheader("7. Historique des actions de l'agent")

if st.session_state.historique:
    st.dataframe(
        st.session_state.historique,
        use_container_width=True
    )

    if st.button("Effacer l'historique"):
        st.session_state.historique = []
        st.rerun()
else:
    st.info("Aucune action enregistrée pour le moment.")
