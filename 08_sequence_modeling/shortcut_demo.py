"""Six possible shortcuts, scored locally from the last three visits."""
import streamlit as st
from bank_visits import LABELS, TASKS, EVENTS
from shortcut_scores import predict

PROFILES = {
    "Regular saver": [(5, 4), (4, 5), (5, 9)],
    "Frequent spender": [(9, 10), (10, 9), (9, 4)],
    "Payday bill payer": [(7, 5), (5, 7), (7, 5)],
    "Money sender": [(8, 9), (8, 5), (7, 8)],
}


def load_profile():
    for i, (first, later) in enumerate(PROFILES[st.session_state.profile]):
        st.session_state[f"first{i}"] = EVENTS[first-1]
        st.session_state[f"later{i}"] = EVENTS[later-1]


def add_visit():
    for prefix in ("first", "later"):
        for i in range(2):
            st.session_state[f"{prefix}{i}"] = st.session_state[f"{prefix}{i+1}"]
        st.session_state[f"{prefix}2"] = st.session_state[f"{prefix}3"]


def show():
    st.set_page_config(page_title="Finora | Banking shortcuts", layout="centered")
    st.caption("FINORA   /   PERSONALIZATION                                      SIMULATED DATA")
    st.title("Which shortcut should come first?")
    st.write("A customer just checked their balance. Which of six tasks will they choose next?")
    st.radio("Starting profile", list(PROFILES), horizontal=True, key="profile", on_change=load_profile)
    if "first0" not in st.session_state:
        load_profile()
    st.subheader("Last three visits")
    st.caption("Each visit starts with a balance check. Change any task to update both predictions.")
    for i, col in enumerate(st.columns(3)):
        with col:
            st.markdown(["**Oldest**", "**Previous**", "**Latest**"][i])
            st.selectbox("First task", LABELS, key=f"first{i}")
            st.selectbox("Later task", LABELS, key=f"later{i}")
    with st.expander("Add a visit"):
        st.caption("A new visit replaces the oldest one.")
        left, right = st.columns(2)
        left.selectbox("New first task", LABELS, key="first3")
        right.selectbox("New later task", LABELS, key="later3")
        st.button("Add visit", on_click=add_visit)
    st.button("Reset to starting profile", on_click=load_profile)
    history = []
    for i in range(3):
        history.extend([1, 2, *[TASKS[LABELS.index(st.session_state[f"{k}{i}"])]
                                for k in ("first", "later")], 2])
    history.extend([1, 2])
    scores = {name: predict(history, name) for name in ("Transformer", "GRU")}
    a, b = [LABELS[p.argmax()] for p in scores.values()]
    if a == b:
        st.success(f"Suggested shortcut · **{a}**")
    else:
        st.info(f"Keep the standard layout. The Transformer favors **{a}** and the GRU favors **{b}**.")
    st.caption("This demo suggests a shortcut when both models agree. A customer test would tell us whether that helps.")
    for col, (name, p) in zip(st.columns(2), scores.items()):
        with col:
            st.subheader(name)
            for i in p.argsort()[::-1]:
                st.write(f"{LABELS[i]} · {p[i]:.1%}")
                st.progress(float(p[i]))
    st.caption("Scores estimate the next task for this history. They come from models trained on simulated banking routines.")
    with st.expander("Why can the predictions differ?"):
        st.write("The Transformer compares tasks across visits and knows each task’s position within a visit. The GRU updates a running memory after each event. They can weigh the same history differently, especially when the first task changes between visits.")
        st.write("Profile names only set the starting choices. Both networks see the events alone. Each visit ends with another balance check.")
    st.markdown("[See the results for 3,000 test customers](https://github.com/jtasker811/product-analytics-and-decision-science/tree/main/08_sequence_modeling)")


if __name__ == "__main__":
    show()
