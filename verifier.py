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
    r"[\"'“”]?([A-Z]+)[\"'“”]?[\s.!?]*$"
)


def verify(ai_answer, ground_truth, task_type):
    """Return True only when the response contains one unambiguous answer."""
    ai = re.sub(r"\s+", " ", str(ai_answer)).strip().upper()
    truth = re.sub(r"\s+", " ", str(ground_truth)).strip().upper()
    if not ai or not truth or ai.startswith("ERROR:"):
        return False

    if task_type in ("bar_chart", "pie_chart"):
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

    return ai == truth
