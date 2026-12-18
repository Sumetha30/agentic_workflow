import streamlit as st
from common.llm import generate_text

st.set_page_config(page_title="Prompt Chaining", page_icon="🔗", layout="wide")
st.title("01 · Prompt Chaining")
st.write("A fixed sequence of LLM steps. Each step uses the output of the previous step.")

idea = st.text_area(
    "Describe your business idea",
    "I want to start an organic food delivery business in Coimbatore.",
    height=110,
)

if st.button("Run prompt chain", type="primary"):
    if not idea.strip():
        st.warning("Enter a business idea first.")
        st.stop()

    try:
        with st.status("Executing the prompt chain...", expanded=True) as status:
            st.write("Step 1/3 · Creating a structured research outline")
            outline = generate_text(
                f"""You are a business research analyst.
Create a practical research outline for this business idea:
{idea}

Include sections for target customers, customer problem, value proposition,
competitors, operations, marketing, risks and financial assumptions.
Return a clear numbered outline."""
            )
            st.write("Step 1 completed.")

            st.write("Step 2/3 · Writing the report using the outline")
            report = generate_text(
                f"""Write a structured preliminary business research report.
Business idea: {idea}

Use this approved outline as the structure:
{outline}

Be specific and practical. Clearly label assumptions and unknowns.
Do not invent verified market statistics, named competitors, or factual prices."""
            )
            st.write("Step 2 completed.")

            st.write("Step 3/3 · Creating the executive summary")
            summary = generate_text(
                f"""Create an executive summary of this business report.
Keep it concise and include the opportunity, target customer,
key requirements, major risks and next validation steps.

REPORT:
{report}"""
            )
            status.update(label="All three steps completed.", state="complete")

        st.session_state["chain_outline"] = outline
        st.session_state["chain_report"] = report
        st.session_state["chain_summary"] = summary

    except Exception as exc:
        st.error(f"Workflow failed: {exc}")

if "chain_summary" in st.session_state:
    st.subheader("Final executive summary")
    st.markdown(st.session_state["chain_summary"])
    with st.expander("Step 1 · Research outline"):
        st.markdown(st.session_state["chain_outline"])
    with st.expander("Step 2 · Full business report"):
        st.markdown(st.session_state["chain_report"])
