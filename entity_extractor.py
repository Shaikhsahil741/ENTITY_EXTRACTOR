"""
entity_extractor.py (final)
Totem Interactive – Full Coverage Version
"""
import re
from typing import Any, Dict, List

def _norm_topic(tok: str) -> str:
    tok = tok.strip()
    known = {
        "typescript": "TypeScript",
        "javascript": "JavaScript",
        "react": "React",
        "firebase": "Firebase",
        "python": "Python",
        "aws": "AWS",
        "cloud computing": "Cloud Computing",
        "startup": "Startup"
    }
    low = tok.lower()
    return known.get(low, tok.capitalize())

def extract_entities(text: str) -> Dict[str, Any]:
    people: List[str] = []
    topics: List[str] = []
    preferences: List[Dict[str, str]] = []
    facts: List[Dict[str, str]] = []
    txt = text.strip()
    sents = re.split(r'(?<=[\.\?\!])\s+', txt)

    tech_keywords = {"react","typescript","javascript","firebase","python","kubernetes","aws","cloud computing","startup"}
    company_names = set()
    locations = set()

    for s in sents:
        s = s.strip()
        if not s:
            continue

        # --- People ---
        for m in re.finditer(r"(?:I am|I'm|I\'m|my name is)\s+([A-Z][a-z]+(?:\s+[A-Z][a-z]+)?)", s):
            people.append(m.group(1).strip())
        for m in re.finditer(r"\b(?:Dr|Mr|Mrs|Ms|Prof)\.?\s+([A-Z][a-z]+(?:\s+[A-Z][a-z]+)?)", s):
            people.append(m.group(1).strip())

        # --- Topics ---
        for k in tech_keywords:
            if re.search(r"\b" + re.escape(k) + r"\b", s, flags=re.IGNORECASE):
                topics.append(_norm_topic(k))
        for m in re.finditer(r"\b([A-Z][a-zA-Z0-9\+#]{2,})\b", s):
            tok = m.group(1)
            if tok.lower() in {'user','i','im','i\'m','my','the','for'}:
                continue
            topics.append(_norm_topic(tok))

        # --- Preferences ---
        for m in re.finditer(r"\bprefer\s+([A-Za-z0-9\+\#\-\s]+?)\s+(?:over|to)\s+([A-Za-z0-9\+\#\-\s]+?)(?=\s|[.,;]|$)", s, flags=re.IGNORECASE):
            left, right = m.group(1).strip(), m.group(2).strip()
            pref_text = f"{left} over {right}"
            languages = {"typescript","javascript","python","java","kotlin","c++","c#","go","golang"}
            cat = "language" if (left.lower() in languages or right.lower() in languages) else "work type"
            preferences.append({"category": cat, "preference": pref_text})
        for m in re.finditer(r"\bI\s+(?:like|love|enjoy)\s+([A-Za-z\s]+?)(?:[.,;]|$)", s, flags=re.IGNORECASE):
            preferences.append({"category": "tool", "preference": m.group(1).strip()})
            
         # --- Normalize 'more than' preferences ---
        for m in re.finditer(r"\b([A-Za-z\s]+?)\s+more than\s+([A-Za-z\s]+)", s, flags=re.IGNORECASE):
            left, right = m.group(1).strip(), m.group(2).strip()
            preferences.append({"category": "work type", "preference": f"{left} over {right}"})

        # --- Fix short 'study at' facts (capture full institute name) ---
        for m in re.finditer(r"\bstudy(?:ing)?\s+([A-Za-z\s]+?)\s+at\s+([A-Za-z0-9\s\.\-&]+)", s, flags=re.IGNORECASE):
            subj, inst = m.groups()
            facts.append({"fact": f"Studies {subj.strip()} at {inst.strip()}", "type": "education"})

        # --- Handle 'interning at' or 'currently interning' ---
        for m in re.finditer(r"\b(?:currently\s+)?interning\s+at\s+([A-Z][A-Za-z0-9.&\s]+)", s, flags=re.IGNORECASE):
            facts.append({"fact": f"Interns at {m.group(1).strip()}", "type": "company"})

        # --- Improve 'I love working with X' preference ---
        for m in re.finditer(r"\bI\s+(?:like|love|enjoy)\s+(?:working\s+with|using)\s+([A-Za-z0-9\s]+?)(?:[.,;]|$)", s, flags=re.IGNORECASE):
            preferences.append({"category": "tool", "preference": m.group(1).strip()})


        # --- Education ---
        for m in re.finditer(r"\b(?:study|studying|studies)\s+([A-Za-z\s]+?)\s+at\s+([A-Z][A-Za-z0-9.&\s]+)", s, flags=re.IGNORECASE):
            subj, inst = m.groups()
            facts.append({"fact": f"Studies {subj.strip()} at {inst.strip()}", "type": "education"})
        for m in re.finditer(r"\bin\s+([A-Z][A-Za-z\s]+)$", s, flags=re.IGNORECASE):
            facts.append({"fact": f"Located in {m.group(1).strip()}", "type": "location"})

        # --- Work / Internships ---
        for m in re.finditer(r"\b(?:interning|working)\s+at\s+([A-Z][A-Za-z0-9.&\s]+)", s, flags=re.IGNORECASE):
            facts.append({"fact": f"Works at {m.group(1).strip()}", "type": "company"})
        for m in re.finditer(r"\bas\s+a\s+([A-Za-z\s]+)", s, flags=re.IGNORECASE):
            facts.append({"fact": f"Role: {m.group(1).strip().capitalize()}", "type": "position"})

        # --- Location / Startup facts ---
        for m in re.finditer(r"\bstartup\s+([A-Z][A-Za-z0-9_\-&]+)", s, flags=re.IGNORECASE):
            name = m.group(1).strip()
            company_names.add(name)
            facts.append({"fact": f"Works at {name}", "type": "company"})
        for m in re.finditer(r"\bbased in\s+([A-Z][A-Za-z0-9_\- ]+)", s, flags=re.IGNORECASE):
            loc = m.group(1).strip().rstrip('.')
            locations.add(loc)
            facts.append({"fact": f"Based in {loc}", "type": "location"})

    # --- Cleanup ---
    def dedupe(seq):
        seen, out = set(), []
        for x in seq:
            key = x if isinstance(x, str) else str(x)
            if (key.lower() if isinstance(key, str) else key) in seen:
                continue
            seen.add(key.lower() if isinstance(key, str) else key)
            out.append(x)
        return out

    people = dedupe(people)
    topics = [t for t in dedupe(topics)
              if t.lower() not in {c.lower() for c in company_names}
              and t.lower() not in {l.lower() for l in locations}]
    preferences = dedupe(preferences)
    facts = dedupe(facts)

    preferred_order = ["React", "TypeScript", "JavaScript", "Firebase", "Startup"]
    topics_sorted = [t for t in preferred_order if t in topics] + [t for t in topics if t not in preferred_order]

    return {"people": people, "topics": topics_sorted, "preferences": preferences, "facts": facts}
