import asyncio
import time
import streamlit as st
from common.llm import generate_text

st.set_page_config(page_title="Parallelization", page_icon="⚡", layout="wide")
st.title("03 · Parallelization")
st.write("Three predefined, independent LLM tasks run concurrently. A final LLM call combines them.")

idea = st.text_area(
    "Describe your business idea",
    "An organic food delivery subscription service in Coimbatore.",
    height=100,
)

TASKS = {
    "Customer analysis": """Analyze likely customer segments, customer problems,
buying motivations and ways to validate demand.""",
    "Competitor analysis": """Identify types of competitors and alternative solutions
a founder should investigate. Do not invent real company names or claim live research.""",
    "Financial analysis": """List likely startup and operating cost categories,
possible revenue streams, pricing considerations and financial risks.
Do not invent exact local prices or financial forecasts.""",
}

async def run_parallel_tasks(business_idea):
    async def run_one(name, instruction):
        prompt = f"""You are a focused business analyst.
Business idea: {business_idea}
Task: {instruction}
Give a concise, structured analysis. Label assumptions and unknowns."""
        return name, await asyncio.to_thread(generate_text, prompt)

    results = await asyncio.gather(
        *(run_one(name, instruction) for name, instruction in TASKS.items())
    )
    return dict(results)

if st.button("Run agents in parallel", type="primary"):
    if not idea.strip():
        st.warning("Enter a business idea first.")
        st.stop()

    try:
        start = time.perf_counter()
        with st.spinner("Running the three specialist agents concurrently..."):
            results = asyncio.run(run_parallel_tasks(idea))

        elapsed = time.perf_counter() - start
        st.session_state["parallel_results"] = results
        st.session_state["parallel_elapsed"] = elapsed

        with st.spinner("Aggregator is combining the three outputs..."):
            combined = generate_text(
                f"""You are a business research synthesis agent.
Create one coherent preliminary assessment of this business idea:
{idea}

Combine the three independent analyses below. Identify shared insights,
conflicts, important unknowns and practical next steps. Do not treat
unverified assumptions as facts.

CUSTOMER ANALYSIS:
{results['Customer analysis']}

COMPETITOR ANALYSIS:
{results['Competitor analysis']}

FINANCIAL ANALYSIS:
{results['Financial analysis']}
"""
            )
        st.session_state["parallel_combined"] = combined

    except Exception as exc:
        st.error(f"Parallel workflow failed: {exc}")

if "parallel_combined" in st.session_state:
    st.metric("Time for three parallel specialist calls", f"{st.session_state['parallel_elapsed']:.1f} seconds")
    st.subheader("Aggregated business assessment")
    st.markdown(st.session_state["parallel_combined"])

    for name, result in st.session_state["parallel_results"].items():
        with st.expander(name):
            st.markdown(result)
