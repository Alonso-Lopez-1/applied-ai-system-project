```mermaid
flowchart TD
    USER["👤 User Input\nOwner / Pets / Tasks"]

    SCHED["⚙️ Constraint-Based Scheduler\npawpal_system.py\nFilter → Sort → Bin-Pack → Detect Conflicts"]

    subgraph RAG["🔍 RAG Pipeline"]
        KB["📚 Knowledge Base\ndogs.txt · cats.txt\ngeneral_care.txt · medications.txt"]
        RET["Keyword Retriever\nrag.py\nSpecies + Age + Task Type → Chunks"]
        KB --> RET
    end

    LLM["🤖 AI Advisor\nai_advisor.py\nLLaMA 3.3-70B via Groq API"]

    OUT["📋 Schedule Table + AI Care Advice\nwith source citations"]

    HUMAN["👤 Human Review\nMark tasks done · Recurrence tracking"]

    TEST["🧪 Test Suite\ntests/\n25+ unit tests across Scheduling · RAG · Prompts"]

    USER --> SCHED
    SCHED -->|"schedule + conflicts"| RET
    SCHED -->|"schedule + conflicts"| LLM
    RET -->|"retrieved chunks"| LLM
    LLM --> OUT --> HUMAN

    TEST -. "validates" .-> SCHED
    TEST -. "validates" .-> RAG
    TEST -. "validates" .-> LLM
```
