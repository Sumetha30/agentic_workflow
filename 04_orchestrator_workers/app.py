import asyncio
import streamlit as st
from common.llm import generate_text, extract_json

st.set_page_config(page_title="Orchestrator–Workers", page_icon="🧩", layout="wide")
st.title("04 · Orchestrator–Workers")
st.write("An orchestrator dynamically plans subtasks, workers execute them, and the orchestrator synthesizes the results.")

idea = st.text_area(
    "Describe the complex task",
    "Prepare a preliminary feasibility assessment for an organic food delivery subscription business in Coimbatore.",
    height=110,
)

async def execute_worker(task, business_idea):
    prompt = f"""You are a specialist research worker.
Business context: {business_idea}
Your assigned task: {task}

Complete only your assigned task. Be structured and practical.
Clearly label assumptions, unknowns and facts that need external verification.
Do not claim to have performed live research."""
    return await asyncio.to_thread(generate_text, prompt)

if st.button("Plan, delegate and synthesize", type="primary"):
    if not idea.strip():
        st.warning("Enter a task first.")
        st.stop()

    try:
        with st.status("Orchestrator is planning the work...", expanded=True) as status:
            st.session_state["orchestrator_idea"] = idea

            plan_prompt = f"""
You are an orchestrator responsible for planning a business feasibility assessment.
Break this request into 3 to 5 independent, non-overlapping subtasks that specialist
workers can complete separately.

Return ONLY valid JSON in this format:
{{"tasks":["task one","task two","task three"]}}

Each task must be a clear instruction. Make tasks specific to the user's request.
Do not include the final synthesis as a worker task.

USER REQUEST: {idea}
"""
            raw_plan = generate_text(plan_prompt, temperature=0.2)
            plan = extract_json(raw_plan)
            tasks = plan.get("tasks", [])

            if not isinstance(tasks, list) or not tasks:
                raise ValueError("The orchestrator did not return a valid task list.")

            tasks = [str(task).strip() for task in tasks if str(task).strip()][:5]
            if not tasks:
                raise ValueError("No usable worker tasks were generated.")

            st.write(f"Orchestrator created {len(tasks)} worker tasks.")
            status.update(label="Task plan created. Workers are executing.", state="running")

            async def run_all():
                return await asyncio.gather(
                    *(execute_worker(task, idea) for task in tasks)
                )

            worker_outputs = asyncio.run(run_all())

            worker_report = "\n\n".join(
                f"WORKER {index + 1}: {tasks[index]}\n{output}"
                for index, output in enumerate(worker_outputs)
            )

            st.write("Workers completed. Orchestrator is synthesizing the results.")
            final_report = generate_text(
                f"""You are the orchestrator. Synthesize the workers' findings into
a coherent preliminary feasibility report for:
{idea}

Preserve useful differences between worker findings. Identify assumptions,
missing information, risks and recommended validation steps. Do not invent
facts or claim that estimates are verified.

WORKER OUTPUTS:
{worker_report}
"""
            )
            status.update(label="All workers completed and results were synthesized.", state="complete")

        st.session_state["orchestrator_tasks"] = tasks
        st.session_state["orchestrator_outputs"] = worker_outputs
        st.session_state["orchestrator_final"] = final_report

    except Exception as exc:
        st.error(f"Orchestrator–Workers workflow failed: {exc}")

if "orchestrator_final" in st.session_state:
    st.subheader("Final synthesized report")
    st.markdown(st.session_state["orchestrator_final"])

    st.subheader("Dynamic task plan")
    for index, task in enumerate(st.session_state["orchestrator_tasks"], start=1):
        with st.expander(f"Worker {index}: {task}"):
            st.markdown(st.session_state["orchestrator_outputs"][index - 1])
