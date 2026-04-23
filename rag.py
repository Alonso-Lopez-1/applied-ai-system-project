"""Keyword-based retrieval module for the PawPal+ knowledge base."""

import logging
from pathlib import Path

logger = logging.getLogger(__name__)


def load_docs(kb_path: str) -> dict:
    """Read all .txt files from kb_path and return {filename: content}."""
    docs = {}
    kb_dir = Path(kb_path)
    for txt_file in sorted(kb_dir.glob("*.txt")):
        docs[txt_file.name] = txt_file.read_text(encoding="utf-8")
    logger.debug("Loaded %d knowledge base documents from %s", len(docs), kb_path)
    return docs


def _extract_section(content: str, header_keyword: str) -> str:
    """Return text of the first [HEADER] section whose header contains header_keyword."""
    lines = content.split("\n")
    result = []
    in_section = False

    for line in lines:
        stripped = line.strip()
        is_header = stripped.startswith("[") and stripped.endswith("]")

        if is_header:
            if in_section:
                break
            if header_keyword.upper() in stripped.upper():
                in_section = True
                result.append(line)
        elif in_section:
            result.append(line)

    return "\n".join(result).strip()


def _age_section_key(species: str, age: int) -> str:
    """Map species + age to the section header keyword used in the knowledge base files."""
    if "dog" in species:
        if age < 2:
            return "PUPPY"
        return "ADULT" if age <= 7 else "SENIOR"
    if "cat" in species:
        if age < 2:
            return "KITTEN"
        return "ADULT" if age <= 10 else "SENIOR"
    return ""


def _age_section_label(species: str, key: str) -> str:
    """Return a human-readable label for a species/age knowledge base section."""
    labels = {
        ("dog", "PUPPY"): "Puppy Dog Care",
        ("dog", "ADULT"): "Adult Dog Care",
        ("dog", "SENIOR"): "Senior Dog Care",
        ("cat", "KITTEN"): "Kitten Care",
        ("cat", "ADULT"): "Adult Cat Care",
        ("cat", "SENIOR"): "Senior Cat Care",
    }
    for sp in ("dog", "cat"):
        if sp in species:
            return labels.get((sp, key), f"{species.capitalize()} Care")
    return f"{species.capitalize()} Care"


def _collect_task_titles(pets: list, schedule_details: list) -> list:
    """Extract lowercase task title strings from pet task lists and schedule_details."""
    titles = []
    for pet in pets:
        if hasattr(pet, "get_tasks"):
            for task in pet.get_tasks():
                if hasattr(task, "title"):
                    titles.append(task.title.lower())
    for item in schedule_details:
        if hasattr(item, "title"):
            titles.append(item.title.lower())
        elif hasattr(item, "task") and hasattr(item.task, "title"):
            titles.append(item.task.title.lower())
        elif isinstance(item, str):
            titles.append(item.lower())
    return titles


def retrieve(pets: list, schedule_details: list, docs: dict) -> list:
    """Return relevant knowledge base chunks with source metadata.

    Each chunk is a dict with keys:
        text    — the raw guideline text
        source  — the filename it came from (e.g. 'dogs.txt')
        section — human-readable section label (e.g. 'Puppy Dog Care')
    """
    chunks = []
    seen: set = set()

    def add_chunk(text: str, source: str, section: str) -> None:
        if text and text not in seen:
            seen.add(text)
            chunks.append({"text": text, "source": source, "section": section})

    general = docs.get("general_care.txt", "")
    meds = docs.get("medications.txt", "")

    add_chunk(_extract_section(general, "TASK ORDERING"), "general_care.txt", "Task Ordering")

    for pet in pets:
        species = getattr(pet, "species", "").lower()
        age = getattr(pet, "age", 0)
        key = _age_section_key(species, age)
        if not key:
            continue
        label = _age_section_label(species, key)
        if "dog" in species:
            add_chunk(_extract_section(docs.get("dogs.txt", ""), key), "dogs.txt", label)
        elif "cat" in species:
            add_chunk(_extract_section(docs.get("cats.txt", ""), key), "cats.txt", label)

    if len(pets) > 1:
        add_chunk(_extract_section(general, "MULTI-PET"), "general_care.txt", "Multi-Pet Scheduling")

    titles = _collect_task_titles(pets, schedule_details)
    all_text = " ".join(titles)

    med_kw = ("medic", "pill", "tablet", "dose", "injection")
    groom_kw = ("groom", "brush", "nail", "ear clean", "bath")
    exercise_kw = ("walk", "exercise", "run", "play", "training")
    enrich_kw = ("puzzle", "enrich", "stimul")

    if any(kw in all_text for kw in med_kw):
        add_chunk(_extract_section(meds, "GENERAL MEDICATION"), "medications.txt", "General Medication Timing")
        add_chunk(_extract_section(meds, "GIVING MEDICATIONS WITH FOOD"), "medications.txt", "Medications with Food")
        add_chunk(_extract_section(meds, "MORNING VERSUS EVENING"), "medications.txt", "Morning vs Evening Dosing")
        add_chunk(_extract_section(meds, "SPACING BETWEEN DOSES"), "medications.txt", "Dose Spacing")
        if any(kw in all_text for kw in exercise_kw):
            add_chunk(_extract_section(meds, "MEDICATIONS AND EXERCISE"), "medications.txt", "Medications & Exercise")

    if any(kw in all_text for kw in groom_kw):
        add_chunk(_extract_section(general, "GROOMING TASK PLACEMENT"), "general_care.txt", "Grooming Placement")

    if any(kw in all_text for kw in exercise_kw):
        add_chunk(_extract_section(general, "FEEDING BEFORE OR AFTER EXERCISE"), "general_care.txt", "Exercise & Feeding Timing")

    if any(kw in all_text for kw in enrich_kw):
        add_chunk(_extract_section(general, "ENRICHMENT AND MENTAL"), "general_care.txt", "Enrichment & Mental Stimulation")

    logger.debug("retrieve() returning %d chunks for %d pet(s)", len(chunks), len(pets))
    return chunks


def get_retrieval_preview(pets: list, schedule_details: list) -> list:
    """Return human-readable category labels for guidelines that will be retrieved.

    Runs the same keyword logic as retrieve() without loading docs, so it can
    be called cheaply to show the user a pre-analysis preview.
    """
    categories = []

    categories.append("Task Ordering")

    for pet in pets:
        species = getattr(pet, "species", "").lower()
        age = getattr(pet, "age", 0)
        key = _age_section_key(species, age)
        if not key:
            continue
        label = _age_section_label(species, key)
        if label not in categories:
            categories.append(label)

    if len(pets) > 1:
        categories.append("Multi-Pet Scheduling")

    titles = _collect_task_titles(pets, schedule_details)
    all_text = " ".join(titles)

    med_kw = ("medic", "pill", "tablet", "dose", "injection")
    groom_kw = ("groom", "brush", "nail", "ear clean", "bath")
    exercise_kw = ("walk", "exercise", "run", "play", "training")
    enrich_kw = ("puzzle", "enrich", "stimul")

    if any(kw in all_text for kw in med_kw):
        categories.append("Medication Timing")
        if any(kw in all_text for kw in exercise_kw):
            categories.append("Medications & Exercise")
    if any(kw in all_text for kw in groom_kw):
        categories.append("Grooming Placement")
    if any(kw in all_text for kw in exercise_kw):
        categories.append("Exercise & Feeding Timing")
    if any(kw in all_text for kw in enrich_kw):
        categories.append("Enrichment & Mental Stimulation")

    return categories
