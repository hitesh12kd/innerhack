"""Strictly compare model answers with independently generated ground truth."""
import re


_LETTER_ANSWER = re.compile(
    r"^(?:(?:THE\s+)?ANSWER\s*(?:IS|:)\s*|OPTION\s+)?([A-E])[\s.!?]*$"
)
_COUNT_ANSWER = re.compile(
    r"^(?:(?:THE\s+)?ANSWER\s*(?:IS|:)\s*)?"
    r"(?:THERE\s+ARE\s+|I\s+COUNT\s+)?(\d+)"
    r"(?:\s+CIRCLES?)?[\s.!?]*$"
)
_WORD_ANSWER = re.compile(
    r"^(?:(?:THE\s+WORD\s+IS|THE\s+ANSWER\s+IS|ANSWER)\s*:?\s*)?"
    r"[\"']?([A-Z]+)[\"']?[\s.!?]*$"
)
_PAIR_ANSWER = re.compile(
    r"^(?:(?:THE\s+)?ANSWER\s*(?:IS|:)\s*)?([A-E])\s*(?:TO|[-–—])\s*([A-E])[\s.!?]*$"
)


def verify(ai_answer, ground_truth, task_type):
    """Return True only when the response contains one unambiguous answer."""
    ai = str(ai_answer).translate(str.maketrans({"“": '"', "”": '"', "‘": "'", "’": "'"}))
    ai = re.sub(r"\s+", " ", ai).strip().upper()
    truth = re.sub(r"\s+", " ", str(ground_truth)).strip().upper()
    if not ai or not truth or ai.startswith("ERROR:"):
        return False

    if task_type in ("bar_chart", "pie_chart", "spatial_relation"):
        match = _LETTER_ANSWER.fullmatch(ai)
        if not match:
            return False
        letter = match.group(1)
        allowed = "ABCDE" if task_type == "bar_chart" else "ABCD"
        return letter in allowed and letter == truth

    if task_type == "shape_count":
        match = _COUNT_ANSWER.fullmatch(ai)
        return bool(match and match.group(1) == truth)

    if task_type == "text_reading":
        match = _WORD_ANSWER.fullmatch(ai)
        return bool(match and match.group(1) == truth)

    if task_type == "line_chart":
        match = _PAIR_ANSWER.fullmatch(ai)
        return bool(match and f"{match.group(1)} TO {match.group(2)}" == truth.replace("-", " TO "))

    return ai == truth
