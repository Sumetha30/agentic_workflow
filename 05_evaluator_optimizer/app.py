import streamlit as st
from common.llm import generate_text, extract_json

st.set_page_config(page_title="Evaluator–Optimizer", page_icon="🔁", layout="wide")
st.title("05 · Evaluator–Optimizer")
st.write("A generator creates a draft. An evaluator scores it and gives feedback. The generator revises until the quality threshold or iteration limit is reached.")

idea = st.text_area(
    "Describe your business idea",
    "A subscription-based organic food delivery service in Coimbatore.",
    height=100,
)
target_score = st.slider("Minimum evaluator score", min_value=6, max_value=10, value=8)
max_rounds = st.slider("Maximum improvement rounds", min_value=1, max_value=4, value=3)

if st.button("Generate and optimize report", type="primary"):
    if not idea.strip():
        st.warning("Enter a business idea first.")
        st.stop()

    try:
        with st.status("Starting the evaluator–optimizer loop...", expanded=True) as status:
            draft = generate_text(
                f"""You are a business analyst. Create a preliminary business
assessment for this idea: {idea}

Include target customer, customer problem, value proposition, business model,
operational requirements, risks and next validation steps.
Be realistic. Label assumptions and do not invent verified market data."""
            )

            history = []
            final_score = 0
            accepted = False

            for round_number in range(1, max_rounds + 1):
                st.write(f"Evaluation round {round_number}/{max_rounds}")

                evaluation_prompt = f"""
You are a strict but constructive evaluator of business analysis reports.
Evaluate the draft on:
1. Relevance to the user's idea
2. Completeness
3. Practicality
4. Clarity and organization
5. Responsible treatment of assumptions and unknowns

Return ONLY valid JSON:
{{"score":8,"feedback":"specific improvements","passed":true}}

Score must be an integer from 1 to 10.
Set passed to true only if the draft meets the minimum score of {target_score}.

BUSINESS IDEA:
{idea}

DRAFT:
{draft}
"""
                evaluation_text = generate_text(evaluation_prompt, temperature=0.1)
                evaluation = extract_json(evaluation_text)

                score = int(evaluation.get("score", 0))
                feedback = str(evaluation.get("feedback", "No feedback provided."))
                passed = bool(evaluation.get("passed", score >= target_score))
                final_score = score

                history.append({
                    "round": round_number,
                    "score": score,
                    "feedback": feedback,
                    "draft": draft,
                })

                st.write(f"Evaluator score: {score}/10")

                if passed and score >= target_score:
                    accepted = True
                    st.write("Quality threshold achieved.")
                    break

                if round_number < max_rounds:
                    st.write("Optimizer is revising the draft using evaluator feedback.")
                    draft = generate_text(
                        f"""You are the optimizer. Improve the report using the
evaluator's feedback. Preserve correct and useful content. Do not add
unsupported factual claims.

BUSINESS IDEA:
{idea}

PREVIOUS DRAFT:
{draft}

EVALUATOR FEEDBACK:
{feedback}

Return the complete improved report."""
                    )

            status.update(label="Optimization loop completed.", state="complete")

        st.session_state["optimized_report"] = draft
        st.session_state["evaluation_history"] = history
        st.session_state["optimization_accepted"] = accepted
        st.session_state["optimization_score"] = final_score

    except Exception as exc:
        st.error(f"Evaluator–Optimizer workflow failed: {exc}")

if "optimized_report" in st.session_state:
    if st.session_state["optimization_accepted"]:
        st.success(f"Quality threshold achieved. Final score: {st.session_state['optimization_score']}/10")
    else:
        st.warning(
            f"Maximum rounds reached. Latest score: "
            f"{st.session_state['optimization_score']}/10. Review the remaining feedback."
        )

    st.subheader("Optimized business report")
    st.markdown(st.session_state["optimized_report"])

    st.subheader("Evaluation history")
    for item in st.session_state["evaluation_history"]:
        with st.expander(f"Round {item['round']} · Score {item['score']}/10"):
            st.markdown("**Evaluator feedback**")
            st.write(item["feedback"])
            st.markdown("**Draft evaluated**")
            st.markdown(item["draft"])
