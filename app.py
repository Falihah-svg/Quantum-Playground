import streamlit as st
import numpy as np
import plotly.graph_objects as go

from qiskit import QuantumCircuit, transpile
from qiskit_aer import AerSimulator

# ---------------- UI ----------------
st.set_page_config(layout="wide")

st.markdown("""
<h1 style='color:white;'>⚛️ Quantum Protocol Simulator</h1>
<p style='color:lightgray;'>Simulate quantum protocols and visualize entanglement.</p>
""", unsafe_allow_html=True)

# Sidebar
st.sidebar.title("⚙️ Simulation Controls")

protocol = st.sidebar.selectbox(
    "Select Protocol",
    ["Bell State", "GHZ State"]
)

num_qubits = st.sidebar.slider("Number of Qubits", 2, 6, 3)

run = st.sidebar.button("Run Simulation")

# ---------------- FUNCTION ----------------
def create_circuit(protocol, n):
    qc = QuantumCircuit(n, n)

    if protocol == "Bell State":
        qc.h(0)
        qc.cx(0, 1)

    elif protocol == "GHZ State":
        qc.h(0)
        for i in range(n - 1):
            qc.cx(i, i + 1)

    qc.measure(range(n), range(n))
    return qc

# ---------------- RUN ----------------
if run:
    qc = create_circuit(protocol, num_qubits)

    simulator = AerSimulator()

    qc_compiled = transpile(qc, simulator)

    result = simulator.run(qc_compiled, shots=500).result()
    counts = result.get_counts()

    # ----------- OUTPUT -----------
    st.subheader("📊 Measurement Results")
    st.write(counts)

    # ----------- BAR CHART -----------
    labels = list(counts.keys())
    values = list(counts.values())

    fig_bar = go.Figure(data=[go.Bar(x=labels, y=values)])
    fig_bar.update_layout(
        title="Measurement Distribution",
        template="plotly_dark"
    )
    st.plotly_chart(fig_bar, use_container_width=True)

    # ----------- 3D VISUALIZATION -----------
    st.subheader("🌐 3D Entanglement Visualization")

    angles = np.linspace(0, 2*np.pi, num_qubits)

    x = np.cos(angles)
    y = np.sin(angles)
    z = np.linspace(-1, 1, num_qubits)

    fig_3d = go.Figure()

    # spheres
    fig_3d.add_trace(go.Scatter3d(
        x=x,
        y=y,
        z=z,
        mode='markers+text',
        marker=dict(size=10),
        text=[f"Q{i}" for i in range(num_qubits)]
    ))

    # connections (entanglement)
    for i in range(num_qubits - 1):
        fig_3d.add_trace(go.Scatter3d(
            x=[x[i], x[i+1]],
            y=[y[i], y[i+1]],
            z=[z[i], z[i+1]],
            mode='lines'
        ))

    fig_3d.update_layout(
        template="plotly_dark",
        height=500
    )

    st.plotly_chart(fig_3d, use_container_width=True)

    # ----------- CIRCUIT -----------
    st.subheader("⚡ Quantum Circuit")
    st.text(str(qc))