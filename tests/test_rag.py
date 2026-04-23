"""
Tests for PawPal+ RAG retrieval module (no API calls required).
Run with: pytest tests/test_rag.py -v
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from pawpal_system import Pet, Task
from rag import load_docs, retrieve

KB_PATH = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "knowledge_base"))


def test_load_docs_finds_all_files():
    """load_docs() should return exactly 4 documents."""
    docs = load_docs(KB_PATH)
    assert len(docs) == 4, f"Expected 4 docs, got {len(docs)}: {list(docs.keys())}"


def test_load_docs_nonempty_content():
    """load_docs() should return non-empty content for every file."""
    docs = load_docs(KB_PATH)
    for filename, content in docs.items():
        assert content.strip(), f"{filename} loaded with empty content"


def test_retrieve_dog_gets_dog_content():
    """retrieve() should include content from dogs.txt for an adult dog."""
    docs = load_docs(KB_PATH)
    dog = Pet(name="Buddy", species="dog", age=3)
    chunks = retrieve([dog], [], docs)
    combined = "\n".join(chunks)
    # "bloat" appears only in dogs.txt ADULT section (age 3 maps to ADULT, no exercise tasks)
    assert "bloat" in combined, \
        "Adult dog retrieval should include dogs.txt ADULT content"


def test_retrieve_senior_dog_gets_senior_section():
    """retrieve() should pull the SENIOR section for a 9-year-old dog, not PUPPY."""
    docs = load_docs(KB_PATH)
    senior_dog = Pet(name="Rex", species="dog", age=9)
    chunks = retrieve([senior_dog], [], docs)
    combined = "\n".join(chunks)
    assert "SENIOR" in combined, \
        "9-year-old dog should receive the SENIOR section header"
    assert "growth plates" not in combined, \
        "9-year-old dog should not receive puppy-specific content ('growth plates')"


def test_retrieve_cat_does_not_get_dog_content():
    """retrieve() should not include dogs.txt content for a cat pet."""
    docs = load_docs(KB_PATH)
    cat = Pet(name="Luna", species="cat", age=4)
    chunks = retrieve([cat], [], docs)
    combined = "\n".join(chunks)
    # "growth plates" only appears in dogs.txt — never in cats.txt or general_care.txt
    assert "growth plates" not in combined, \
        "Cat retrieval should not contain dog-specific content ('growth plates')"


def test_retrieve_medication_task_gets_medication_content():
    """retrieve() should include medication guidelines when a medication task is present."""
    docs = load_docs(KB_PATH)
    dog = Pet(name="Max", species="dog", age=5)
    dog.add_task(Task(title="Give medication", duration_minutes=5, priority="high"))
    chunks = retrieve([dog], [], docs)
    combined = "\n".join(chunks)
    assert "GENERAL MEDICATION" in combined, \
        "A medication task should trigger the GENERAL MEDICATION TIMING section"


def test_retrieve_empty_schedule_returns_something():
    """retrieve() should return species-level content even with no tasks."""
    docs = load_docs(KB_PATH)
    dog = Pet(name="Buddy", species="dog", age=3)
    chunks = retrieve([dog], [], docs)
    assert len(chunks) > 0, \
        "retrieve() should return at least one chunk even with no tasks"
