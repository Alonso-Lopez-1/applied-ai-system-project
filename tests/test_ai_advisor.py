"""
Tests for PawPal+ AI advisor prompt building (no API calls required).
Run with: pytest tests/test_ai_advisor.py -v
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from pawpal_system import Owner, Pet, Task
from ai_advisor import build_prompt


def test_build_prompt_contains_owner_name():
    """build_prompt() output should contain the owner's name."""
    owner = Owner("Jordan", [(600, 800)])
    pet = Pet(name="Buddy", species="dog", age=3)
    task = Task(title="Morning walk", duration_minutes=20, priority="high")
    prompt = build_prompt([(pet, task, 360)], [], ["Some care guideline."], owner)
    assert "Jordan" in prompt, "Prompt should contain the owner's name"


def test_build_prompt_contains_pet_name():
    """build_prompt() output should contain the pet's name."""
    owner = Owner("Jordan", [(600, 800)])
    pet = Pet(name="Buddy", species="dog", age=3)
    task = Task(title="Morning walk", duration_minutes=20, priority="high")
    prompt = build_prompt([(pet, task, 360)], [], ["Some care guideline."], owner)
    assert "Buddy" in prompt, "Prompt should contain the pet's name"
