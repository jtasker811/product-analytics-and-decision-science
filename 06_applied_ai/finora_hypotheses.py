"""Generate an interpretation from aggregate evidence only."""
import json
import re
from threading import Lock
from urllib.error import HTTPError
from urllib.request import Request, urlopen

QUESTIONS = [
    "What best explains the change, and what should we check first?",
    "What could undermine that explanation?",
    "What decision would you recommend to the product team?",
]
INSTRUCTIONS = """You are a product analyst reviewing simulated banking data.
Answer the selected question in under ninety words. Focus on the highlighted comparison.
The reader already sees the data. Do not repeat results, numbers, group shares or trends.
Use no digits or numbered lists. Call the First 30 days group new customers. Write two brief plain US English paragraphs.
Begin with 'Hypothesis' and suggest a specific plausible mechanism, clearly unverified.
Then 'Next check' with a comparison that could disprove it and the decision it informs.
Do not imply proof or that proposed checks have already happened."""
_lock = Lock()
_remaining = 30


class AnalysisError(ValueError):
    """Only fixed, public-safe messages may be shown to visitors."""


def generate(key, evidence, question):
    global _remaining
    if not key or question not in QUESTIONS:
        raise ValueError("Missing configuration or unsupported question")
    body = json.dumps(dict(model="gpt-4.1-mini", store=False, max_output_tokens=350,
                           instructions=INSTRUCTIONS, input=question+"\n"+evidence))
    req = Request("https://api.openai.com/v1/responses", data=body.encode(),
                  headers={"Authorization": "Bearer "+key, "Content-Type": "application/json"})
    with _lock:
        if _remaining <= 0:
            raise AnalysisError("The demo has reached its request limit.")
        _remaining -= 1
    try:
        with urlopen(req, timeout=25) as response:
            result = json.load(response)
    except HTTPError as exc:
        reason = {401: "API authentication failed.", 403: "API permission denied.",
                  404: "Model unavailable.", 429: "API usage or rate limit reached."}
        message = reason.get(exc.code, "The AI service declined the request.")
        raw = exc.read(4096)
        if b"api.responses.write" in raw:
            message = "The API key needs Responses write access."
        elif b"insufficient_quota" in raw:
            message = "API quota exhausted."
        raise AnalysisError(f"{message} (HTTP {exc.code})") from None
    answer = " ".join(c["text"] for item in result.get("output", [])
                      for c in item.get("content", []) if c.get("type") == "output_text").strip()
    if result.get("status") != "completed" or not answer:
        raise AnalysisError("The model returned an incomplete answer.")
    check = answer
    if "First 30 days" in evidence:
        check = re.sub(r"(?i)\bfirst 30[ -]days?\b", "new customer", check)
    if re.search(r"\d", check):
        raise AnalysisError("The answer was withheld because it included figures outside the calculated summary.")
    return answer
