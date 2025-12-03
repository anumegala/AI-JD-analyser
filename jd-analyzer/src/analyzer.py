
import re
from typing import List, Dict, Tuple
from collections import Counter

import spacy
from fuzzywuzzy import fuzz

from skills_db import SKILLS, SKILL_ALIASES, SKILL_WEIGHTS, SKILL_CATEGORIES

def _load_spacy():
    try:
        return spacy.load("en_core_web_sm")
    except OSError as e:
        raise RuntimeError("SpaCy model 'en_core_web_sm' not found. Run: python -m spacy download en_core_web_sm") from e

nlp = _load_spacy()

def normalize(s: str) -> str:
    return re.sub(r"\s+", " ", s.strip().lower())

def _alias_map() -> Dict[str, str]:
    m = {}
    for can in SKILLS:
        m[normalize(can)] = can
        for a in SKILL_ALIASES.get(can, []):
            m[normalize(a)] = can
    return m

ALIAS_TO_CANON = _alias_map()

def _generate_candidates(text: str) -> List[str]:
    doc = nlp(text.lower())
    cands = set()

    for t in doc:
        if t.is_stop or t.is_punct or t.is_space:
            continue
        cands.add(t.text)
        cands.add(t.lemma_)

    tokens = [t.text for t in doc if not (t.is_punct or t.is_space)]
    for i in range(len(tokens)):
        for n in (2,3):
            if i+n <= len(tokens):
                cands.add(" ".join(tokens[i:i+n]))

    for nc in doc.noun_chunks:
        cands.add(nc.text)

    return [normalize(c) for c in cands]

def extract_skills_from_jd(text: str) -> List[Dict]:
    text_norm = normalize(text)
    cands = _generate_candidates(text_norm)

    counts = Counter()
    for c in cands:
        if c in ALIAS_TO_CANON:
            counts[ALIAS_TO_CANON[c]] += 1

    for alias, can in ALIAS_TO_CANON.items():
        if can in counts:
            continue
        for cand in cands:
            if fuzz.partial_ratio(alias, cand) >= 88:
                counts[can] += 1
                break

    results = []
    for name, cnt in counts.items():
        results.append({
            "name": name,
            "count": int(cnt),
            "weight": float(SKILL_WEIGHTS.get(name, 1.0)),
            "category": SKILL_CATEGORIES.get(name, "other")
        })

    results.sort(key=lambda d: (d["count"]*d["weight"], d["name"]), reverse=True)
    return results

def _canonicalize_user_skills(user_skills: List[str]) -> List[str]:
    out = set()
    for s in user_skills:
        s = normalize(s)
        if s in ALIAS_TO_CANON:
            out.add(ALIAS_TO_CANON[s])
        else:
            best = None
            best_sc = 0
            for alias, can in ALIAS_TO_CANON.items():
                sc = fuzz.partial_ratio(s, alias)
                if sc > best_sc:
                    best_sc, best = sc, can
            if best_sc >= 88 and best:
                out.add(best)
            else:
                out.add(s)
    return sorted(out)

def compare_with_resume(jd_skills: List[Dict], resume_skills: List[str]) -> Dict:
    can_resume = set(_canonicalize_user_skills(resume_skills))

    required = [s["name"] for s in jd_skills]
    weights = {s["name"]: s["weight"] for s in jd_skills}

    matched = [s for s in required if s in can_resume]
    missing = [s for s in required if s not in can_resume]

    total_w = sum(weights.get(s, 1.0) for s in required) or 1.0
    got_w = sum(weights.get(s, 1.0) for s in matched)
    score = round(100.0 * got_w / total_w, 2)

    return {
        "match_score": score,
        "matched": matched,
        "missing": missing,
        "required": required
    }

def improvement_suggestions(missing: List[str]) -> Dict[str, str]:
    tips = {}
    for m in missing:
        if m == "rest api":
            tips[m] = "Revise HTTP verbs/status codes, build 2 CRUD endpoints (list/create) in Django/Flask/FastAPI."
        elif m == "django":
            tips[m] = "Build a small app with Models, Views, URLs; add one REST API and JWT auth later."
        elif m == "sql":
            tips[m] = "Practice SELECT-JOIN-GROUP BY; write 5 queries on sample tables (employees, sales)."
        elif m == "git":
            tips[m] = "Daily: init, branch, commit, merge, rebase basics; push to GitHub."
        elif m == "docker":
            tips[m] = "Containerize a simple API; write a minimal Dockerfile and run locally."
        else:
            tips[m] = f"Spend 1-2 days on fundamentals and build a mini-demo using {m}."
    return tips
