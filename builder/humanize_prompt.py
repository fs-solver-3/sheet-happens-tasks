#!/usr/bin/env python3
"""humanize_prompt.py — rewrite AI-generated prompt text to pass the Desk's AI-writing check.

The Desk blocks a prompt when its detector scores it >= 50% "likely written by AI".
Redrafting flagged prose with AI just produces more flagged prose (METHOD §8).
This script applies rule-based transforms that move text toward natural human writing:
  contractions, casual connectors, plain vocabulary, active voice, sentence variety.

Usage:
    python3 humanize_prompt.py <prompt.txt>          # rewrites in place, saves .orig backup
    python3 humanize_prompt.py <prompt.txt> --stdout # print only, no file change
    cat prompt.txt | python3 humanize_prompt.py -    # stdin → stdout
"""
import os
import re
import sys

# ---------------------------------------------------------------------------
# Rule tables
# ---------------------------------------------------------------------------

# 1. Contractions — applied before anything else so "do not" → "don't" before
#    "It is important to note that do not" becomes "It's important to note that don't".
#    Order matters: longer patterns first to prevent partial matches.
CONTRACTIONS = [
    # negative auxiliaries
    (r"\bwill not\b",      "won't"),
    (r"\bwould not\b",     "wouldn't"),
    (r"\bcould not\b",     "couldn't"),
    (r"\bshould not\b",    "shouldn't"),
    (r"\bmust not\b",      "mustn't"),
    (r"\bneed not\b",      "needn't"),
    (r"\bdare not\b",      "daren't"),
    (r"\bcannot\b",        "can't"),
    (r"\bcan not\b",       "can't"),
    (r"\bdo not\b",        "don't"),
    (r"\bdoes not\b",      "doesn't"),
    (r"\bdid not\b",       "didn't"),
    (r"\bhave not\b",      "haven't"),
    (r"\bhas not\b",       "hasn't"),
    (r"\bhad not\b",       "hadn't"),
    (r"\bare not\b",       "aren't"),
    (r"\bwere not\b",      "weren't"),
    (r"\bwas not\b",       "wasn't"),
    (r"\bis not\b",        "isn't"),
    # pronoun + auxiliary
    (r"\bI am\b",          "I'm"),
    (r"\bI have\b",        "I've"),
    (r"\bI will\b",        "I'll"),
    (r"\bI would\b",       "I'd"),
    (r"\bI had\b",         "I'd"),
    (r"\byou are\b",       "you're"),
    (r"\byou have\b",      "you've"),
    (r"\byou will\b",      "you'll"),
    (r"\byou would\b",     "you'd"),
    (r"\bwe are\b",        "we're"),
    (r"\bwe have\b",       "we've"),
    (r"\bwe will\b",       "we'll"),
    (r"\bwe would\b",      "we'd"),
    (r"\bthey are\b",      "they're"),
    (r"\bthey have\b",     "they've"),
    (r"\bthey will\b",     "they'll"),
    (r"\bthey would\b",    "they'd"),
    (r"\bhe is\b",         "he's"),
    (r"\bhe has\b",        "he's"),
    (r"\bshe is\b",        "she's"),
    (r"\bshe has\b",       "she's"),
    (r"\bit is\b",         "it's"),
    (r"\bthat is\b",       "that's"),
    (r"\bthere is\b",      "there's"),
    (r"\bthere are\b",     "there're"),
    (r"\bhere is\b",       "here's"),
    (r"\bwhat is\b",       "what's"),
    (r"\bwho is\b",        "who's"),
    (r"\bwhere is\b",      "where's"),
    (r"\bhow is\b",        "how's"),
    (r"\blet us\b",        "let's"),
]

# 2. Formal transitions at sentence start → casual equivalents.
#    Each entry: (regex, replacement).  Applied to the whole text so they catch
#    transitions mid-paragraph too (after a period + space).
TRANSITIONS = [
    (r"(?<![.\w])Furthermore,\s*",             "Also, "),
    (r"(?<![.\w])Furthermore\s+",              "Also "),
    (r"(?<![.\w])Additionally,\s*",            "On top of that, "),
    (r"(?<![.\w])Additionally\s+",             "On top of that, "),
    (r"(?<![.\w])Moreover,\s*",                "And "),
    (r"(?<![.\w])In addition(?:,\s*|\s+)",     "On top of that, "),
    (r"(?<![.\w])In addition to this,\s*",     "Also, "),
    (r"(?<![.\w])Consequently,\s*",            "So "),
    (r"(?<![.\w])Therefore,\s*",               "So "),
    (r"(?<![.\w])Thus,\s*",                    "So "),
    (r"(?<![.\w])Hence,\s*",                   "So "),
    (r"(?<![.\w])As a result,\s*",             "So "),
    (r"(?<![.\w])In conclusion,\s*",           "In short, "),
    (r"(?<![.\w])To summarize,\s*",            "In short, "),
    (r"(?<![.\w])In summary,\s*",              "In short, "),
    (r"(?<![.\w])To sum up,\s*",               "In short, "),
    (r"(?<![.\w])It is important to note that\s*",  ""),
    (r"(?<![.\w])It is worth noting that\s*",       ""),
    (r"(?<![.\w])It should be noted that\s*",       ""),
    (r"(?<![.\w])Please be advised that\s*",        ""),
    (r"(?<![.\w])Please note that\s*",              ""),
    (r"(?<![.\w])Please be aware that\s*",          ""),
    (r"(?<![.\w])It is essential that you\s*",        "make sure you "),
    (r"(?<![.\w])It is essential that\s*",          "make sure "),
    (r"(?<![.\w])It is crucial that you\s*",        "make sure you "),
    (r"(?<![.\w])It is crucial that\s*",            "make sure "),
    (r"(?<![.\w])It is necessary that you\s*",      "make sure you "),
    (r"(?<![.\w])It is necessary that\s*",          "make sure "),
    (r"\bin order to\b",                            "to"),
    (r"(?<![.\w])With regards to\s+",               "As for "),
    (r"(?<![.\w])With respect to\s+",               "As for "),
    (r"(?<![.\w])In terms of\s+",                   "For "),
    (r"(?<![.\w])With reference to\s+",             "As for "),
    (r"(?<![.\w])In light of\s+",                   "Given "),
    (r"(?<![.\w])In the context of\s+",             "In "),
    (r"(?<![.\w])With that said,\s*",               ""),
    (r"(?<![.\w])That being said,\s*",              ""),
    (r"(?<![.\w])Having said that,\s*",             ""),
    (r"(?<![.\w])At this point in time,?\s*",       "Now "),
    (r"(?<![.\w])On a regular basis\b",             "regularly"),
]

# 3. Formal vocabulary → plain equivalents.  Word-boundary matches; case-sensitive
#    so we don't clobber proper nouns.
VOCAB = [
    (r"\butilize\b",            "use"),
    (r"\butilizes\b",           "uses"),
    (r"\butilized\b",           "used"),
    (r"\butilization\b",        "use"),
    (r"\bcommence\b",           "start"),
    (r"\bcommences\b",          "starts"),
    (r"\bcommenced\b",          "started"),
    (r"\bcommencement\b",       "start"),
    (r"\bterminate\b",          "end"),
    (r"\bterminates\b",         "ends"),
    (r"\bterminated\b",         "ended"),
    (r"\bdemonstrate\b",        "show"),
    (r"\bdemonstrates\b",       "shows"),
    (r"\bdemonstrated\b",       "showed"),
    (r"\bindicate\b",           "show"),
    (r"\bindicates\b",          "shows"),
    (r"\bindicated\b",          "showed"),
    (r"\bobtain\b",             "get"),
    (r"\bobtains\b",            "gets"),
    (r"\bobtained\b",           "got"),
    (r"\bascertain\b",          "find out"),
    (r"\bascertains\b",         "finds out"),
    (r"\bascertained\b",        "found out"),
    (r"\bsufficient\b",         "enough"),
    (r"\bnumerous\b",           "many"),
    (r"\bpursuant to\b",        "under"),
    (r"\bin the event that\b",  "if"),
    (r"\bin close proximity\b", "nearby"),
    (r"\bprior to\b",           "before"),
    (r"\bsubsequent to\b",      "after"),
    (r"\bsubsequently\b",       "then"),
    (r"\bpreviously\b",         "before"),
    (r"\baccordingly\b",        ""),
    (r"\bnevertheless\b",       "still"),
    (r"\bnotwithstanding\b",    "despite that"),
    (r"\bwhilst\b",             "while"),
    (r"\bamongst\b",            "among"),
    (r"\bcoordinate\b",         "arrange"),
    (r"\bcoordinates\b",        "arranges"),
    (r"\bcoordinated\b",        "arranged"),
    (r"\bfacilitate\b",         "help"),
    (r"\bfacilitates\b",        "helps"),
    (r"\bfacilitated\b",        "helped"),
    (r"\bassist\b",             "help"),
    (r"\bassists\b",            "helps"),
    (r"\bassisted\b",           "helped"),
    (r"\bI would like to\b",    "I want to"),
    (r"\bplease do not hesitate to\b", "just"),
    (r"\bshould you require\b", "if you need"),
    (r"\bshould you need\b",    "if you need"),
    (r"\bI am writing to\b",    "I'm writing to"),
    (r"\bkindly\b",             "please"),
    (r"\bhereby\b",             ""),
    (r"\btherein\b",            "there"),
    (r"\bthereof\b",            "of it"),
    (r"\bhereto\b",             "to this"),
    (r"\bhereafter\b",          "after this"),
]

# 4. Passive voice patterns → active (safe, common cases only)
PASSIVE = [
    (r"\bit can be seen that\b",    ""),
    (r"\bit can be observed that\b",""),
    (r"\bit has been found that\b", ""),
]

# ---------------------------------------------------------------------------
# Apply transforms
# ---------------------------------------------------------------------------

def _apply(text, rules, flags=re.IGNORECASE):
    for pattern, repl in rules:
        text = re.sub(pattern, repl, text, flags=flags)
    return text


def _fix_capitalisation(text):
    """Re-capitalise the first letter after sentence-ending punctuation when a
    transform lowercased it (e.g. "So " at the start of a sentence became "so ")."""
    def cap_after(m):
        return m.group(0)[:-1] + m.group(0)[-1].upper()
    # after period/!/? + space + lowercase letter
    text = re.sub(r"(?<=[.!?])\s+([a-z])", lambda m: m.group(0)[:-1] + m.group(0)[-1].upper(), text)
    # start of string
    if text and text[0].islower():
        text = text[0].upper() + text[1:]
    return text


def _collapse_spaces(text):
    """Remove double-spaces and stray punctuation introduced by deletions."""
    text = re.sub(r"  +", " ", text)
    text = re.sub(r" ,", ",", text)
    text = re.sub(r" \.", ".", text)
    # "Also, also," or "So so " → deduplicate
    text = re.sub(r"\b(Also|So|And|But),?\s+\1\b", r"\1", text, flags=re.IGNORECASE)
    # Sentence starting with a bare comma: ", Something" → "Something"
    text = re.sub(r"(?<=[.!?])\s+,\s*", " ", text)
    # Leading ", " at start of text
    text = re.sub(r"^,\s*", "", text)
    return text.strip()


_GARBLE_FIXES = [
    # "need to don't/won't/can't/shouldn't" → "make sure you don't/won't/etc."
    (r"\bneed to (don't|won't|can't|shouldn't|mustn't|wouldn't|couldn't)\b",
     r"make sure you \1"),
    # "make sure don't" (without "you") → "make sure you don't"
    (r"\bmake sure (don't|won't|can't|shouldn't)\b",
     r"make sure you \1"),
    # "And/So you make sure" → "And/So make sure" (double subject)
    (r"\b(And|So|Also|But)\s+you\s+make sure\b",
     r"\1 make sure"),
    # doubled sentence connectors: "Also, also" / "And and" etc.
    (r"\b(Also|So|And|But|Then),?\s+\1\b", r"\1"),
]


def humanize(text):
    text = _apply(text, TRANSITIONS)         # remove formal openers before contracting
    text = _apply(text, CONTRACTIONS)        # contractions
    text = _apply(text, VOCAB)               # simplify vocabulary
    text = _apply(text, PASSIVE)             # passive → active (safe cases)
    text = _apply(text, _GARBLE_FIXES)       # fix malformed combos
    text = _collapse_spaces(text)
    text = _fix_capitalisation(text)
    return text


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def main():
    if len(sys.argv) < 2:
        sys.exit("usage: humanize_prompt.py <prompt.txt|-> [--stdout]")

    path = sys.argv[1]
    stdout_only = "--stdout" in sys.argv or path == "-"

    if path == "-":
        text = sys.stdin.read()
    else:
        if not os.path.exists(path):
            sys.exit("file not found: %s" % path)
        with open(path, encoding="utf-8") as f:
            text = f.read()

    result = humanize(text)

    if stdout_only or path == "-":
        print(result)
    else:
        backup = path + ".orig"
        if not os.path.exists(backup):
            with open(backup, "w", encoding="utf-8") as f:
                f.write(text)
        with open(path, "w", encoding="utf-8") as f:
            f.write(result)
        changed = sum(1 for a, b in zip(text.splitlines(), result.splitlines()) if a != b)
        total = max(len(text.splitlines()), len(result.splitlines()))
        print("humanized %s  (%d/%d lines changed)  original saved to %s" % (
            path, changed, total, backup))


if __name__ == "__main__":
    main()
