"""AI advisor module: builds prompts and calls Claude for schedule analysis."""

import logging
import os

from groq import Groq
from dotenv import load_dotenv

load_dotenv()

logger = logging.getLogger(__name__)
if not logger.handlers:
    _fh = logging.FileHandler("pawpal.log")
    _fh.setFormatter(logging.Formatter("%(asctime)s %(levelname)s %(message)s"))
    logger.addHandler(_fh)
    logger.setLevel(logging.INFO)

_MODEL = "llama-3.3-70b-versatile"


def _mins_to_time(start_mins: int) -> str:
    """Convert integer minutes from midnight to a 12-hour time string."""
    hours = start_mins // 60
    mins = start_mins % 60
    period = "AM" if hours < 12 else "PM"
    display = hours % 12 or 12
    return f"{display}:{mins:02d} {period}"


def build_prompt(
    schedule_details: list,
    conflicts: list,
    retrieved_chunks: list,
    owner,
) -> str:
    """Construct the Claude prompt from schedule data, conflicts, and retrieved guidelines."""
    chunks_text = (
        "\n\n".join(c["text"] for c in retrieved_chunks)
        if retrieved_chunks
        else "No specific guidelines retrieved."
    )

    schedule_lines = []
    for pet, task, start_mins in schedule_details:
        schedule_lines.append(
            f"{_mins_to_time(start_mins)} — {pet.name} ({pet.species}, {pet.age} yr): "
            f"{task.title} — {task.duration_minutes} min, {task.priority} priority"
        )
    schedule_text = "\n".join(schedule_lines) if schedule_lines else "No tasks scheduled."

    conflicts_text = "\n".join(conflicts) if conflicts else "None detected."

    return f"""You are a helpful pet care advisor. Use ONLY the care guidelines below to analyze this schedule.
Do not give veterinary diagnoses. Keep your response under 200 words.

RETRIEVED CARE GUIDELINES:
{chunks_text}

TODAY'S SCHEDULE FOR {owner.name}:
{schedule_text}

SCHEDULING CONFLICTS:
{conflicts_text}

Please provide:
1. A brief explanation of why tasks are ordered this way
2. Any timing concerns based on the guidelines above
3. Two or three specific tips for today's care"""


def get_schedule_analysis(
    schedule_details: list,
    conflicts: list,
    retrieved_chunks: list,
    owner,
) -> str:
    """Call Claude to analyze the schedule and return personalized care advice."""
    if not schedule_details:
        return (
            "No scheduled tasks to analyze. "
            "Add tasks to your pets and generate a schedule to get AI care advice."
        )

    prompt = build_prompt(schedule_details, conflicts, retrieved_chunks, owner)

    logger.info(
        "Requesting analysis for %s: %d schedule entries, %d chunks retrieved",
        owner.name,
        len(schedule_details),
        len(retrieved_chunks),
    )

    try:
        client = Groq(api_key=os.getenv("GROQ_API_KEY"))
        message = client.chat.completions.create(
            model=_MODEL,
            max_tokens=512,
            messages=[{"role": "user", "content": prompt}],
        )
        response = message.choices[0].message.content
        logger.info(
            "Analysis complete for %s: %d chars returned",
            owner.name,
            len(response),
        )
        return response
    except Exception as exc:
        logger.error("Claude API call failed for %s: %s", owner.name, exc)
        return (
            "AI analysis is temporarily unavailable. "
            "Your schedule has been generated — please review the task order "
            "and any conflicts listed above."
        )
