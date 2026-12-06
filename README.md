# 🩺 HealthBot — AI-Powered Patient Education

HealthBot is a prototype AI assistant that helps patients understand their health. A patient picks a health topic. HealthBot then:

- finds up-to-date information on trusted medical websites
- explains it in simple language with an "at a glance" overview
- checks understanding with a short multiple-choice quiz, explaining every answer

> ⚠️ **Disclaimer:** HealthBot provides general health education only. It is not medical advice and does not replace a qualified healthcare provider.

---

## Contents

1. [Features](#features)
2. [Sample session](#sample-session)
3. [How it works](#how-it-works)
4. [Tech stack](#tech-stack)
5. [Getting started](#getting-started)
6. [Running HealthBot](#running-healthbot)
7. [Project structure](#project-structure)
8. [Configuration](#configuration)
9. [Requirements coverage](#requirements-coverage-project-instructions)
10. [Troubleshooting](#troubleshooting)

---

## Features

| | Feature | Details |
|---|---|---|
| 🛡️ | **Health-topic guardrail** | Non-health topics get the reply *"The provided topic is not related to health. Please provide a health-related topic."* Emergencies (e.g. "chest pain right now") are directed to emergency services. |
| 🔎 | **Trusted sources only** | Tavily search is limited to reputable sites: Mayo Clinic, CDC, NIH, MedlinePlus, WHO, Cleveland Clinic, NHS and WebMD. Sources are listed under every summary. |
| 📖 | **Patient-friendly summary** | 3–4 paragraphs written only from the search results. |
| 🗺️ | **At-a-glance overview** | A text tree of the key points: what it is, causes, symptoms, treatment, self-care, when to see a doctor. |
| ❓ | **MCQ quiz** | Each question is answerable from the summary alone. The order of the answer options is shuffled. |
| 🏁 | **Grade with explanations** | Grade A–F, plus a review of every question. Mistakes show the correct answer, why, and a word-for-word quote from the summary. |
| 🔁 | **More questions** | Type `more` for new questions on the same topic, without repeats. |
| 🔒 | **Reset State** | Starting a new topic wipes all previous data. Nothing is saved to disk. |
| 💻 | **Simple text interface** | Uses `input()` / `print()`, in the terminal (`main.py`) or in `notebook.ipynb`. |

---

## Sample session

```text
What health topic or medical condition would you like to learn about? best pizza in town

⚠️  The provided topic is not related to health. Please provide a health-related topic.
What health topic or medical condition would you like to learn about? asthma

Checking your topic and searching trusted medical sources...

=== About: asthma ===
Asthma is a long-term condition that affects your lungs and makes it hard to breathe. ...
(3–4 paragraphs)

🗺️  Asthma at a glance
├── 🤒 Symptoms
│   ├── Coughing
│   └── Wheezing
└── 💊 Treatment
    └── Inhalers

Sources:
  - Asthma - Symptoms and causes - Mayo Clinic: https://www.mayoclinic.org/...
Take your time reading. Press Enter (or type 'ready') when you're ready for a quick comprehension check.

=== Comprehension check ===

Q1. What is a common symptom of asthma?
   A. Headaches
   B. Coughing and wheezing
   C. Nausea
   D. Fever
Your answer for Q1 (A-D): B
...

=== Your grade: B (4/5) ===
✅ Q1. What is a common symptom of asthma?
❌ Q2. What can trigger asthma symptoms?
   Your answer: B | Correct answer: A. Allergies to pollen and dust
   Why: Pollen and dust are common asthma triggers.
   From your summary: "Common triggers include allergies to things like pollen, dust, ..."

What next? Type 'more' for 5 more questions on this topic, 'new' for a new topic, or 'exit' to end the session.
```

---

## How it works

```mermaid
flowchart TD
    A([Patient enters a topic]) --> B{Health-related?}
    B -- No --> R[Ask for a health-related topic] --> A
    B -- Emergency --> E[Show emergency guidance] --> A
    B -- Yes --> S[Search trusted medical sites - Tavily]
    S --> F{Results found?}
    F -- No --> N[Ask to rephrase] --> A
    F -- Yes --> SUM[Write 3-4 paragraph summary]
    SUM --> V[At-a-glance overview]
    SUM --> Q[Prepare 5 MCQs]
    V --> READY([Patient reads, presses Enter])
    Q --> READY
    READY --> QUIZ[Patient answers 5 questions]
    QUIZ --> G[Grade A-F + explanations + citations]
    G --> C{What next?}
    C -- more --> Q2[5 new questions, same topic] --> QUIZ
    C -- new --> RESET[Reset all data] --> A
    C -- exit --> END([Goodbye])
```

The workflow is a **LangGraph `StateGraph`**:
- **Nodes:** each step is a small Python function in `healthbot/graph/nodes/`.
- **State:** a shared object (`HealthBotState`) that every step reads and updates.
- **Pauses:** steps that need the patient pause the graph with `interrupt()`. The CLI collects the reply with `input()` and resumes it.

Two steps happen out of the patient's sight to keep waiting short:
- the quiz and the overview are prepared at the same time, before the patient finishes reading
- grading is instant, because each question's answer key is created along with the question

---


## Tech stack

| Layer | Technology |
|---|---|
| Workflow | [LangGraph](https://github.com/langchain-ai/langgraph) (`StateGraph`, `interrupt`, in-memory checkpointer) |
| LLM | OpenAI `gpt-4o-mini` via `langchain-openai` (structured outputs + tool calling) |
| Search | Tavily via the LangChain community tool (`TavilySearchResults`) |
| Interface | Command line (`input()` / `print()`), Jupyter notebook |
| Language / tooling | Python 3.11.13, [uv](https://docs.astral.sh/uv/) package manager |

---

## Getting started

### Prerequisites

- **Windows, macOS or Linux** with internet access
- **uv**: install with `powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"` or `pip install uv`
- An **OpenAI API key**: https://platform.openai.com/api-keys
- A **Tavily API key**: https://app.tavily.com/home (the free tier includes 1,000 searches)

### 1. Install

Open a terminal in the project folder:

```powershell
uv python install 3.11.13
uv sync
```

`uv sync` creates the `.venv` virtual environment and installs the exact versions listed in `uv.lock`.


### 2. Add your API keys

Copy the template and fill in your keys:

```env
OPENAI_API_KEY="sk-..."
TAVILY_API_KEY="tvly-..."
```

> 🔐 `config.env` is listed in `.gitignore`. Never commit or share it.

---

## Running HealthBot

| Where | Command | Best for |
|---|---|---|
| 💻 **Terminal** | `uv run python main.py` | Patient sessions |
| 📓 **Notebook** | Open `notebook.ipynb`, choose the `.venv` kernel, run all cells | Exploring each step and a full session |

In the session:
- type a topic
- press **Enter** when you're ready for the quiz
- answer each question with **A–D**
- then type **more**, **new** or **exit**

---

## Project structure

```text
HealthBot/
├── main.py                     # Terminal entry point
├── notebook.ipynb              # Exploration notebook + text-mode session
├── healthbot/                  # Application package
│   ├── core/settings.py        #    ALL tunable settings in one place
│   ├── core/config.py          #    loads config.env
│   ├── llm/client.py           #    cached OpenAI client
│   ├── tools/tavily_search.py  #    Tavily tool (trusted domains)
│   ├── prompts/*.md            #    prompt wording, editable without touching Python
│   ├── graph/state.py          #    HealthBotState + structured-output schemas
│   ├── graph/nodes/*.py        #    one file per step (guardrail, search, summarize, quiz, grading, …)
│   ├── graph/routing.py        #    decision (if/else) edges
│   ├── graph/builder.py        #    wires nodes + edges into the graph
│   ├── services/session.py     #    start / resume / reset sessions
│   ├── services/cli.py         #    the input()/print() interface
│   └── visuals.py              #    "at a glance" text tree
├── config.env.example          # API-key template
├── pyproject.toml, uv.lock     # Dependencies (exact versions)
└── requirements.txt            # Dependency list (per project instructions)
```

---

## Configuration

| To change… | Edit |
|---|---|
| Model, temperature, token limits | `healthbot/core/settings.py` |
| Trusted medical websites | `TRUSTED_DOMAINS` in `settings.py` |
| Patient-facing messages (off-topic, emergency, goodbye…) | `settings.py` |
| Questions per round, grade boundaries, repeat filter | `QUIZ_SIZE`, `GRADE_THRESHOLDS`, `QUIZ_SIMILARITY_LIMIT` in `settings.py` |
| Words accepted for more / new / exit | `MORE_WORDS`, `NEW_TOPIC_WORDS`, `EXIT_WORDS` in `settings.py` |
| How strict the topic check is | `healthbot/prompts/classify_topic.md` |
| Summary / quiz / overview wording | `healthbot/prompts/*.md` |
| Overview icons | `SECTION_ICONS` in `healthbot/visuals.py` |
| Add a workflow step | new function in `healthbot/graph/nodes/`, then wire it in `graph/builder.py` |

---

## Requirements coverage (Project Instructions)

| # | Requirement | Where |
|---|---|---|
| 1 | Ask for a health topic | `ask_topic` (+ guardrail `classify_topic`) |
| 2 | Search Tavily via the LangChain community tool, reputable sources | `search_agent` → `tavily_tools`, `TRUSTED_DOMAINS` |
| 3 | Patient-friendly summary (3–4 paragraphs, search results only) | `summarize` + `prompts/summarize.md` |
| 4 | Present the summary | CLI prints it when the graph pauses at `ready_check` |
| 5 | Ask when ready for a comprehension check | `ready_check` |
| 6 | Generate quiz from the summary only | `generate_quiz` + `prompts/generate_quiz.md` |
| 7–8 | Present quiz, collect answers | `collect_answers` (the CLI prints each question and reads the answer) |
| 9 | Grade + justification with citations from the summary | `grade_answer` |
| 10 | Present grade and feedback | CLI prints it when the graph pauses at `ask_continue` |
| 11 | New topic or exit | `ask_continue` (+ "more questions") |
| 12 | Restart with a state reset, or end | `reset_state` + new session thread |

---

## Troubleshooting

| Problem | Fix |
|---|---|
| `No Python at '...cpython-3.11.13...'` | Run `uv python install 3.11.13`, then `uv sync`. |
| `Missing OPENAI_API_KEY / TAVILY_API_KEY` | Create `config.env` from `config.env.example` (see [Add your API keys](#2-add-your-api-keys)). |
| `running scripts is disabled on this system` when activating the venv | Run `Set-ExecutionPolicy -Scope CurrentUser -ExecutionPolicy RemoteSigned` once, or skip activation and use `uv run …`. |
