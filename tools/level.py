"""One entry-level classification shared by the current New Grad table, the recovered JDs, the listing tables and the LinkedIn datasets.

classify(title, text) -> (level_check, min_years). Eligibility (citizenship / no sponsorship) is a separate field, never a level.
min_years reads the required part only: text before the first "Preferred" heading, ignoring "up to N years".
"""
import re
ENTRY = "真实入门级"; RESEARCH = "研究 / PhD 倾向"; CUSTOMER = "面向客户部署岗"; OFF = "非软件工程主线"; SENIOR = "标题像初级、要求有经验"
NG_WORDS = re.compile(r"new.?(college )?grad|university grad|college grad|early.?career|entry.level|\bgraduate\b|campus|20\d\d (start|grads?\b)|apprentice", re.I)
def years(text):
    t = re.split(r"\n\s*(?:preferred|desired|nice.to.have|bonus|ways to stand out)[^\n]{0,60}\n", text or "", maxsplit=1, flags=re.I)[0]
    t = re.sub(r"up to \d+\s*years?", "", t[:8000], flags=re.I)
    t = re.sub(r"\b(\d{1,2})\s*\+?\s*(?:-|–|—|to)\s*\d{1,2}(?=\s*\+?\s*years?)", r"\1", t, flags=re.I)   # a range counts as its minimum
    m = [int(a) for a in re.findall(r"(?<![\d.])\b([1-9])\s*\+?\s*years?(?:\(s\))?['’]?\W.{0,40}?(?:professional|industry|relevant|work|software|experience|engineering)", t, re.I)]
    return max(m) if m else 0
def classify(title, text=""):
    x = title.lower(); y = years(text)
    if re.search(r"\bph\.?d\b|research (scientist|engineer)|\bresearcher\b|\bresident\b|residency", x): return RESEARCH, y
    if re.search(r"forward.?deploy|deployed engineer|ai builder|solutions? engineer|customer engineer|\bapx\b", x): return CUSTOMER, y
    if re.search(r"radar|\brf\b|mission systems|hardware|vlsi|\basic\b|validation engineer|integration engineer|applied systems engineering|systems engineer i, ii|early career systems engineer|quality engineer|technical marketing|business intelligence", x): return OFF, y
    ng = bool(NG_WORDS.search(x))
    if re.search(r"\biii\b|\bsenior\b|\bsr\b|\bstaff\b(?<!technical staff)|principal|\blead\b|\bmanager\b", x): return SENIOR, y
    if not ng and (re.search(r"\bii\b", x) or y >= 2): return SENIOR, y
    return ENTRY, y
