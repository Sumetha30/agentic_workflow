import streamlit as st
from common.llm import generate_text, extract_json

st.set_page_config(page_title="Routing", page_icon="🧭", layout="wide")
st.title("02 · Routing")
st.write("A classifier chooses the specialist workflow best suited to the user's request.")

SPECIALISTS = {
    "market": {
        "name": "Market Research Agent",
        "instruction": "Focus on target customers, customer needs, demand hypotheses, market segments and validation methods."
    },
    "finance": {
        "name": "Financial Analysis Agent",
        "instruction": "Focus on startup costs, operating costs, revenue streams, pricing assumptions, break-even logic and financial risks. Do not invent exact figures."
    },
    "strategy": {
        "name": "Business Strategy Agent",
        "instruction": "Focus on positioning, value proposition, differentiation, business model, operations and strategic risks."
    },
}

idea = st.text_area(
    "Enter a business question or request",
    "Who are the likely customers for an organic food delivery business in Coimbatore?",
    height=110,
)

if st.button("Classify and route", type="primary"):
    if not idea.strip():
        st.warning("Enter a question first.")
        st.stop()

    try:
        with st.status("Classifying and routing the request...", expanded=True) as status:
            classification_prompt = f"""
Classify the user's request into exactly one category:
market, finance, strategy.

Return ONLY valid JSON in this format:
{{"category":"market","reason":"short explanation"}}

Choose market for customers, demand or competitors;
finance for costs, pricing, revenue or profitability;
strategy for positioning, operations or business model.

USER REQUEST: {idea}
"""
            raw_classification = generate_text(classification_prompt, temperature=0.1)
            decision = extract_json(raw_classification)
            category = str(decision.get("category", "")).lower().strip()

            if category not in SPECIALISTS:
                raise ValueError(f"Unexpected category returned: {category}")

            st.write(f"Classifier selected: {SPECIALISTS[category]['name']}")
            specialist = SPECIALISTS[category]

            answer = generate_text(
                f"""You are the {specialist['name']}.
{specialist['instruction']}

Answer this user request:
{idea}

State assumptions clearly. If current local data is required, explain what
should be verified instead of pretending to have live data."""
            )
            status.update(label="Request routed and answered.", state="complete")

        st.session_state["route_category"] = category
        st.session_state["route_reason"] = decision.get("reason", "")
        st.session_state["route_answer"] = answer

    except Exception as exc:
        st.error(f"Routing workflow failed: {exc}")

if "route_answer" in st.session_state:
    category = st.session_state["route_category"]
    st.success(f"Routed to: {SPECIALISTS[category]['name']}")
    st.caption(f"Classifier reasoning: {st.session_state['route_reason']}")
    st.subheader("Specialist response")
    st.markdown(st.session_state["route_answer"])
