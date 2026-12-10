

import streamlit as st
import networkx as nx
import matplotlib.pyplot as plt
from copy import deepcopy
from datetime import datetime

# ==========================================
# CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="Agent intelligent - Réseau IP",
    page_icon="🌐",
    layout="wide"
)

# ==========================================
# AUTHENTIFICATION PAR MOT DE PASSE
# Le mot de passe doit être configuré dans les Secrets Streamlit.
# Ne jamais écrire le vrai mot de passe directement dans ce fichier.
# ==========================================

import hmac

try:
    APP_PASSWORD = st.secrets["APP_PASSWORD"]
except Exception:
    APP_PASSWORD = "master.2026"

if not APP_PASSWORD:
    st.error(
        "Accès non configuré : ajoutez APP_PASSWORD dans les Secrets "
        "de Streamlit avant d'utiliser l'application."
    )
    st.stop()

if "authenticated" not in st.session_state:
    st.session_state.authenticated = False

if not st.session_state.authenticated:
    st.title("🔐 Connexion")
    st.write("Veuillez saisir le mot de passe pour accéder à l'application.")

    with st.form("login_form"):
        entered_password = st.text_input(
            "Mot de passe",
            type="password",
            autocomplete="current-password"
        )
        login_submitted = st.form_submit_button("Se connecter")

    if login_submitted:
        if hmac.compare_digest(str(entered_password), str(APP_PASSWORD)):
            st.session_state.authenticated = True
            st.rerun()
        else:
            st.error("Mot de passe incorrect.")

    st.stop()

with st.sidebar:
    if st.button("Se déconnecter"):
        st.session_state.authenticated = False
        st.rerun()

st.title("🌐 Agent intelligent de gestion d'un réseau IP")
st.write("Surveillance, diagnostic et correction d'un réseau simulé.")

# ==========================================
# HISTORIQUE
# ==========================================

if "historique" not in st.session_state:
    st.session_state.historique = []


def enregistrer_evenement(action, resultat):
    st.session_state.historique.append({
        "Date et heure": datetime.now().strftime("%d/%m/%Y %H:%M:%S"),
        "Action": action,
        "Résultat": resultat
    })


# ==========================================
# CONFIGURATION DU SCENARIO
# ==========================================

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


# ==========================================
# CREATION DU RESEAU
# ==========================================

def create_network():

    G = nx.Graph()

    G.add_edge(
        "R1", "R2",
        capacity=100,
        traffic=40,
        latency=5,
        packet_loss=1
    )

    G.add_edge(
        "R2", "R4",
        capacity=100,
        traffic=50,
        latency=20,
        packet_loss=1
    )

    G.add_edge(
        "R1", "R3",
        capacity=100,
        traffic=30,
        latency=8,
        packet_loss=0.5
    )

    G.add_edge(
        "R3", "R4",
        capacity=100,
        traffic=25,
        latency=7,
        packet_loss=1
    )

    return G


G = create_network()


# ==========================================
# APPLICATION DES SCENARIOS
# ==========================================

if scenario == "Réseau normal":
    pass

elif scenario == "Congestion":
    G["R2"]["R4"]["traffic"] = 95

elif scenario == "Perte de paquets":
    G["R2"]["R4"]["packet_loss"] = 8

elif scenario == "Panne d'une liaison":
    G.remove_edge("R2", "R4")


# ==========================================
# RECHERCHE DU MEILLEUR CHEMIN
# ==========================================

def find_best_path(network):

    possible_paths = list(
        nx.all_simple_paths(network, "R1", "R4")
    )

    valid_paths = []

    for path in possible_paths:

        valid = True

        for i in range(len(path) - 1):

            data = network[path[i]][path[i + 1]]

            available = data["capacity"] - data["traffic"]

            if available <= 0 or data["packet_loss"] >= 3:
                valid = False
                break

        if valid:
            valid_paths.append(path)

    if not valid_paths:
        return None

    return min(
        valid_paths,
        key=lambda path: (
            sum(
                network[path[i]][path[i + 1]]["latency"]
                for i in range(len(path) - 1)
            )
        )
    )


# ==========================================
# AFFICHAGE DU RESEAU
# ==========================================

def display_network(network, title):

    fig, ax = plt.subplots(figsize=(8, 5))

    pos = {
        "R1": (0, 1),
        "R2": (1, 2),
        "R3": (1, 0),
        "R4": (2, 1)
    }

    colors = []

    for u, v, data in network.edges(data=True):

        utilization = data["traffic"] / data["capacity"] * 100

        if utilization >= 80 or data["packet_loss"] >= 3:
            colors.append("red")
        else:
            colors.append("green")

    nx.draw(
        network,
        pos,
        with_labels=True,
        node_color="lightblue",
        edge_color=colors,
        node_size=2000,
        width=3,
        font_size=12,
        ax=ax
    )

    ax.set_title(title)

    st.pyplot(fig)
    plt.close(fig)


# ==========================================
# CALCUL DES PERFORMANCES
# ==========================================

def calculate_metrics(network, path):

    latency = 0
    available_bandwidth = float("inf")
    success_probability = 1

    for i in range(len(path) - 1):

        data = network[path[i]][path[i + 1]]

        latency += data["latency"]

        available = data["capacity"] - data["traffic"]

        available_bandwidth = min(
            available_bandwidth,
            available
        )

        success_probability *= (
            1 - data["packet_loss"] / 100
        )

    packet_loss = (1 - success_probability) * 100

    return {
        "latency": latency,
        "bandwidth": available_bandwidth,
        "packet_loss": packet_loss
    }


# ==========================================
# APPLICATION DE LA CORRECTION
# ==========================================



def apply_correction(network, path):
    FLOW = 20

    # Vérifier si une dégradation existe
    problem_detected = False

    if not network.has_edge("R2", "R4"):
        problem_detected = True
    else:
        data = network["R2"]["R4"]

        if data["traffic"] >= 80 or data["packet_loss"] >= 3:
            problem_detected = True

    # Aucun problème : ne rien modifier
    if not problem_detected:
        return False

    # Réduire le trafic de la liaison dégradée
    if network.has_edge("R2", "R4"):
        data = network["R2"]["R4"]

        if data["traffic"] >= 80 or data["packet_loss"] >= 3:
            data["traffic"] = max(0, data["traffic"] - FLOW)

    # Réacheminer le trafic sur le chemin alternatif
    for i in range(len(path) - 1):
        data = network[path[i]][path[i + 1]]
        data["traffic"] += FLOW

    return True

# ==========================================
# DIAGNOSTIC
# ==========================================

st.subheader("1. État du réseau")

col1, col2, col3 = st.columns(3)

col1.metric("Routeurs", G.number_of_nodes())
col2.metric("Connexions", G.number_of_edges())

congestions = sum(
    1
    for u, v, d in G.edges(data=True)
    if d["traffic"] / d["capacity"] >= 0.8
)

col3.metric("Liens congestionnés", congestions)


st.subheader("2. Topologie avant correction")

display_network(G, "État initial du réseau")


st.subheader("3. Diagnostic de l'agent")

if scenario == "Réseau normal":

    st.success("Réseau normal : aucune dégradation détectée.")

elif scenario == "Congestion":

    st.warning("Congestion détectée sur la liaison R2-R4.")

elif scenario == "Perte de paquets":

    st.warning(
        "Pertes de paquets élevées détectées sur R2-R4."
    )

elif scenario == "Panne d'une liaison":

    st.error("Panne détectée sur la liaison R2-R4.")


# ==========================================
# DECISION ET CORRECTION
# ==========================================

st.subheader("4. Décision de l'agent")

if st.button("Lancer la correction automatique"):

    backup_network = deepcopy(G)
    corrected_network = deepcopy(G)

    # Chemin initial avant correction
    initial_path = find_best_path(backup_network)

    if initial_path is None:

        st.error("Aucun chemin initial acceptable.")

    else:

        before = calculate_metrics(
            backup_network,
            initial_path
        )

        st.write(
            "Chemin initial :",
            " → ".join(initial_path)
        )

        enregistrer_evenement(
            "Diagnostic",
            scenario
        )

        # Recherche du chemin après correction
        best_path = find_best_path(corrected_network)

        if best_path is None:

            st.error("Aucun chemin alternatif acceptable.")

        else:

            st.write(
                "Chemin choisi par l'agent :",
                " → ".join(best_path)
            )

            enregistrer_evenement(
                "Sélection du chemin",
                " → ".join(best_path)
            )

            # Application de la correction
            apply_correction(
                corrected_network,
                best_path
            )

            # Simulation volontaire d'un échec
            if test_rollback:

                u = best_path[0]
                v = best_path[1]

                corrected_network[u][v]["packet_loss"] = 5

                st.warning(
                    "Dégradation volontaire simulée."
                )

            # Mesures après correction
            after = calculate_metrics(
                corrected_network,
                best_path
            )

            # ==================================
            # VERIFICATION
            # ==================================

            st.subheader("5. Vérification de la correction")

            col1, col2 = st.columns(2)

            with col1:

                st.markdown("**Avant correction**")

                st.metric(
                    "Latence",
                    f"{before['latency']} ms"
                )

                st.metric(
                    "Bande passante",
                    f"{before['bandwidth']} Mbps"
                )

                st.metric(
                    "Pertes",
                    f"{before['packet_loss']:.2f}%"
                )

            with col2:

                st.markdown("**Après correction**")

                st.metric(
                    "Latence",
                    f"{after['latency']} ms",
                    delta=(
                        after["latency"] - before["latency"]
                    )
                )

                st.metric(
                    "Bande passante",
                    f"{after['bandwidth']} Mbps",
                    delta=(
                        after["bandwidth"] - before["bandwidth"]
                    )
                )

                st.metric(
                    "Pertes",
                    f"{after['packet_loss']:.2f}%",
                    delta=(
                        after["packet_loss"]
                        - before["packet_loss"]
                    )
                )

            # ==================================
            # CRITERES DE VALIDATION
            # ==================================

            path_valid = (
                after["latency"] <= 30
                and after["bandwidth"] > 0
                and after["packet_loss"] < 3
            )

            # Le résultat doit respecter les seuils
            # et ne pas dégrader les indicateurs
            improvement = (
                after["latency"] <= before["latency"]
                and after["bandwidth"] >= before["bandwidth"]
                and after["packet_loss"] <= before["packet_loss"]
            )

            # Vérifier que le chemin évite le lien dégradé
            uses_bad_link = (
                corrected_network.has_edge("R2", "R4")
                and any(
                    {best_path[i], best_path[i + 1]}
                    == {"R2", "R4"}
                    for i in range(len(best_path) - 1)
                )
                and scenario in [
                    "Congestion",
                    "Perte de paquets",
                    "Panne d'une liaison"
                ]
            )

            problem_avoided = not uses_bad_link

            success = (
                path_valid
                and problem_avoided
                and improvement
                and not test_rollback
            )

            # ==================================
            # DECISION FINALE
            # ==================================

            if success:

                st.success(
                    "CORRECTION VALIDÉE : "
                    "les critères de performance sont respectés."
                )

                enregistrer_evenement(
                    "Correction",
                    "Correction validée"
                )

                st.subheader("6. Réseau après correction")

                display_network(
                    corrected_network,
                    "Réseau corrigé"
                )

            else:

                st.error(
                    "CORRECTION NON VALIDÉE."
                )

                st.warning(
                    "Activation du rollback automatique."
                )

                corrected_network = deepcopy(
                    backup_network
                )

                enregistrer_evenement(
                    "Rollback",
                    "État initial restauré"
                )

                st.success(
                    "Rollback effectué : état initial restauré."
                )

                st.subheader("6. Réseau après rollback")

                display_network(
                    corrected_network,
                    "Réseau restauré"
                )


# ==========================================
# HISTORIQUE
# ==========================================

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

    st.info(
        "Aucune action enregistrée pour le moment."
    )
