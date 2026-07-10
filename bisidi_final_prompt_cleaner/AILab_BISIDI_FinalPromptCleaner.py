import re


FINAL_RE = re.compile(r"<FINAL_PROMPT>\s*([\s\S]*?)\s*</FINAL_PROMPT>", re.IGNORECASE)
THINK_RE = re.compile(r"<think[^>]*>[\s\S]*?</think>", re.IGNORECASE)
TAG_RE = re.compile(r"</?FINAL_PROMPT>|</?think[^>]*>", re.IGNORECASE)
PLANNING_RE = re.compile(
    r"\b(got it|let's|i need|i should|first,|wait,|the user wants|key points|check|analyze)\b",
    re.IGNORECASE,
)
RENDER_TERMS = (
    "professional",
    "render",
    "rendering",
    "realistic",
    "photorealistic",
    "architectural",
    "visualization",
    "visualisation",
)


def normalize(text):
    text = (text or "").replace("\r\n", "\n").replace("\r", "\n")
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def strip_prompt_tags(text):
    return TAG_RE.sub("", text or "").strip()


def best_candidate(text):
    text = normalize(text)
    if not text:
        return ""

    match = FINAL_RE.search(text)
    if match:
        return strip_prompt_tags(match.group(1))

    text = THINK_RE.sub("", text)
    if "</think>" in text.lower():
        text = re.split(r"</think\s*>", text, flags=re.IGNORECASE)[-1]
    text = strip_prompt_tags(text)
    text = normalize(text)

    start = re.search(r"(?i)\bedit the provided\b", text)
    if start:
        text = text[start.start():]
        text = re.split(r"\n\s*\n", text, maxsplit=1)[0]
        return normalize(text)

    paragraphs = [p.strip() for p in re.split(r"\n\s*\n", text) if p.strip()]
    for paragraph in reversed(paragraphs):
        if not PLANNING_RE.search(paragraph) and len(paragraph.split()) >= 12:
            return normalize(paragraph)

    sentences = re.split(r"(?<=[.!?])\s+", text)
    for sentence in reversed(sentences):
        if not PLANNING_RE.search(sentence) and len(sentence.split()) >= 12:
            return normalize(sentence)

    return normalize(text)


def final_clean(text, fallback_prompt):
    candidate = best_candidate(text)
    lower = candidate.lower()
    bad = (
        not candidate
        or len(candidate.split()) < 12
        or PLANNING_RE.search(candidate)
        or ("edit the provided" not in lower and not any(term in lower for term in ("render", "rendering", "realistic", "photorealistic", "architectural")))
    )
    if bad:
        candidate = (fallback_prompt or "").strip()

    candidate = strip_prompt_tags(candidate)
    candidate = normalize(candidate)
    if candidate:
        canonical = "Edit the provided CAD/BIM viewport screenshot into "
        candidate = re.sub(
            r"(?i)^edit\s+(?:the\s+)?(?:provided\s+)?(?:cad/bim|source|image|viewport|screenshot)(?:\s+viewport)?(?:\s+screenshot)?\s+(?:to|into)\s+",
            canonical,
            candidate,
            count=1,
        )
        candidate = re.sub(
            r"(?i)\binto\s+edit\s+(?:the\s+)?(?:provided\s+)?(?:cad/bim|source|image|viewport|screenshot)(?:\s+viewport)?(?:\s+screenshot)?\s+(?:to|into)?\s*",
            "into ",
            candidate,
            count=1,
        )
    if candidate and not candidate.lower().startswith("edit the provided"):
        candidate = "Edit the provided CAD/BIM viewport screenshot into " + candidate[0].lower() + candidate[1:]
    if candidate and not any(term in candidate.lower() for term in RENDER_TERMS):
        canonical = "Edit the provided CAD/BIM viewport screenshot into "
        if candidate.lower().startswith(canonical.lower()):
            tail = candidate[len(canonical):].strip()
            if tail:
                candidate = canonical + "a professional architectural render with " + tail[0].lower() + tail[1:]
            else:
                candidate = canonical + "a professional architectural render with preserved geometry, materials, lighting, and context."
        else:
            candidate = "Edit the provided CAD/BIM viewport screenshot into a professional architectural render with " + candidate[0].lower() + candidate[1:]
    words = candidate.split()
    if len(words) > 110:
        candidate = " ".join(words[:110]).rstrip(" ,;:-") + "."
    return candidate


class AILab_BISIDI_FinalPromptCleaner:
    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "text": ("STRING", {"forceInput": True, "multiline": True}),
                "fallback_prompt": ("STRING", {"default": "", "multiline": True}),
            }
        }

    RETURN_TYPES = ("STRING",)
    RETURN_NAMES = ("FINAL_PROMPT",)
    FUNCTION = "process"
    CATEGORY = "AILab/QwenVL"

    def process(self, text, fallback_prompt):
        return (final_clean(text, fallback_prompt),)


NODE_CLASS_MAPPINGS = {
    "AILab_BISIDI_FinalPromptCleaner": AILab_BISIDI_FinalPromptCleaner,
}

NODE_DISPLAY_NAME_MAPPINGS = {
    "AILab_BISIDI_FinalPromptCleaner": "BISIDI Final Prompt Cleaner",
}
