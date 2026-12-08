"""Find medicine components in OCR text and look them up in the local database.

OCR often makes small mistakes (for example "Paracetarnol" instead of "Paracetamol"),
so names are compared with a similarity score instead of an exact match.
"""
import re
from difflib import SequenceMatcher

from config import FUZZY_MATCH_THRESHOLD

# Real medicines whose names look like names in the database (for example "ampicillin"
# vs "amoxicillin"). If OCR reads one of these exactly, it is never treated as a near-match,
# so a label is not reported as the wrong medicine. Add more names here if needed.
LOOKALIKE_MEDICINES = {
    "ampicillin", "cloxacillin", "flucloxacillin", "dicloxacillin",
    "clarithromycin", "roxithromycin", "erythromycin",
    "lansoprazole", "dexlansoprazole", "rabeprazole", "esomeprazole",
    "aceclofenac", "chymotrypsin", "bromhexine", "codeine",
}

STRENGTH_RE = re.compile(r"(\d+(?:[.,]\d+)?)\s*(mg|mcg|µg|g|ml|iu|%)(?![a-z])", re.IGNORECASE)


def _normalise(text):
    """Lowercase and keep only letters, digits and single spaces."""
    return re.sub(r"[^a-z0-9]+", " ", text.lower()).strip()


def _word_similarity(window_word, term_word):
    """Similarity of two single words (0 to 1)."""
    if window_word == term_word:
        return 1.0
    if window_word in LOOKALIKE_MEDICINES:
        return 0.0
    # A longer word that contains the name is a different medicine,
    # e.g. "levocetirizine" is not "cetirizine", "esomeprazole" is not "omeprazole".
    if term_word in window_word:
        return 0.0
    # Short words (like "bp", "ip", "sodium" parts) must match exactly.
    if len(term_word) < 6:
        return 0.0
    return SequenceMatcher(None, window_word, term_word).ratio()


def _similarity(window_words, term_words):
    """Every word of the name must be similar enough; the weakest word decides."""
    return min(_word_similarity(w, t) for w, t in zip(window_words, term_words))


def _search_terms(medicine):
    """All the names a medicine can appear under on a label."""
    terms = [medicine["name"]]
    terms += [a for a in re.split(r"[;,]", medicine.get("aliases") or "") if a.strip()]
    # Longer, more specific names first (e.g. "chlorpheniramine maleate" before "chlorpheniramine")
    return sorted({_normalise(t) for t in terms if _normalise(t)}, key=len, reverse=True)


def _find_in_line(term, words):
    """Return (score, end_index) of the best place `term` appears in a list of words."""
    term_words = term.split()
    n = len(term_words)
    best = (0.0, -1)
    for i in range(len(words) - n + 1):
        window = words[i:i + n]
        score = _similarity(window, term_words)
        if score == 1.0:
            return (1.0, i + n)
        if score > best[0]:
            best = (score, i + n)
    return best


def _words_with_positions(raw_line):
    """Split a line into normalised words, remembering where each word ends in the line."""
    return [(m.group(0), m.end()) for m in re.finditer(r"[a-z0-9]+", raw_line.lower())]


def _strength_after(raw_line, end_char):
    """Find a strength like '500 mg' written right after the component name on the same line."""
    tail = raw_line[end_char:end_char + 60]
    m = STRENGTH_RE.search(tail)
    if not m:
        return ""
    amount = m.group(1).replace(",", ".")
    unit = m.group(2).lower().replace("µg", "mcg")
    return f"{amount} {unit}"


def find_components(ocr_text, medicines):
    """Return a list of matched medicines found in the text, in the order they appear."""
    lines = [ln for ln in ocr_text.splitlines() if ln.strip()]
    found = {}
    for line_no, raw_line in enumerate(lines):
        positioned = _words_with_positions(raw_line)
        words = [w for w, _ in positioned]
        if not words:
            continue
        for med in medicines:
            # Try every spelling of this medicine and keep the best one.
            best_score, best_end = 0.0, -1
            for term in _search_terms(med):
                score, end_index = _find_in_line(term, words)
                if score > best_score:
                    best_score, best_end = score, end_index
                if score == 1.0:
                    break
            if best_score < FUZZY_MATCH_THRESHOLD:
                continue
            end_char = positioned[best_end - 1][1]
            strength = _strength_after(raw_line, end_char)
            previous = found.get(med["id"])
            # Keep the best reading. If the name appears more than once (for example in the
            # product title and again in the composition), prefer the line that gives a strength.
            better = (previous is None
                      or best_score > previous["score"]
                      or (best_score == previous["score"] and strength and not previous["strength"]))
            if better:
                found[med["id"]] = {
                    **med,
                    "score": round(best_score, 2),
                    "matched_text": raw_line.strip(),
                    "strength": strength,
                    "position": (line_no, end_char),
                }
    return sorted(found.values(), key=lambda m: m["position"])


def best_match(ocr_texts, medicines):
    """Pick the OCR text that finds the most components. Returns (text, components)."""
    def quality(components):
        # More components first, then more strengths read, then closer matches.
        return (len(components),
                sum(1 for c in components if c["strength"]),
                sum(c["score"] for c in components))

    best_text, best_components = "", []
    for text in ocr_texts:
        components = find_components(text, medicines)
        if not best_text or quality(components) > quality(best_components):
            best_text, best_components = text, components
    return best_text, best_components
