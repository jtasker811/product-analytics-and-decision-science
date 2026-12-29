"""Interactive comparison using the trained networks."""
import streamlit as st
from bank_visits import LABELS, TASKS
from shortcut_scores import predict


def show():
    st.set_page_config(page_title="Finora | Next task", layout="centered")
    st.caption("FINORA   /   SIMULATED BANKING ACTIVITY")
    st.title("Which shortcut should come first?")
    st.write("A customer has just checked their balance. On each of their last three visits, they paid a bill and moved money to savings. Change which task came first. The totals stay the same.")
    history = []
    for i, col in enumerate(st.columns(3)):
        first = col.selectbox(["Oldest visit", "Second visit", "Latest visit"][i],
                              ["Pay a bill first", "Save first"], index=int(i == 1))
        a, b = (7, 5) if first.startswith("Pay") else (5, 7)
        history.extend([1, 2, a, b, 2])
        col.caption(f"{LABELS[TASKS.index(a)]} → {LABELS[TASKS.index(b)]}")
    history.extend([1, 2])
    st.subheader("Predicted task after today’s balance check")
    for col, name in zip(st.columns(2), ["Transformer", "GRU"]):
        p = predict(history, name)
        with col:
            st.markdown(f"**{name}**")
            for i in p.argsort()[::-1]:
                st.write(f"{LABELS[i]} · {p[i]:.1%}")
                st.progress(float(p[i]))
    st.caption("Each percentage is a model estimate for this history. The models learned from simulated customers with strong routines.")
    with st.expander("How the networks read a visit"):
        st.write("The Transformer compares events across visits. It gets a position number that starts over each time the app opens. The GRU reads one event at a time and updates its memory as it goes.")
        st.write("Both predict what someone might do. A randomized test would tell us whether moving that shortcut actually helps.")
    st.markdown("[See the results for 3,000 test customers](https://github.com/jtasker811/product-analytics-and-decision-science/tree/main/08_sequence_modeling)")


if __name__ == "__main__":
    show()
