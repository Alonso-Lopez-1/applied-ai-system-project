# PawPal+ 🐾
**An applied AI system for pet care scheduling with RAG-powered advice and automated reliability testing.**

---

## Original Project

This project extends **PawPal**, a Streamlit app that helped pet owners schedule daily care tasks across multiple pets using a constraint-based scheduling algorithm. The original system handled priority ordering, recurring tasks, time-window bin-packing, and conflict detection, but provided no AI guidance and had no knowledge of pet-specific care best practices. PawPal+ builds on that foundation by adding a Retrieval-Augmented Generation (RAG) pipeline and an AI advisor that analyzes each generated schedule against a curated veterinary care knowledge base.

---

## Summary

PawPal+ solves a real, recurring problem with busy pet owners managing multiple pets often schedule tasks by guesswork. They might feed a dog right before a walk, give medication at inconsistent times, or miss species-specific age considerations. This system takes owner-defined tasks and builds an optimized schedule, then retrieves relevant care guidelines from a structured knowledge base to feed into a large language model that produces personalized, grounded advice rather than generic suggestions. The result is a tool that behaves like a knowledgeable assistant rather than a simple task manager.

---

## System Architecture

![Architecture Diagram](assets/architecture.png)

The system is organized into five layers:

1. **User Input** — The owner registers pets (name, species, age) and tasks (title, duration, priority, frequency, preferred time window) through a Streamlit interface.

2. **Constraint-Based Scheduler** (`pawpal_system.py`) — Filters tasks by frequency and due date, sorts them by priority and species-specific constraint ordering, then bin-packs them across available time windows using a 3-pass algorithm. Conflict detection runs after placement and reports overflow, unscheduled tasks, and time overlaps.

3. **RAG Pipeline** (`rag.py` and `knowledge_base/`) — After scheduling, the system performs keyword-based retrieval against four structured text files: `dogs.txt`, `cats.txt`, `general_care.txt`, and `medications.txt`. Retrieval is driven by each pet's species and age and by task title keywords for medication, grooming, exercise, and enrichment. Relevant sections are extracted and deduplicated before being passed downstream.

4. **AI Advisor** (`ai_advisor.py`) — The retrieved chunks, generated schedule, and any detected conflicts are assembled into a structured prompt and sent to LLaMA 3.3-70B via the Groq API. The model is instructed to use only the retrieved guidelines, stay under 200 words, explain the task ordering, flag timing concerns, and provide specific tips.

5. **Output and Human Review** — The schedule table and AI advice are displayed side by side. The owner marks tasks complete through the UI, and recurring tasks automatically advance their due dates.

---

## Setup Instructions

### Prerequisites

- Python 3.13+
- A [Groq API key](https://console.groq.com) (free tier is sufficient)

### Installation

```bash
# 1. Clone the repo
git clone https://github.com/Alonso-Lopez-1/applied-ai-system-project.git
cd applied-ai-system-project

# 2. Create and activate a virtual environment
python -m venv .venv
source .venv/bin/activate        # macOS/Linux
.venv\Scripts\activate           # Windows

# 3. Install dependencies
pip install -r requirements.txt

# 4. Copy the example env file and add your Groq API key
cp .env.example .env
# Then open .env and replace your_groq_api_key_here with your actual key
```

### Run the app

```bash
streamlit run app.py
```

### Run the tests

```bash
python -m pytest tests/ -v
```

---

## Sample Interactions

### Example 1: Dog with medication and exercise tasks

**Input:**
- Owner: Alex, available 7:00 to 9:00 AM
- Pet: Milo, 3-year-old dog
- Tasks: "Morning medication" (10 min, high priority, daily), "Morning walk" (30 min, medium priority, daily)

**Generated schedule:**
```
7:00 AM - Milo (dog, 3 yr): Morning medication - 10 min, high priority
7:10 AM - Milo (dog, 3 yr): Morning walk - 30 min, medium priority
```

**AI Advice (excerpt):**
> Tasks are ordered this way because high-priority tasks (medication) are scheduled first, followed by medium-priority tasks (morning walk). This ensures that essential health tasks are completed before other activities.
> A timing concern is that the morning walk is scheduled immediately after medication administration. According to the guidelines, it's recommended to wait at least 30 minutes after giving medication before beginning walks or active play, especially if the medication affects the pet's tolerance for exercise.
> Tips for today's care:
> Consider rescheduling the morning walk to 7:40 AM to allow for a 30-minute gap after medication administration.
> Provide a small amount of food with the medication to reduce stomach upset, if recommended by the veterinarian.
> After the walk, consider adding a feeding task, ensuring a 30-minute gap after the walk to reduce the risk of digestive discomfort.
>
> *Sources: General Medication Timing (medications.txt), Adult Dog Care (dogs.txt)*

---

### Example 2: Cat with grooming and play

**Input:**
- Owner: Sam, available 6:00 to 8:00 AM
- Pet: Luna, 5-year-old cat
- Tasks: "Play session" (15 min, medium, daily), "Brushing" (10 min, low, daily), "Breakfast" (5 min, high, daily)

**Generated schedule:**
```
6:00 AM - Luna (cat, 5 yr): Breakfast - 5 min, high priority
6:05 AM - Luna (cat, 5 yr): Play session - 15 min, medium priority
6:20 AM - Luna (cat, 5 yr): Brushing - 10 min, low priority
```

**AI Advice (excerpt):**
> The tasks are ordered with high-priority feeding first, followed by medium-priority play, and then low-priority brushing. This ordering logic prioritizes essential tasks that directly affect the pet's health, then fills the remaining time with tasks that support physical and mental well-being.

> A timing concern is that the play session is immediately after breakfast, which may not be ideal according to the guidelines. Feeding after play is generally safer and more natural for cats.

> Tips for today's care:

> Consider swapping the order of breakfast and play session to feed Luna after play, mimicking a natural hunt-then-eat pattern.
> Ensure that brushing is not rushed, as it should be a calm and gentle experience for Luna.
> Add a dental hygiene task, such as tooth brushing, after breakfast to support oral health.
>
> *Sources: Adult Cat Care (cats.txt), Grooming Placement (general_care.txt)*

---

### Example 3: Multi-pet with conflict detected

**Input:**
- Owner: Jordan, available 8:00 to 9:00 AM (60 min total)
- Pets: Rex (2-year-old dog), Whiskers (8-year-old cat)
- Tasks: Rex — "Walk" (40 min, medium, daily), "Feeding" (10 min, high, daily); Whiskers — "Medication" (10 min, high, daily), "Play" (20 min, medium, daily)
- Total task time: 80 min

**Conflict reported:** `Time overflow: 80 min of tasks vs 60 min available. 40 min of tasks could not be fit. 'Walk' for Rex (40 min) could not be scheduled — no window had enough remaining time.`

**AI Advice (excerpt):**
> Tasks are ordered with high-priority tasks (medication and feeding) first, followed by medium-priority tasks (play), as per the care guidelines. This ensures that essential health tasks are completed before less critical activities.
> Timing concerns include the potential for Whiskers' play session to be too close to her medication time, and Rex's feeding being immediately followed by potential exercise (if it were scheduled). According to the guidelines, it's recommended to wait 30 minutes after medication before starting play, and 30 minutes to 1 hour after eating before exercise.
> Tips for today's care:
> Consider rescheduling Whiskers' play session to at least 30 minutes after her medication to ensure she's not overexerting herself.
> Feed Rex and then wait at least 30 minutes before his walk (if it were scheduled) to reduce the risk of digestive discomfort.
> Prioritize Rex's walk for tomorrow or later in the day if possible, to ensure he gets his necessary exercise and doesn't miss out on important activity time.
>
> *Sources: Senior Cat Care (cats.txt), Multi-Pet Scheduling (general_care.txt)*

---

## Design Decisions

**Keyword-based retrieval over semantic search**
Semantic search (such as embedding-based vector retrieval) was considered but ruled out for this scope. The knowledge base is small (4 files, about 20 sections) and the retrieval signals are well-defined: species, age tier, and task title keywords. Keyword matching is deterministic, fast, requires no embedding model or vector store, and is fully transparent since you can read the retrieval logic directly in `rag.py`. The trade-off is that it will miss synonyms not in the keyword lists. A production system would benefit from semantic search for broader coverage.

**Groq and LLaMA 3.3-70B over OpenAI**
Groq's inference API is free-tier accessible with low latency, making it practical for a student project without incurring costs. LLaMA 3.3-70B performs well on structured instruction-following tasks like this one. The trade-off is that Groq's free tier has rate limits, and the model is not fine-tuned for veterinary advice.

**Grounding the LLM with retrieved context**
The AI advisor is explicitly instructed to use only the retrieved guidelines. This was a deliberate guardrail decision. Without grounding, the model would produce plausible-sounding but unverifiable advice. Including source citations in the output makes the system's reasoning auditable.

**Embedding scheduling rules in both code and the knowledge base**
Task constraint ordering (medications first, dogs eat before exercise, cats exercise before eating) is implemented both as Python logic in `_task_constraint_order()` and as natural language in `general_care.txt`. The code enforces the rules at scheduling time, and the knowledge base explains them to the LLM at advice time. The duplication is intentional since the two representations serve different consumers: the scheduling algorithm and the language model.

---

## Testing Summary

The test suite covers three modules across 25+ unit tests:

| File | Tests | Coverage focus |
|---|---|---|
| `test_pawpal.py` | 23 | Scheduling, conflict detection, recurrence, priority ordering, edge cases |
| `test_rag.py` | ~8 | Knowledge base loading, species and age retrieval, keyword-triggered sections |
| `test_ai_advisor.py` | ~4 | Prompt construction and owner and pet data inclusion |

**What worked well:** Core scheduling logic is thoroughly covered. Happy-path and edge-case tests both pass cleanly. RAG retrieval tests confirmed that species isolation works correctly and that age-tier mapping produces the right section keys across all boundary values.

**What did not work or showed limitations:** Weekly task scheduling is tied to `datetime.date.today()`, so test results for weekly recurrence vary depending on the day tests are run. This required careful test design to avoid brittle assertions. The Streamlit UI layer is not covered by automated tests, so interface correctness was verified manually. The AI advisor tests mock the API call, so prompt quality is verified structurally but not semantically.

**What was learned:** Writing tests for the RAG module revealed a subtle deduplication bug. When two pets of the same species and age tier were registered, the retriever returned duplicate chunks before the `seen` set was added. Writing tests first exposed this before it could produce noisy AI prompts.

---

## Reflection

Building PawPal+ made clear that the hardest part of an AI system is not the model call but deciding what information the model should and should not see. Designing the retrieval layer required explicit decisions about what "relevant context" means for this domain. Species matters, age tier matters, task type matters, and the number of pets matters. Each signal had to be encoded into the retrieval logic deliberately. The project also showed the value of grounding. Early prototype runs without retrieved context produced fluent but vague advice that could apply to any pet. Adding the knowledge base changed the output from "feed your pet consistently" to specific, schedule-aware guidance, though the system still has real limits, since the knowledge base only covers dogs and cats and the keyword retriever can miss sections when task titles use different wording than the predefined lists. The most surprising finding during testing was that the model occasionally ignored the retrieved guidelines and added advice from its general training data, which is why the prompt explicitly instructs it not to give veterinary diagnoses and ties every response to a cited source so users can trace where each recommendation came from.

This project also reinforced that knowing when not to over-engineer is itself a design skill. The greedy bin-packing scheduler works well for typical inputs but cannot reorder already-placed tasks to find a better global fit. A backtracking search would improve utilization but would add significant complexity for a problem that does not require it. Making that trade-off consciously, and being able to explain it, felt like the most practical lesson of the entire build. Working with AI tools throughout this project reinforced the same idea. Claude helpfully suggested separating the retrieval preview function from the main retrieve call to keep the UI responsive without redundant file reads. Its suggestion to use sentence embeddings for retrieval was less useful, since keyword matching solved the same problem with far less overhead.

---

## Demo Walkthrough

*[https://www.loom.com/share/64c868d5ef4c48afa8b1d9a29daaea81]*

---

## Screenshots

![PawPal App Screenshot 1](screenshots/pawpal_1.png)

![PawPal App Screenshot 2](screenshots/pawpal_2.png)

![PawPal App Screenshot 3](screenshots/pawpal_3.png)

![PawPal App Screenshot 4](screenshots/pawpal_4.png)
