# Five Agentic Workflows with Python, Streamlit and Gemini

Five independent educational applications demonstrating:
1. Prompt Chaining
2. Routing
3. Parallelization
4. Orchestrator–Workers
5. Evaluator–Optimizer

## Requirements
- Python 3.10 or newer
- A Gemini API key from Google AI Studio
- Internet access for Gemini API requests

## Setup

Open a terminal in this project directory.

### Windows PowerShell
```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
```

Open `.env` and replace the placeholder with your Gemini API key.

### macOS / Linux
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

## Run an application

Run one command at a time from the project root:

```bash
streamlit run 01_prompt_chaining/app.py
streamlit run 02_routing/app.py
streamlit run 03_parallelization/app.py
streamlit run 04_orchestrator_workers/app.py
streamlit run 05_evaluator_optimizer/app.py
```

Stop an application with Ctrl+C in its terminal.

## Important notes
- Each application is independent, but all reuse `common/llm.py`.
- Each LLM call may consume Gemini API quota.
- Parallelization sends multiple requests concurrently.
- The business analysis is an educational LLM-generated draft. It does not perform live market research, verify competitors, or validate financial assumptions.
- Check current model availability in Google AI Studio if the model name in `.env` is not enabled for your API key.
