"""Split an IAST/ISO-15919-style transliteration of a Sinhala/Brahmi inscription into aksharas.

One akshara = one written glyph cluster: (consonant cluster) + vowel, or an independent vowel.
For the dataset an akshara maps to   letter   = its first consonant (or the independent vowel)
                                      modifier = vowel sign (none for inherent 'a'), or 'conjunct'
Editorial marks are handled: [x] = restored/uncertain (kept, flagged uncertain), (x) = editorial
addition (dropped), hyphens/spaces/punctuation are separators, "[ Svastika ]" style symbols skipped.

>>> [a['letter'] for a in aksharas('Naka-maharaji')]
['na', 'ka', 'ma', 'ha', 'ra', 'ja']
"""
import re
import unicodedata

VOWELS = ["ā", "ī", "ū", "ai", "au", "ǣ", "æ", "ē", "ō", "a", "i", "u", "e", "o", "r̥", "ṛ"]
CONS = ["kh", "gh", "ch", "jh", "ṭh", "ḍh", "th", "dh", "ph", "bh",
        "k", "g", "ṅ", "c", "j", "ñ", "ṭ", "ḍ", "ṇ", "t", "d", "n", "p", "b", "m",
        "y", "r", "l", "v", "ś", "ṣ", "s", "h", "ḷ", "f"]
ANUSVARA = ["ṃ", "ṁ"]
VOWEL_LETTER = {"a": "a", "ā": "ā", "i": "i", "ī": "ī", "u": "u", "ū": "ū", "e": "e", "ē": "e",
                "o": "o", "ō": "o", "æ": "æ", "ǣ": "ǣ", "ai": "ai", "au": "au", "r̥": "r̥", "ṛ": "r̥"}


def normalise(s):
    s = unicodedata.normalize("NFC", s.lower())
    s = re.sub(r"\[\s*svastika\s*\]|\[\s*symbol[^\]]*\]", " ", s)
    s = re.sub(r"\([^)]*\)", " ", s)          # editorial additions in round brackets
    s = re.sub(r"\s*[-–—]\s*", "", s)           # hyphens mark sandhi/compound joins, not glyph breaks
    s = re.sub(r"(\S)\s+([ṭḍṇṣśṅñḷāīūēō])", r"\1\2", s)  # website spacing artefacts: "ca  ḍ  aha"
    s = re.sub(r"([ṭḍṇṣśṅñḷ])\s+(\S)", r"\1\2", s)
    return s


def aksharas(text):
    s = normalise(text)
    out, i, unc = [], 0, False
    while i < len(s):
        ch = s[i]
        if ch == "[":
            unc = True; i += 1; continue
        if ch == "]":
            unc = False; i += 1; continue
        cons = []
        while True:
            m = next((c for c in CONS if s.startswith(c, i)), None)
            if not m:
                break
            cons.append(m); i += len(m)
            if i < len(s) and s[i] in "[]":   # brackets inside a word
                unc = s[i] == "["; i += 1
        v = next((x for x in VOWELS if s.startswith(x, i)), None)
        if v:
            i += len(v)
        if not cons and not v:
            i += 1  # separator / punctuation / digit
            continue
        anus = False
        if i < len(s) and s[i] in ANUSVARA:
            anus = True; i += 1
        if cons and not v:
            # Brahmi/Sinhala inscriptions have no vowel-less final consonant: a bare final m/ṃ is the
            # anusvara of the previous akshara (sidham -> si dhaṃ); other bare consonants keep the inherent a.
            if cons == ["m"] and out:
                if out[-1]["modifier"] == "none":
                    out[-1]["modifier"] = "anusvara"
                out[-1]["text"] += "ṃ"
                continue
        if cons:
            letter = cons[0] + "a"
            mod = "conjunct" if len(cons) > 1 else ({None: "none", "a": "none"}.get(v) or VOWEL_LETTER.get(v, v))
        else:
            letter, mod = VOWEL_LETTER.get(v, v), "none"
        if anus and mod == "none":
            mod = "anusvara"
        out.append({"letter": letter, "modifier": mod, "uncertain": unc, "text": "".join(cons) + (v or "")})
    return out


if __name__ == "__main__":
    for line in ["Naka-maharaji Cala  ḍ  aha –gama.", "[do]-patiya Upalavi daka-cirehi",
                 "Eka-[ti]sa-karahaka kubara [Pa]ri[ba  ḍ  a]-", "Cetah-a  ṭ  aya dine.  [ Svastika ]"]:
        aks = aksharas(line)
        print(len(aks), " ".join(a["text"] + ("?" if a["uncertain"] else "") for a in aks))
