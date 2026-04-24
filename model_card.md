# Model Card: PawPal+ Care Advisor

---

## 1. Model Name

PawPal+ Care Advisor 1.0

---

## 2. Intended Use

PawPal+ is designed to help busy pet owners plan and track daily care tasks across multiple pets. It generates personalized scheduling advice grounded in veterinary care guidelines for dogs and cats.

The system assumes the user has at least one registered pet with a known species and age, and has entered care tasks with titles, durations, and priorities. It is intended for real users managing daily pet care routines, though it was built and evaluated in a classroom context and should not replace professional veterinary guidance.

---

## 3. How the Model Works

When the owner generates a schedule, the system first runs a constraint-based scheduling algorithm that places tasks into available time windows based on priority, species-specific ordering rules, and task duration. Once the schedule is built, the system retrieves relevant sections from its knowledge base by matching each pet's species and age to a corresponding section and by scanning task titles for keywords related to medication, grooming, exercise, and enrichment. The retrieved text, the full schedule, and any detected conflicts are then assembled into a structured prompt and sent to LLaMA 3.3-70B via the Groq API. The model is instructed to use only the retrieved guidelines, stay under 200 words, and cite its sources in the response.

---

## 4. Data

The system uses a hand-curated knowledge base of four plain text files stored in the `knowledge_base/` directory.

- `dogs.txt` covers puppy, adult, and senior dog care guidelines
- `cats.txt` covers kitten, adult, and senior cat care guidelines
- `general_care.txt` covers cross-species scheduling rules, feeding and exercise timing, grooming placement, enrichment windows, and multi-pet coordination
- `medications.txt` covers general medication timing, dosing frequency, food interactions, and exercise spacing

The knowledge base only covers dogs and cats. Species like rabbits, birds, or reptiles receive no species-specific guidance. The guidelines reflect general veterinary best practices and do not account for specific breeds, individual health conditions, or regional care differences.

---

## 5. Strengths

The system performs well for standard single-pet and multi-pet scenarios involving dogs and cats. Species and age-aware retrieval means a 1-year-old puppy and a 9-year-old senior dog receive different guidance even when their task lists are identical. The scheduling algorithm reliably places high-priority tasks first and respects species-specific ordering rules without requiring the user to know those rules.

Grounding the LLM with retrieved guidelines produces more specific and useful advice than prompting the model without context. The source citations in every response let users verify where each recommendation came from, which makes the system more trustworthy than a plain chatbot.

---

## 6. Limitations and Bias

The knowledge base only covers dogs and cats. Owners of other species will receive general scheduling advice with no species-specific context. The keyword-based retriever can also miss relevant sections when task titles use synonyms or phrasing outside the predefined keyword lists. For example, a task titled "physical therapy" would not trigger the exercise retrieval logic even though the guidelines would be relevant. The general guidelines in the knowledge base may not apply to pets with specific medical conditions, dietary restrictions, or behavioral needs. The system cannot account for individual variation.

---

## 7. Evaluation

The test suite covers three modules across 25+ unit tests. `test_pawpal.py` verifies scheduling correctness, conflict detection, recurring task advancement, and priority ordering. `test_rag.py` verifies that species isolation works correctly, that age-tier mapping produces the right section keys, and that keyword-triggered retrieval returns the expected sections. `test_ai_advisor.py` verifies that prompts are constructed with the correct owner and pet data.

Testing confirmed that a dog query does not pull cat sections and that boundary values for age tiers are handled correctly. The most surprising finding was that the model occasionally generated advice outside the retrieved guidelines even when explicitly instructed not to. This was discovered through manual review of outputs during development rather than through automated tests, since the AI advisor tests mock the API call and only verify prompt structure. The Streamlit UI was not covered by automated tests and was verified manually across several scenarios.

---

## 8. Future Work

The most impactful improvement would be expanding the knowledge base to cover additional species such as rabbits, birds, and reptiles. This would make the system useful to a much wider range of pet owners.

Replacing keyword-based retrieval with semantic search using sentence embeddings would allow the system to match guidelines based on meaning rather than exact phrasing. This would reduce missed retrievals when task titles use synonyms.

---

## 9. Personal Reflection

Building PawPal+ changed how I think about AI systems. Before this project, I assumed the hardest part would be writing the code or getting the model to respond correctly. The real challenge was designing the retrieval layer and deciding exactly what information the model should and should not see. Every signal in the knowledge base had to be encoded deliberately, and getting that wrong meant the model either gave irrelevant advice or confidently made things up. Seeing the difference between a grounded response and an ungrounded one in actual test runs made that lesson very concrete.

The project also made me more skeptical of AI output in general. Working with AI tools like Claude throughout this project was genuinely useful for structuring code and exploring design options, but I learned that suggestions need to be evaluated critically. The sentence-embedding retrieval suggestion sounded reasonable but would have added significant complexity for a problem that a few keyword lists already handled. Knowing when to push back on an AI suggestion turned out to be just as important as knowing when to follow one.
