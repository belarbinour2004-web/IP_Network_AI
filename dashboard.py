
import streamlit as st
import networkx as nx
import matplotlib.pyplot as plt
import hmac
from copy import deepcopy
from datetime import datetime

# ============================================================
# CONFIGURATION GENERALE
# ============================================================
st.set_page_config(
    page_title="IP Network AI",
    page_icon="🌐",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ============================================================
# STYLE : THEME BLEU FONCE ET TURQUOISE
# ============================================================
st.markdown("""
<style>
:root {
    --bg: #070b18;
    --panel: #0d1626;
    --panel2: #101d30;
    --line: #1c3042;
    --text: #e7eef7;
    --muted: #8b9bb0;
    --teal: #27c7b5;
    --green: #20b98c;
    --amber: #f4b942;
    --red: #ef6675;
    --blue: #8295ff;
}
.stApp { background: var(--bg); color: var(--text); }
[data-testid="stHeader"] { background: rgba(7,11,24,.92); }
[data-testid="stSidebar"] {
    background: #0a1120;
    border-right: 1px solid #1a2a3d;
}
[data-testid="stSidebar"] * { color: #d8e3f0; }
.block-container {
    padding-top: 1.35rem;
    padding-bottom: 2.5rem;
    max-width: 1500px;
}
h1, h2, h3 {
    color: #edf4fb !important;
    letter-spacing: -.02em;
}
p, label, span { color: inherit; }
.small-muted { color: #8b9bb0; font-size: .82rem; }
.topbar {
    background: linear-gradient(100deg, #101d30, #0b1525);
    border: 1px solid #1c3042;
    border-radius: 14px;
    padding: 15px 20px;
    margin-bottom: 20px;
}
.topbar-title {
    font-size: 1.12rem;
    font-weight: 700;
    color: #eaf2fb;
}
.topbar-sub {
    color: #45d4c0;
    font-size: .82rem;
    margin-top: 3px;
}
.section-kicker {
    color: #71859e;
    text-transform: uppercase;
    letter-spacing: .14em;
    font-size: .68rem;
    font-weight: 700;
}
.panel {
    background: linear-gradient(145deg, #101b2c, #0c1524);
    border: 1px solid #1b2d40;
    border-radius: 15px;
    padding: 17px 19px;
    margin-bottom: 14px;
}
.metric-card {
    background: linear-gradient(145deg, #101d30, #0c1524);
    border: 1px solid #203248;
    border-radius: 13px;
    padding: 15px 16px;
    min-height: 108px;
}
.metric-label {
    color: #91a2b7;
    font-size: .75rem;
    text-transform: uppercase;
    letter-spacing: .08em;
}
.metric-value {
    color: #36d1bd;
    font-size: 1.7rem;
    font-weight: 800;
    margin-top: 6px;
}
.metric-note {
    color: #71849a;
    font-size: .72rem;
    margin-top: 3px;
}
.chat-agent {
    background: #0e1a2a;
    border: 1px solid #1e3448;
    border-radius: 14px;
    padding: 16px 18px;
    margin: 8px 0 14px;
}
.chat-user {
    background: linear-gradient(100deg, #118e88, #147f91);
    border-radius: 14px 14px 3px 14px;
    padding: 12px 16px;
    color: white;
    margin: 10px 0 16px 18%;
}
.status-pill {
    display: inline-block;
    border-radius: 30px;
    padding: 4px 10px;
    background: #103a39;
    color: #52dfc8;
    font-size: .75rem;
    font-weight: 700;
}
div.stButton > button {
    background: linear-gradient(100deg, #16a995, #20b9a8);
    color: #04151a;
    border: 0;
    border-radius: 9px;
    font-weight: 750;
    min-height: 2.55rem;
}
div.stButton > button:hover {
    background: #46d7c5;
    color: #06151a;
    border: 0;
}
div[data-testid="stMetric"] {
    background: #101b2c;
    border: 1px solid #203248;
    padding: 12px 14px;
    border-radius: 12px;
}
div[data-testid="stMetricLabel"] { color: #91a2b7; }
div[data-testid="stMetricValue"] { color: #35cfbb; }
hr { border-color: #1c3042; }
[data-testid="stDataFrame"] {
    border: 1px solid #1c3042;
    border-radius: 10px;
}
</style>
""", unsafe_allow_html=True)

# ============================================================
# AUTHENTIFICATION
# ============================================================
try:
    APP_PASSWORD = st.secrets["APP_PASSWORD"]
except Exception:
    APP_PASSWORD = "master.2026"

if "authenticated" not in st.session_state:
    st.session_state.authenticated = False

if not st.session_state.authenticated:
    st.markdown(
        "<div class='section-kicker'>IP NETWORK OPERATIONS</div>",
        unsafe_allow_html=True
    )
    st.title("🔐 Accès à l'espace réseau")
    st.markdown(
        "Connectez-vous pour accéder au tableau de bord de supervision."
    )

    with st.form("login_form"):
        entered_password = st.text_input(
            "Mot de passe",
            type="password"
        )
        submitted = st.form_submit_button(
            "Se connecter",
            use_container_width=True
        )

    if submitted:
        if hmac.compare_digest(
            str(entered_password),
            str(APP_PASSWORD)
        ):
            st.session_state.authenticated = True
            st.rerun()
        else:
            st.error("Mot de passe incorrect.")

    st.stop()

# ============================================================
# DONNEES ET FONCTIONS DU RESEAU
# ============================================================
def create_network():
    graph = nx.Graph()

    graph.add_edge(
        "R1", "R2",
        capacity=100, traffic=40,
        latency=5, packet_loss=1
    )

    graph.add_edge(
        "R2", "R4",
        capacity=100, traffic=50,
        latency=20, packet_loss=1
    )

    graph.add_edge(
        "R1", "R3",
        capacity=100, traffic=30,
        latency=8, packet_loss=0.5
    )

    graph.add_edge(
        "R3", "R4",
        capacity=100, traffic=25,
        latency=7, packet_loss=1
    )

    return graph


def find_best_path(network, exclude_degraded=True):
    if not network.has_node("R1") or not network.has_node("R4"):
        return None

    candidates = []

    for path in nx.all_simple_paths(network, "R1", "R4"):
        valid = True

        for i in range(len(path) - 1):
            data = network[path[i]][path[i + 1]]

            available = data["capacity"] - data["traffic"]
            utilization = data["traffic"] / data["capacity"] * 100

            if available <= 0 or data["packet_loss"] >= 3:
                valid = False

            if exclude_degraded and (
                utilization >= 80 or data["packet_loss"] >= 3
            ):
                valid = False

        if valid:
            candidates.append(path)

    if not candidates:
        return None

    return min(
        candidates,
        key=lambda path: (
            sum(
                network[path[i]][path[i + 1]]["latency"]
                for i in range(len(path) - 1)
            ),
            sum(
                network[path[i]][path[i + 1]]["traffic"]
                for i in range(len(path) - 1)
            )
        )
    )


def calculate_metrics(network, path):
    latency = 0
    available_bandwidth = float("inf")
    success_probability = 1.0

    for i in range(len(path) - 1):
        data = network[path[i]][path[i + 1]]

        latency += data["latency"]

        available_bandwidth = min(
            available_bandwidth,
            data["capacity"] - data["traffic"]
        )

        success_probability *= (
            1 - data["packet_loss"] / 100
        )

    return {
        "latency": latency,
        "bandwidth": max(0, available_bandwidth),
        "packet_loss": (1 - success_probability) * 100,
    }


def display_network(network, title):
    fig, ax = plt.subplots(figsize=(8, 3.8))

    fig.patch.set_facecolor("#0d1626")
    ax.set_facecolor("#0d1626")

    positions = {
        "R1": (0, 1),
        "R2": (1, 2),
        "R3": (1, 0),
        "R4": (2, 1)
    }

    edge_colors = []
    edge_widths = []

    for u, v, data in network.edges(data=True):
        utilization = data["traffic"] / data["capacity"] * 100
        degraded = (
            utilization >= 80 or data["packet_loss"] >= 3
        )

        edge_colors.append(
            "#ef6675" if degraded else "#27c7b5"
        )
        edge_widths.append(
            3.5 if degraded else 2.7
        )

    nx.draw_networkx_nodes(
        network,
        positions,
        node_color="#163b55",
        edgecolors="#35d4c2",
        linewidths=2,
        node_size=1700,
        ax=ax
    )

    nx.draw_networkx_labels(
        network,
        positions,
        font_color="#f0f6fc",
        font_size=12,
        font_weight="bold",
        ax=ax
    )

    nx.draw_networkx_edges(
        network,
        positions,
        edge_color=edge_colors,
        width=edge_widths,
        ax=ax
    )

    edge_labels = {
        (u, v): (
            f'{d["traffic"]}/{d["capacity"]} Mbps\n'
            f'{d["latency"]} ms'
        )
        for u, v, d in network.edges(data=True)
    }

    nx.draw_networkx_edge_labels(
        network,
        positions,
        edge_labels=edge_labels,
        font_color="#b7c8d9",
        font_size=8,
        ax=ax,
        bbox={"alpha": 0.0, "color": "#0d1626"}
    )

    ax.set_title(
        title,
        color="#eaf2fb",
        fontsize=12,
        pad=12
    )

    ax.axis("off")
    fig.tight_layout()

    st.pyplot(fig, use_container_width=True)
    plt.close(fig)


def record_event(action, result):
    st.session_state.history.append({
        "Date et heure": datetime.now().strftime(
            "%d/%m/%Y %H:%M:%S"
        ),
        "Action": action,
        "Résultat": result,
    })


# ============================================================
# ETAT PERSISTANT
# ============================================================
if "history" not in st.session_state:
    st.session_state.history = []

if "last_result" not in st.session_state:
    st.session_state.last_result = None

if "selected_page" not in st.session_state:
    st.session_state.selected_page = "Vue d'ensemble"

# ============================================================
# BARRE LATERALE ET NAVIGATION
# ============================================================
with st.sidebar:
    st.markdown("### 🟢 IP Operations")
    st.caption("Network Intelligence Command")
    st.divider()

    page = st.radio(
        "NAVIGATION",
        [
            "Vue d'ensemble",
            "AI Chat",
            "Incidents",
            "Infrastructure",
            "Historique"
        ],
        label_visibility="visible",
    )

    st.divider()
    st.markdown("#### Configuration du réseau")

    scenario = st.selectbox(
        "Scénario de simulation",
        [
            "Réseau normal",
            "Congestion",
            "Perte de paquets",
            "Panne d'une liaison"
        ],
    )

    test_rollback = st.checkbox(
        "Tester le rollback (simuler un échec)"
    )

    st.divider()

    if st.button(
        "↻ Réinitialiser la simulation",
        use_container_width=True
    ):
        st.session_state.last_result = None
        st.rerun()

    if st.button(
        "Se déconnecter",
        use_container_width=True
    ):
        st.session_state.authenticated = False
        st.rerun()

    st.caption("Prototype académique · Réseau simulé")

# ============================================================
# PREPARATION DU SCENARIO
# ============================================================
G = create_network()

if scenario == "Congestion":
    G["R2"]["R4"]["traffic"] = 95

elif scenario == "Perte de paquets":
    G["R2"]["R4"]["packet_loss"] = 8

elif scenario == "Panne d'une liaison":
    G.remove_edge("R2", "R4")


congested_links = sum(
    1 for _, _, d in G.edges(data=True)
    if d["traffic"] / d["capacity"] >= 0.8
)

degraded_links = sum(
    1 for _, _, d in G.edges(data=True)
    if (
        d["traffic"] / d["capacity"] >= 0.8
        or d["packet_loss"] >= 3
    )
)

health = max(
    0,
    100 - degraded_links * 28
    - (10 if scenario == "Panne d'une liaison" else 0)
)

status_text = (
    "Tous les systèmes surveillés"
    if scenario == "Réseau normal"
    else "Dégradation détectée"
)

# ============================================================
# EN-TETE
# ============================================================
st.markdown(
    f"""
    <div class="topbar">
        <div class="topbar-title">
            Touchless IP Operations
            <span style="color:#37d2bd"> • </span>
            <span style="color:#41d4c1;font-size:.85rem">
                {status_text}
            </span>
        </div>
        <div class="topbar-sub">
            Agent intelligent · Supervision, diagnostic et
            auto-correction du réseau IP
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

# ============================================================
# VUE D'ENSEMBLE
# ============================================================
if page == "Vue d'ensemble":

    st.markdown(
        "<div class='section-kicker'>Network operations center</div>",
        unsafe_allow_html=True
    )

    st.title("Tableau de bord réseau")

    st.caption(
        "Vue en temps réel de l'infrastructure simulée "
        "et des performances du réseau."
    )

    m1, m2, m3, m4 = st.columns(4)

    cards = [
        (m1, "ROUTEURS ACTIFS", str(G.number_of_nodes()),
         "Infrastructure simulée"),
        (m2, "CONNEXIONS", str(G.number_of_edges()),
         "Liaisons disponibles"),
        (m3, "LIENS CONGESTIONNÉS", str(congested_links),
         "Utilisation ≥ 80 %"),
        (m4, "SANTÉ DU RÉSEAU", f"{health}%",
         "Indice indicatif de simulation"),
    ]

    for col, label, value, note in cards:
        with col:
            st.markdown(
                f"""
                <div class='metric-card'>
                    <div class='metric-label'>{label}</div>
                    <div class='metric-value'>{value}</div>
                    <div class='metric-note'>{note}</div>
                </div>
                """,
                unsafe_allow_html=True
            )

    st.write("")

    left, right = st.columns([1.25, 1])

    with left:
        st.markdown(
            """
            <div class='panel'>
                <div class='section-kicker'>Infrastructure map</div>
                <h3>Topologie du réseau</h3>
            """,
            unsafe_allow_html=True
        )

        display_network(G, "État actuel des liaisons")
        st.markdown("</div>", unsafe_allow_html=True)

    with right:
        st.markdown(
            """
            <div class='panel'>
                <div class='section-kicker'>Agent status</div>
                <h3>État de supervision</h3>
            """,
            unsafe_allow_html=True
        )

        st.metric("Indice de santé", f"{health}/100")
        st.progress(health / 100)

        if scenario == "Réseau normal":
            st.success(
                "Réseau normal : aucune dégradation détectée."
            )

        elif scenario == "Congestion":
            st.warning(
                "Congestion détectée sur la liaison R2–R4."
            )

        elif scenario == "Perte de paquets":
            st.warning(
                "Pertes de paquets élevées sur la liaison R2–R4."
            )

        else:
            st.error(
                "Panne détectée sur la liaison R2–R4."
            )

        st.caption(
            "Les indicateurs sont calculés à partir "
            "du scénario sélectionné."
        )

        st.markdown("</div>", unsafe_allow_html=True)

    # --------------------------------------------------------
    # ASSISTANT INTELLIGENT
    # --------------------------------------------------------
    st.markdown("### Assistant intelligent")

    st.markdown(
        """
        <div class='chat-agent'>
            <b style='color:#42d2c1'>AI OPS AGENT</b><br>
            Bonjour. Je surveille votre réseau simulé.
            Sélectionnez un scénario dans le menu latéral,
            puis lancez le diagnostic et la correction
            pour observer la réaction de l'agent.
        </div>
        """,
        unsafe_allow_html=True
    )

    prompt = st.text_input(
        "Poser une question à l'agent",
        placeholder="Ex. : Quel est l'état de la liaison R2-R4 ?"
    )

    if st.button("Analyser la demande"):
        if prompt.strip():
            st.info(
                "Analyse basée sur le scénario actif : "
                + scenario
                + ". Consultez la section AI Chat "
                "pour le diagnostic détaillé."
            )
        else:
            st.warning("Saisissez d'abord une question.")

    # --------------------------------------------------------
    # DECISION ET AUTO-CORRECTION
    # --------------------------------------------------------
    st.markdown("### Décision et auto-correction")

    st.write(
        "L'agent compare les chemins, choisit une route "
        "acceptable et vérifie les seuils de performance."
    )

    if st.button(
        "⚡ Lancer la correction automatique",
        use_container_width=True
    ):

        # CAS 1 : RESEAU NORMAL
        if scenario == "Réseau normal":

            st.session_state.last_result = None

            st.success(
                "Le réseau fonctionne normalement. "
                "Aucune correction nécessaire."
            )

            record_event(
                "Diagnostic",
                "Réseau normal : aucune correction nécessaire."
            )

        # CAS 2 : UN INCIDENT EST DETECTE
        else:

            backup = deepcopy(G)

            # Mesures initiales
            initial_path = (
                ["R1", "R2", "R4"]
                if G.has_edge("R1", "R2")
                and G.has_edge("R2", "R4")
                else None
            )

            before = (
                calculate_metrics(G, initial_path)
                if initial_path
                else None
            )

            corrected = deepcopy(G)

            # Recherche du meilleur chemin
            best_path = find_best_path(
                corrected,
                exclude_degraded=True
            )

            if best_path is None:

                st.error(
                    "Aucun chemin alternatif acceptable n'a été trouvé."
                )

                st.session_state.last_result = {
                    "success": False,
                    "scenario": scenario,
                    "before": before,
                    "after": None,
                    "path": None,
                    "rollback": False,
                    "message": "Aucun chemin acceptable.",
                }

                record_event(
                    "Diagnostic",
                    "Aucun chemin acceptable"
                )

            else:

                # Réduire la charge du lien dégradé
                if corrected.has_edge("R2", "R4"):

                    link = corrected["R2"]["R4"]

                    if (
                        link["traffic"] >= 80
                        or link["packet_loss"] >= 3
                    ):
                        link["traffic"] = max(
                            0,
                            link["traffic"] - 20
                        )

                # Réacheminer le trafic sur le nouveau chemin
                for i in range(len(best_path) - 1):

                    corrected[
                        best_path[i]
                    ][
                        best_path[i + 1]
                    ]["traffic"] += 20

                # Simulation d'un échec pour tester le rollback
                if test_rollback:

                    corrected[
                        best_path[0]
                    ][
                        best_path[1]
                    ]["packet_loss"] = 5

                # Calcul des nouvelles performances
                after = calculate_metrics(
                    corrected,
                    best_path
                )

                # Vérification des critères
                path_valid = (
                    after["latency"] <= 30
                    and after["bandwidth"] > 0
                    and after["packet_loss"] < 3
                )

                improvement = (
                    True if before is None else (
                        after["latency"] <= before["latency"]
                        and after["bandwidth"] >= before["bandwidth"]
                        and after["packet_loss"] <= before["packet_loss"]
                    )
                )

                success = (
                    path_valid
                    and improvement
                    and not test_rollback
                )

                # CORRECTION VALIDEE
                if success:

                    message = (
                        "Correction validée : les critères "
                        "de performance sont respectés."
                    )

                    record_event(
                        "Correction",
                        "Correction validée"
                    )

                    st.session_state.last_result = {
                        "success": True,
                        "scenario": scenario,
                        "before": before,
                        "after": after,
                        "path": best_path,
                        "network": corrected,
                        "rollback": False,
                        "message": message,
                    }

                # ECHEC : ROLLBACK
                else:

                    message = (
                        "Correction non validée : "
                        "rollback automatique effectué."
                    )

                    record_event(
                        "Rollback",
                        "État initial restauré"
                    )

                    st.session_state.last_result = {
                        "success": False,
                        "scenario": scenario,
                        "before": before,
                        "after": None,
                        "path": best_path,
                        "network": backup,
                        "rollback": True,
                        "message": message,
                    }

            st.rerun()

    # --------------------------------------------------------
    # AFFICHAGE DU RESULTAT
    # --------------------------------------------------------
    result = st.session_state.last_result

    if result and result.get("scenario") == scenario:

        st.markdown("#### Résultat de la dernière décision")

        if result["success"]:
            st.success(result["message"])

        elif result["rollback"]:
            st.error(result["message"])

        else:
            st.warning(result["message"])

        if result.get("path"):
            st.write(
                "Chemin retenu par l'agent :",
                " → ".join(result["path"])
            )

        if result.get("before") and result.get("after"):

            before = result["before"]
            after = result["after"]

            b1, b2, b3 = st.columns(3)

            b1.metric(
                "Latence",
                f"{after['latency']} ms",
                f"{after['latency'] - before['latency']} ms"
            )

            b2.metric(
                "Bande passante disponible",
                f"{after['bandwidth']} Mbps",
                f"{after['bandwidth'] - before['bandwidth']} Mbps"
            )

            b3.metric(
                "Pertes de paquets",
                f"{after['packet_loss']:.2f}%",
                f"{after['packet_loss'] - before['packet_loss']:.2f}%"
            )

        if result.get("network") is not None:

            display_network(
                result["network"],
                "Réseau après décision de l'agent"
            )

# ============================================================
# AI CHAT
# ============================================================
elif page == "AI Chat":

    st.markdown(
        "<div class='section-kicker'>Conversational network assistant</div>",
        unsafe_allow_html=True
    )

    st.title("AI Chat — Assistant réseau")

    st.markdown(
        f"""
        <div class='chat-agent'>
            <b style='color:#42d2c1'>AI OPS AGENT</b><br>
            Diagnostic du scénario actif : <b>{scenario}</b>.<br>
            Routeurs : {G.number_of_nodes()} ·
            Connexions : {G.number_of_edges()} ·
            Liens dégradés : {degraded_links}.
        </div>
        """,
        unsafe_allow_html=True
    )

    question = st.text_input(
        "Votre question",
        placeholder="Ex. : Pourquoi la liaison R2-R4 est-elle dégradée ?"
    )

    if st.button("Envoyer"):

        if question.strip():

            st.markdown(
                f"<div class='chat-user'>{question}</div>",
                unsafe_allow_html=True
            )

            if scenario == "Réseau normal":

                answer = (
                    "Le scénario est normal. "
                    "Aucune anomalie n'est injectée dans la simulation."
                )

            elif scenario == "Congestion":

                answer = (
                    "La liaison R2-R4 utilise 95 % de sa capacité. "
                    "L'agent peut rechercher un chemin alternatif."
                )

            elif scenario == "Perte de paquets":

                answer = (
                    "La perte de paquets de R2-R4 est fixée à 8 %, "
                    "au-dessus du seuil de 3 %."
                )

            else:

                answer = (
                    "La liaison R2-R4 est retirée de la topologie. "
                    "L'agent doit chercher un autre chemin."
                )

            st.markdown(
                f"""
                <div class='chat-agent'>
                    <b style='color:#42d2c1'>AI OPS AGENT</b><br>
                    {answer}
                </div>
                """,
                unsafe_allow_html=True
            )

        else:
            st.warning("Saisissez une question.")

# ============================================================
# INCIDENTS
# ============================================================
elif page == "Incidents":

    st.markdown(
        "<div class='section-kicker'>Incident management</div>",
        unsafe_allow_html=True
    )

    st.title("Incidents actifs")

    if scenario == "Réseau normal":

        st.success(
            "Aucun incident actif dans le scénario courant."
        )

    else:

        incident_name = {
            "Congestion": "Congestion sur R2–R4",
            "Perte de paquets": "Pertes de paquets sur R2–R4",
            "Panne d'une liaison": "Indisponibilité de R2–R4",
        }[scenario]

        st.warning(incident_name)

        st.write(
            "Sévérité :",
            "Élevée"
            if scenario == "Panne d'une liaison"
            else "Moyenne"
        )

        st.write(
            "État :",
            "Détecté — en attente de correction"
        )

        st.write(
            "Action recommandée : lancer la correction "
            "automatique depuis Vue d'ensemble."
        )

    st.markdown("### Détails des liaisons")

    rows = []

    for u, v, d in G.edges(data=True):

        utilization = (
            d["traffic"] / d["capacity"] * 100
        )

        rows.append({
            "Liaison": f"{u}–{v}",
            "Trafic (Mbps)": d["traffic"],
            "Capacité (Mbps)": d["capacity"],
            "Utilisation (%)": round(utilization, 1),
            "Latence (ms)": d["latency"],
            "Pertes (%)": d["packet_loss"],
            "État": (
                "Dégradé"
                if utilization >= 80 or d["packet_loss"] >= 3
                else "Normal"
            ),
        })

    st.dataframe(
        rows,
        use_container_width=True,
        hide_index=True
    )

# ============================================================
# INFRASTRUCTURE
# ============================================================
elif page == "Infrastructure":

    st.markdown(
        "<div class='section-kicker'>Network infrastructure</div>",
        unsafe_allow_html=True
    )

    st.title("Infrastructure réseau")

    display_network(G, "Topologie actuelle")

    st.markdown("### Paramètres des liaisons")

    rows = []

    for u, v, d in G.edges(data=True):

        rows.append({
            "Routeur source": u,
            "Routeur destination": v,
            "Capacité (Mbps)": d["capacity"],
            "Trafic (Mbps)": d["traffic"],
            "Latence (ms)": d["latency"],
            "Pertes (%)": d["packet_loss"],
        })

    st.dataframe(
        rows,
        use_container_width=True,
        hide_index=True
    )

# ============================================================
# HISTORIQUE
# ============================================================
elif page == "Historique":

    st.markdown(
        "<div class='section-kicker'>Agent activity log</div>",
        unsafe_allow_html=True
    )

    st.title("Historique des actions")

    if st.session_state.history:

        st.dataframe(
            st.session_state.history,
            use_container_width=True,
            hide_index=True
        )

        if st.button("Effacer l'historique"):

            st.session_state.history = []
            st.rerun()

    else:

        st.info(
            "Aucune action enregistrée pour le moment."
        )

# ============================================================
# PIED DE PAGE
# ============================================================
st.markdown("---")

st.caption(
    "Agent intelligent de gestion d'un réseau IP "
    "· Environnement de simulation académique"
)
