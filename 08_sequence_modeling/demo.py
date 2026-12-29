"""Standalone demo and entry point for the shared Finora deployment."""
import streamlit as st
from journeys import EVENTS, EXAMPLES
from inference import predict


def show():
    st.set_page_config(page_title="Finora | Next action", layout="centered")
    st.caption("FINORA   /   CUSTOMER BEHAVIOR                                      SIMULATED DATA")
    st.title("What might happen next?")
    st.write("Choose a history, then add an event to see how two neural networks update their predictions.")
    presets = list(EXAMPLES)
    def reset():
        st.session_state.history = EXAMPLES[st.session_state.scenario].copy()
    if 'history' not in st.session_state:
        st.session_state.history = EXAMPLES[presets[0]].copy()
    st.radio("Starting history", presets, horizontal=True, key="scenario", on_change=reset)
    history = st.session_state.history
    st.caption("The first two histories swap the salary deposit and savings page visit. Both end with a balance check.")
    st.markdown("**Oldest to newest**")
    st.write(" → ".join(EVENTS[i-1] for i in history))
    a, b, c = st.columns([2, 1, 1])
    def append():
        history.append(EVENTS.index(st.session_state.event)+1)
    a.selectbox("Next observed event", EVENTS, key="event", label_visibility="collapsed")
    b.button("Add event", type="primary", on_click=append, disabled=len(history)>=32)
    c.button("Reset", on_click=reset)
    st.caption(f"{len(history)} of 32 events. Reset to return to the starting history.")
    probs = {name: predict(history, name) for name in ("Transformer", "GRU")}
    st.subheader("Predicted next event")
    for col, (name, p) in zip(st.columns(2), probs.items()):
        with col:
            st.markdown(f"**{name}**")
            for i in p.argsort()[::-1][:3]:
                st.write(f"{EVENTS[i]} · {p[i]:.1%}")
                st.progress(float(p[i]))
    st.caption("Only the three highest scores are shown for each model. Scores describe simulated behavior and may differ from actual frequencies.")
    with st.expander("Why do the predictions differ?"):
        st.write("The GRU updates a running summary after each action. The Transformer compares events across the visible history, including their positions. Both learned from the same simulated journeys.")
        st.write("The simulator gives extra weight to moving money into savings after a salary deposit and a savings page visit. Changing the order can change the scores. This does not show that a prompt will influence a customer.")
    st.markdown("[See the comparison with XGBoost on GitHub](https://github.com/jtasker811/product-analytics-and-decision-science/tree/main/08_sequence_modeling)")


if __name__ == "__main__":
    show()
