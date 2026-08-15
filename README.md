Autonomous Coding Agent

An LLM-powered autonomous software engineering agent built with Python and Gemini.
It explores repositories, plans changes, generates code, tests implementations,
repairs failures, integrates Git, persists state, records observability, and
exposes the system through FastAPI.

Architecture

User Request → Repository Tools → Planning → Code Generation
             → Review → Implementation → Tests → Repair
             → Rollback / Git → State & Memory → Observability / Evaluation

Features

Gemini function calling for repository exploration

Tree scanning, code search, and file reading

Structured planning and file-level implementation specifications

LLM-based source-code generation

Code review and validation

Pytest execution and autonomous repair loop

Rollback plus Git status/diff/commit integration

Persistent JSON state and previous-run memory

Event-level observability and execution summaries

Benchmark tasks and aggregate evaluation metrics

FastAPI backend with Pydantic models

Project Structure

app/
├── main.py
├── api/              # FastAPI schemas
├── agents/           # Agent orchestration and LLM components
├── core/             # State, Git, rollback, testing
├── repository/       # Scanner, reader, editor, validator
├── tools/            # Repository tool adapters
├── evaluation/       # Benchmark framework
└── observability/    # Events, recorder, summaries

Core Components

Repository Exploration

Tools:

scan_repository
get_repository_tree
search_code
read_file

These build repository context before planning.

Planning & Implementation

The planner converts the request and repository context into ordered steps.
The implementation stage identifies target files and generates source changes.

Review, Testing & Repair

Changes are reviewed and validated before writing. Pytest runs after implementation,
and failed changes can enter a bounded repair loop.

Git & Rollback

Changes are tracked, unsuccessful attempts can be rolled back, and successful
changes can be committed through Git.

State & Memory

AgentState stores execution information, while the state manager persists it
to JSON for reuse across runs.

Observability

Recorded events include:

repository_exploration
planning
implementation_generation
implementation
repair
rollback
git_commit

Each event tracks timing, success/failure, and metadata. Summaries provide total
events, successful/failed events, total duration, and per-stage timing.

Evaluation

BenchmarkTask → EvaluationResult → BenchmarkRunner → Report

Metrics include task success rate, average repair attempts, and execution time.

FastAPI

GET /health
POST /agent

Example request:

{
  "user_request": "Fix the bug in calculator.py",
  "repository_path": "C:/projects/example-repository"
}

API docs: http://127.0.0.1:8000/docs

Tech Stack

Python · Gemini API / Google GenAI SDK · FastAPI · Pydantic · Pytest · Git · JSON

Setup

git clone <your-repository-url>
cd Autonomous-Coding-Agent
python -m venv .venv
pip install -r requirements.txt

Create .env:

GEMINI_API_KEY=your_gemini_api_key

Never commit .env or API keys.

Run

uvicorn app.main:app --reload

Python Usage

from app.agents.agent import ask_agent

result = ask_agent(
    user_request="Fix the bug in calculator.py",
    repository_path="./example-repository",
)

Design Principles

Separate reasoning, implementation, testing, and repair stages

Use explicit repository tools for model-driven actions

Use executable tests for validation

Persist execution state across runs

Measure agent stages through observability

Evaluate behavior with repeatable benchmark tasks

Expose the system through an API

## License

This project is licensed under the MIT License.

Author

Built as an Applied LLM engineering project focused on autonomous software engineering workflows.