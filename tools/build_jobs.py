"""Normalize raw postings into data/jobs.json: filter to US tech roles, dedupe, extract fields by rule. Missing values stay Unknown."""
import json, re, collections, difflib
from pathlib import Path
R = Path(__file__).resolve().parent.parent / "data"; RAW = R / "raw"; TODAY = "2026-12-22"
INT = re.compile(r"\bintern(s|ship|ships)?\b|co-?op\b|\bresident\b|student researcher|Jr\. Software Development", re.I)
NG = re.compile(r"new grad|university grad|\bgraduate\b|early career|new phd", re.I)
TECH = re.compile(r"software|machine learning|\bML\b|\bAI\b|AI/ML|AIML|\bSWE\b|\bSDE\b|back.?end|full.?stack|front.?end|infrastructure|data engineer|platform|developer|deep learning|distributed|compiler|applied scien|LLM|artificial|engine\b|research (scien|intern)|researcher|database|systems & infra|performance|security engineer|genai|frontier", re.I)
OUT = re.compile(r"product manag|program manag|marketing|\bPM\b|sales|hardware|mechanical|electrical|analyst|forward deployed|deployed engineer|solutions?\b|\bASIC\b|silicon|firmware|recruit|designer|technician|technical support|supply chain|ux |quant(itative)? research|economics|operations research|high school|digital fabrication|biology|physics|3D|computational photography|\bMaps\b|perception science|vehicle design|field quality|industrial|business|IT engineer|data scien|manufacturing|autonomous laborator|human resources|neuroeng|IC design|sensor|systems integration|robust|area manager|creative|system admin|data center", re.I)
USLOC = re.compile(r"\b(CA|NY|WA|TX|MA|IL|PA|NC|VA|CO|GA|FL|UT|OR|NJ|MI|AZ|DC|MN|TN|OH)\b|united states|\bUSA?\b|new york|san francisco|seattle|california|washington|boston|austin|chicago|bellevue|menlo|mountain view|palo alto|denver|massachusetts|virginia|sunnyvale|santa clara|san mateo|foster city|pittsburgh|NYC|\bSF\b|\bLA\b|bay area|redwood", re.I)
SK = {  # skill -> pattern; counted at most once per posting
 "Python": r"\bpython\b", "Java": r"\bjava\b(?!\s*script)", "C++": r"c\+\+", "Go": r"\bgolang\b|\bGo\b(?=[,/;) .]|\s+(or|and)\b)(?!\s+(to|above|beyond))", "Rust": r"\brust\b", "JavaScript / TypeScript": r"javascript|typescript|\bnode\.?js", "React": r"\breact\b", "SQL": r"\bsql\b|postgres|mysql", "C#": r"c#", "Kotlin / Swift": r"\bkotlin\b|\bswift\b", "Scala": r"\bscala\b",
 "Data structures & algorithms": r"data structures|\balgorithms\b(?=.{0,60}(data|coding|fundament))|algorithms and data", "Distributed systems": r"distributed (system|comput|storage|data|train)|large.scale (distributed )?system|scalable (distributed |backend )?(system|service)", "Databases / storage": r"database|storage (system|engine)|data warehous|nosql", "Operating systems / low-level": r"operating system|\bkernel\b|low.level|computer architecture|memory management", "Networking": r"(?<!exclusive )(?<!in-house )(?<!intern )(?<!peer )\bnetworking\b(?! (event|opportunit|and social|session|with|among|,? ?(social|mentor)))|computer networks|network protocol|tcp/ip",
 "Cloud (AWS / GCP / Azure)": r"\baws\b|\bgcp\b|\bazure\b|google cloud|cloud (infrastructure|service|computing|platform)", "Kubernetes / containers": r"kubernetes|\bk8s\b|\bdocker\b|containeriz", "APIs / services": r"\bapis?\b|microservice|service.oriented|\bgrpc\b", "Testing / code quality": r"unit test|(?<!a/b )\btesting\b|code review|clean code|test automation|integration test", "Observability / reliability": r"observability|\bmonitoring\b|reliability|\bon-?call\b|incident (response|management)|production (issues|incidents)", "Data pipelines / Spark": r"data pipeline|\bspark\b|\bkafka\b|\bflink\b|\bairflow\b|\betl\b|streaming data",
 "ML fundamentals": r"machine learning|deep learning", "PyTorch / TensorFlow / JAX": r"pytorch|tensorflow|\bjax\b", "LLM / GenAI": r"\bllms?\b|large language model|generative ai|\bgenai\b|foundation model", "Agents / tool use": r"\bagents?\b(?!cy)(?=.{0,80})|agentic", "RAG / retrieval / search": r"\brag\b|retrieval|vector (database|search)|semantic search", "Model evaluation": r"\bevals?\b|evaluation (framework|pipeline|metric|harness)|model evaluation|benchmark|offline evaluation", "Recommendation / ranking": r"recommend(er|ation) (system|model)|\branking\b", "Training / fine-tuning": r"fine.?tun|post.?train|pre.?train|reinforcement learning|\brlhf\b|distributed training", "Inference / GPU performance": r"(?<!causal )(?<!statistical )(?<!bayesian )\binference\b|\bcuda\b|\bgpus?\b|quantiz|model serving",
 "AI coding tools": r"(ai|llm).{0,25}(assist|power|cod|develop|enabled|native).{0,30}tool|ai tools|copilot|claude code|\bcursor\b|coding (agent|assistant)|ai-assisted", "Communication": r"communication (skill|abilit)|(written|verbal|oral|strong|excellent|clear)[^.\n]{0,30}communicat|communicat(e|ing|ion)[^.\n]{0,30}(effectively|clearly|technical|complex|findings|progress|ideas|results|written|verbal|with (team|stakeholder|partner|cross))|^\s*communicate\b", "Prior internship / experience": r"(previous|prior|at least (1|one)).{0,40}intern(ship)?|internship experience"}
SK = {k: re.compile(v, re.I if k != "Go" else 0) for k, v in SK.items()}
CUT = re.compile(r"\n\s*(Similar Jobs|Top San Francisco|What We Do\n|Equal (Employment )?Opportunity|About (DoorDash|Stripe|Figma)\n|Why Work With Us|Our Commitment to Diversity|Create a Job Alert|More Jobs)", re.I)

def clean(t): m = CUT.search(t, 1500); return (t[:m.start()] if m else t)
def sect(t, pat, stop):
    m = re.search(pat, t, re.I)
    if not m: return ""
    s = t[m.end():m.end() + 2600]; e = re.search(stop, s[40:], re.I); return s[:e.start() + 40] if e else s[:1500]
PREF = r"(preferred|nice.to.have|bonus( points)?|even better|desired|pluses|stand out|preferred but not required|preferred qualifications)[^\n]{0,60}\n|preferred qualifications"
REQ = r"((minimum|basic|required) qualifications|requirements|what (you'?ll|you will) (bring|need)|who you are|you (may be|are) a (good )?fit|we.re excited about you|what we('re| are) looking for|qualifications|about you|you have|we look for|skills you.ll need|what we need to see|we.re looking for)[^\n]{0,60}"
STOP = r"\n\s*(preferred|nice.to.have|bonus|even better|desired|compensation|benefits|perks|about (us|the)|ways to stand|what we offer|pay range|responsibilities|salary|our values|equal|note:)"
def grad(t):
    D = r"(?:(?:spring|summer|fall|winter|autumn|january|february|march|april|may|june|july|august|september|october|november|december|jan|feb|mar|apr|jun|jul|aug|sept?|oct|nov|dec)[ ,/]*(?:or |and |/ ?)?(?:(?:spring|summer|fall|winter|june|may|december)[ ,]*)?)?(?:of )?20(?:2[6-9]|3[01])"
    for m in re.finditer(r"(graduat\w*|conferral|conferred|degree completion|completion date|class of)", t, re.I):
        w = t[max(0, m.start() - 90):m.end() + 170].replace("\n", " "); d = re.findall(D, t[m.end():m.end() + 170].replace("\n", " "), re.I) or re.findall(D, w, re.I)
        if d: return " – ".join(dict.fromkeys(x.strip().strip(",") for x in d[:3])), re.sub(r"\s+", " ", w).strip()
    m = re.search(r"[^.\n]{0,110}(at least|minimum of|with) (one|1|a)[^.\n]{0,25}(semester|quarter|term|academic year)[^.\n]{0,110}|[^.\n]{0,80}(return(ing)? to (school|a degree|the program|full.time studies|your)|penultimate)[^.\n]{0,100}", t, re.I)
    return ("需在实习后继续就读", re.sub(r"\s+", " ", m.group(0)).strip()) if m else ("Unknown", "")
def sents(t): return [re.sub(r"\s+", " ", x).strip() for x in re.split(r"(?<=[a-z0-9)][.;!?])\s+(?=[A-Z•\-])|\n+", re.sub(r"U\.\s?S\.(\s?A\.)?", "US", t)) if len(x) > 8]
SP = [("不提供", r"(not (be )?(able|eligible|provid|offer|sponsor|support|currently|available|consider)|unable|cannot|can.t|\bno (visa|immigration|sponsor)|without (the need|requiring|need|current or future|company|employer|visa|sponsor)|does not|do not|will not|won.t|don.t|not available|now or in the future).{0,140}(sponsor|visa)|(sponsor|visa).{0,60}(not|un)\s?(available|be provided|offered|provided|be offered|eligible|able|sponsored)"),
  ("限美国公民 / 美国人身份 / 许可", r"(must be|must have|requires?|required|only|eligib|obtain|maintain|restricted|limited to|ability to).{0,90}(US citizen|US person|US national|(security |active |secret )clearance|TS/SCI)|(US citizen|US person|security clearance|TS/SCI).{0,60}(required|status|only|is a requirement)|US citizenship"),
  ("提供 / 可支持", r"(we|will|do|can|able to|happy to) (provide |offer |support )?(visa )?sponsor|sponsorship (is )?(available|offered)|open to sponsor|\bCPT\b"),
  ("提及工作许可", r"authorized to work|obtain work authorization|(US|valid|current) work authorization|authorization to work|legally authorized|right to work"),
  ("仅提及出口管制", r"export control|export licen|export regulation")]
def spon(t):
    if re.search(r"does not support students on J-1", t): return "F-1 CPT 可，J-1 不支持" if re.search(r"F-1", t) else "J-1 不支持，其他未披露", next(x for x in sents(t) if "J-1" in x) + " | " + next((x for x in sents(t) if "F-1" in x), "")
    S = [x for x in sents(t) if not re.search(r"membership|sponsored (project|research|benefit)|executive sponsor|ERG|health insurance|social security|visa (inc|card|check)|discriminat|protected|without regard|regardless of", x, re.I)]
    for k, p in SP:
        for x in S:
            if re.search(p, x, re.I) and not (k.startswith("限") and re.search(r"not required|beneficial|preferred|a plus|nice to have|or otherwise|refugee|asyl", x, re.I) and not re.search("US person", x)): 
                if k == "限美国公民 / 美国人身份 / 许可" and re.search(r"export", x, re.I) and re.search(r"licen[sc]e|may (require|be)|if ", x, re.I): continue
                return k, x
    return "Unknown", ""
def pay(t):
    m = re.search(r"\$\s?\d[\d,.]*\s*(k|/hr|per hour|usd|/hour)?\s*(-|–|—|to|and)\s*\$?\s?\d[\d,.]*\s*(k|usd|per hour|/ ?hr|/ ?hour|per month|monthly|/ ?month|hourly|per year|annually)?|\$\s?\d[\d,.]*\s*(usd)?\s*(/| per )\s*(hr|hour|month|week)", t, re.I); return re.sub(r"\s+", " ", m[0]).strip() if m else "Unknown"
DB = r"bachelor|\bB\.?S\.?c?\b|undergrad|\bB\.?A\.?\b|\bBS/|rising (senior|junior)|junior or senior"; DM = r"master.?s?\b|\bM\.?S\.?c?\b|graduate (degree|student|program)|advanced degree|M\.?Eng"; DP = r"ph\.?\s?d|doctora"
def lv(x):
    y = re.sub(r"undergraduate|undergrad", "bachelor", x, flags=re.I); B, M, P = (bool(re.search(p, y, re.I)) for p in (DB, DM, DP))
    if B and re.search(r"or (above|higher)|advanced", y, re.I): M = P = True
    return "/".join(k for k, v in (("BS", B), ("MS", M), ("PhD", P)) if v)
def aud(title, t):
    """returns audience, evidence quote"""
    x = lv(title.replace("BS/MS", "bachelor master").replace("MS/PhD", "master PhD"))
    if x: return x, "title"
    S = [q for q in sents(t[:12000]) if re.search(r"pursuing|enrolled|enrollment|working towards?|in the process of|completing|candidate|student|degree|rising|qualification", q, re.I) and (re.search(r"currently pursuing|enrolled|bachelor|undergrad", q, re.I) or not re.search(r"mentor|our (team|engineers)|benefit|recruiting team", q, re.I)) and not re.search(r"equivalent practical|we believe pursuing|new graduates work on", q, re.I)]
    for pat in (r"pursuing|enrolled|enrollment|working towards?|in the process of|rising|completing", r"candidate|student|degree"):
        got, ev = set(), []
        for q in S:
            if re.search(pat, q, re.I) and lv(q[:600]): got |= set(lv(q[:600]).split("/")); ev.append(q[:200])
        if got: return "/".join(k for k in ("BS", "MS", "PhD") if k in got), " || ".join(ev[:2])
        q = next((q for q in S if re.search(pat, q, re.I) and re.search(r"degree|program|computer science", q, re.I)), None)
        if q: return "在读，学位未限定", q[:200]
    return "Unknown", ""
def role(title, t):
    x = title.lower()
    if re.search(r"research (scien|intern)|researcher|applied scien|student researcher|scientist|\bresident|research internship", x): return "Research / Applied Science"
    if re.search(r"compiler|gpu|cuda|inference|ml framework|ai (gpu|system|infra)|dpu|performance|infrastructure eng.*ai|systems architecture|deep learning", x): return "AI Infra / Systems"
    if re.search(r"machine learning|\bml\b|ai/ml|ai & machine|artificial", x): return "MLE"
    if re.search(r"\bai\b|agent|genai|llm|nlp", x): return "AI Engineer / Applied AI"
    if re.search(r"security", x): return "Security SWE"
    if re.search(r"infrastructure|database|distributed|systems|storage|data engineer|platform|core eng|data connect", x): return "Infra / Data SWE"
    if re.search(r"front.?end|ios|android|mobile|web\b", x): return "Frontend / Mobile SWE"
    if re.search(r"embedded|robotics|onboard|flight", x): return "Embedded / Robotics SWE"
    if re.search(r"back.?end", x): return "Backend SWE"
    return "General SWE"
def cycle(title, t, terms, posted):
    title = re.sub(r"[’']\s?(2[5-8])\b", r"20\1", title)
    for s in (title, " ".join(terms or []), t[:6000]):
        m = re.search(r"(spring|summer|fall|winter)[ /,]*(?:or (?:spring|summer|fall|winter) )?(20(?:2[5-8]))", s, re.I)
        if m: return f"{m[1].title()} {m[2]}"
        m = re.search(r"\b(20(?:2[6-8]))\b(?= *(start|intern|summer|-|\]|\)|$))", s, re.I)
        if m and s is title: return m[1]
        m = re.search(r"\b(202[678])\b", title)
        if m and s is title: return m[1]
    return "Unknown"

def load():
    for f in sorted(RAW.glob("board_*.json")):
        for j in json.loads(f.read_text()): yield {**j, "src": "official API", "status": "Open", "terms": []}
    for n in ("direct", "workday", "wayback", "wayback_past", "mirror1", "mirror2", "mirror3"):
        p = RAW / f"pages_{n}.json"
        if not p.exists(): continue
        for r in json.loads(p.read_text()):
            if r.get("status") != "ok" or n == "direct" and "amazon" in r["url"]: continue
            t = r["text"]
            if re.search(r"^(Jobs search|Careers at PayPal|Work at Samsara|Nutanix Careers|Jobs at |Role unavail|Careers at Disney|Enterprise AI Career)", r.get("off_title") or ""): continue
            if len(re.sub("equal opportunity.*", "", t, flags=re.S)) < 700: continue
            title = re.sub(r"\s*[-|@—] *(Built In|Two Sigma|NVIDIA|Google Careers|anitab|General Catalyst|Snowflake Inc|SmartRecruiters|Jobs - Careers at Apple|Roblox$).*| at (Rippling|Snowflake|Replit)$| \| .*$|^LinkedIn ", "", r.get("off_title") or "").strip() or r["title"]
            for c in ("Databricks", "Figma", "Roblox", "Pinterest", "MongoDB", "Datadog", "Harvey", "Snowflake", "Scale AI", "Salesforce", "Coinbase"): title = re.sub(rf"\s+- {c}.*$", "", title)
            if "amazon.jobs" in r["url"]:
                m = re.search(r"DESCRIPTION\s*(.*?)(Los Angeles County|Our inclusive culture|Amazon is an equal)", t, re.S); t = m[1] if m else t; title = r["title"] or re.sub("-", " ", r["url"].split("/")[-1]).title()
            title = re.sub(r"^Job Application for (.*?)\s+at .*$", r"\1", title)
            if "google.com/about/careers" in r["url"]:  # keep the posting only, not the job list and navigation around it
                m = re.search(r"((?:.{0,900})Minimum qualifications.*?)(Google is proud to be|Information collected and processed|Follow Life at Google|$)", t, re.S)
                if not m: continue
                t = m[1]
            yield dict(company=r["company"], id=r["id"], title=title, loc=r["loc"] or "Unknown", posted=r["posted"] or "", updated="", posted_src=r.get("posted_src"), team=r.get("team") or "", url=r.get("archive") or r["url"], text=t, ats=r["ats"],
                src={"direct": "official page", "workday": "official API"}.get(n, "web archive" if "wayback" in n else "third-party mirror"), status="Open" if r.get("simplify_active") else "Closed", terms=r.get("terms") or [], sh=r.get("simplify_sponsorship"))

# Section split: company description and recruiting boilerplate are not job requirements.
HEAD = re.compile(r"(?im)^.{0,12}?(responsibilities|what you.{0,3}ll (do|be doing|work on)|what you will (do|be doing)|in this (role|internship)|the role\b|about the (role|job|internship|team|position)|your (role|impact|opportunity)|role overview|job (description|summary)|description\b|(minimum|basic|required|preferred) qualifications|qualifications|requirements|who you are|about you|what we.re looking for|what you.{0,3}ll (need|bring)|what we need to see|you will\b|the opportunity|overview\b)[^\n]{0,60}$")
RESP = r"(responsibilities|what you.{0,3}ll (do|be doing|work on)|what you will (do|be doing)|in this (role|internship),? you|your responsibilities|key job responsibilities)[^\n]{0,60}"
RSTOP = r"\n\s*(preferred|minimum|basic|required|qualifications|requirements|who you are|about (you|us|the company)|what we.re looking|what you.{0,3}ll (need|bring)|compensation|benefits|a day in the life|about the team)"
BOILER = re.compile(r"(equal (employment )?opportunity|without regard to|reasonable accommodation|use of ai( tools)?|ai[- ](enabled|powered) tools to (screen|assess|review)|during (the )?(interview|assessment|recruiting)|your application|applicants?\b.{0,60}\b(ai|artificial)|privacy (notice|policy)|recruitment fraud|phishing|our benefits|401\(k\)|how people around the world communicate|headquartered in|founded (in|by|out)|is the .{0,30}(leading|leader)|the (leading|world.s) .{0,40}(company|platform)|#1 )", re.I)
def job_text(x):
    """(posting text without company description and boilerplate, the removed part)"""
    m = HEAD.search(x); cut = m.start() if m and m.start() < len(x) * .7 else 0
    CUE = re.compile(r"experience|proficien|pursuing|enrolled|familiar|knowledge of|degree|skills|you.{0,3}ll\b|you will|must have|nice to have|coursework|programming", re.I)
    body = x[cut:]; keep, drop = [], []
    for s in re.split(r"(?<=[.!?])\s+(?=[A-Z])|\n+", x[:cut]): (keep if CUE.search(s) and not BOILER.search(s) else drop).append(s)
    for s in re.split(r"(?<=[.!?])\s+(?=[A-Z])|\n+", body): (drop if BOILER.search(s) else keep).append(s)
    return "\n".join(keep), "\n".join(drop)

def key(j): return re.sub(r"[^a-z0-9]+", " ", re.sub(r"\((us|usa|bs/ms|san francisco|sf|nyc|new york)[^)]*\)|- [a-z ./]+, [a-z]{2}(/.*)?, jr.*$", "", j["title"].lower())).strip()
XP = set("Databricks,Stripe,DoorDash,Coinbase,Cloudflare,Datadog,MongoDB,Figma,Roblox,Pinterest,Waymo,Scale AI,Anthropic,Glean,Together AI,CoreWeave,Rubrik,Verkada,Snowflake,OpenAI,Notion,Ramp,Sierra,Harvey,Palantir,Zoox,Amazon,Perplexity,Cognition,Decagon,LangChain,Baseten,Modal,Plaid,Robinhood,Affirm,Instacart,Anduril,Samsara,LinkedIn".split(","))
BAD = [(r"Role unavailable This role|This role is no longer available\s", "page says role unavailable, no JD body"), (r"Sorry this job is no longer available", "aggregator page without JD body"), (r"Company:\s*Qualcomm (Korea|India|Taiwan|China|Germany)", "non-US entity")]
DROP = [("Apple", r"\bresident\b", "one-year residency, not an internship"), ("TikTok", r"Platform Campaign", "e-commerce operations"), ("MongoDB", r"People Transformation", "HR process role"), ("Expedia Group", r"Career Discovery", "short discovery program"), ("NVIDIA", r"Applied Physics|VLSI|Hardware App", "hardware or physics"), ("Mistral AI", r"Data Partnerships", "business role")]
DROP = [d for d in DROP if d[2]]
DROPPED = []
def build():
    xp = collections.Counter(); rows, stats = [], collections.Counter(); groups = collections.defaultdict(list)
    for j in load():
        stats["raw"] += 1; t = j["title"]; lvl = "Intern" if INT.search(t) else "New Grad" if NG.search(t) else "Experienced"
        if j["company"] == "Verkada" and lvl == "Intern" and "Technical Support" in t: continue
        j["level"] = lvl
        if not TECH.search(t) or OUT.search(t): stats["not relevant"] += lvl == "Intern"; continue
        if j["loc"] != "Unknown" and not USLOC.search(j["loc"]) and not (j["loc"] in ("In-Office", "Hybrid", "Remote") and not re.search("london|lisbon|uk\\b", t, re.I)) : stats["non-US"] += lvl == "Intern"; continue
        if re.search(r"toronto|london|canada\b|dublin|warsaw|berlin|belgrade|mexico|vancouver\)", t, re.I): stats["non-US"] += lvl == "Intern"; continue
        if lvl == "Experienced":  # comparison sample only: at most 12 core engineering roles per company
            if j["company"] not in XP or not re.search(r"software engineer|machine learning engineer|\bAI engineer|ml engineer|backend|infrastructure engineer|member of technical staff", t, re.I) or xp[j["company"]] >= 12: continue
            xp[j["company"]] += 1
        j["text"] = clean(j["text"]); x = j["text"]
        why = next((w for p, w in BAD if re.search(p, x[:6000], re.I)), None) or next((w for (c, tt, w) in DROP if c == j["company"] and re.search(tt, t, re.I)), None)
        if not why and j["loc"] in ("Unknown", "In-Office", "Hybrid"):  # posting without a location field: decide from the body
            pl = re.search(r"preferred working location from the following: ([^.]{0,300})", x)
            if pl and re.search(r"India|Singapore|Poland|Germany|Israel|Taiwan|Japan|Canada", pl[1]) and not re.search(r"USA|United States|, (CA|NY|WA|TX)\b", pl[1]): why = "non-US locations only (listed in the body)"
        if not why and not (re.search(r"degree|pursuing|qualif|experience with|skills|fluen|knowledge", x, re.I) and re.search(r"you.ll|you will|responsib|build|develop|design", x, re.I)): why = "no JD body"
        if why: stats["dropped"] += 1; DROPPED.append((j["company"], lvl, t, why, j["url"])); continue
        if len(j["text"]) < 700: stats["too thin"] += 1; continue
        groups[(j["company"], lvl)].append(j)
    for (c, lvl), L in groups.items():
        kept = []
        for j in L:
            cy = cycle(j["title"], j["text"], j["terms"], j["posted"]); j["cycle"] = cy; dup = None
            if lvl != "Experienced":
                for k in kept:
                    if k["cycle"] == cy and (key(k) == key(j) and difflib.SequenceMatcher(None, k["text"][:2500], j["text"][:2500]).quick_ratio() > .80 or difflib.SequenceMatcher(None, k["text"][:5000], j["text"][:5000]).ratio() > .97 or k["url"] == j["url"] or str(k["id"]) == str(j["id"])): dup = k; break
            if dup:
                stats[f"dup {lvl}"] += 1; dup["dups"] = dup.get("dups", 0) + 1; dup.setdefault("mt", []).append((j["title"], str(j["id"])))
                if j["loc"] not in dup["loc"] and len(dup["loc"]) < 220: dup["loc"] += "; " + j["loc"]
                if j["status"] == "Open": dup["status"] = "Open"
            else: kept.append(j)
        for j in kept:
            t = j["text"]; g, gq = grad(t); s, sq = spon(t); pref = sect(t, PREF, r"\n\s*(compensation|benefits|about (us|the)|pay range|what we offer|equal|salary|our values|intern qual)"); req = sect(t, REQ, STOP)
            resp = sect(t, RESP, RSTOP); body, other = job_text(t); A, AQ = aud(j["title"], t); extra = {lv(x) for x, _ in j.get("mt", [])} - {""}
            if extra and A in ("BS", "MS", "PhD", "MS/PhD", "BS/MS"): A = "/".join(k for k in ("BS", "MS", "PhD") if k in set("/".join([A, *extra]).split("/")))
            rows.append(dict(company=c, level=lvl, title=re.sub(r"\s+", " ", j["title"]).strip(), ext_id=str(j["id"]), loc=j["loc"], posted=j["posted"] or "Unknown", posted_src=j.get("posted_src") or "official", cycle=j["cycle"], team=j["team"], role=role(j["title"], t), audience=A, audience_quote=AQ, grad=g, grad_quote=gq[:260], sponsorship=s, sponsorship_quote=sq[:260], pay=pay(t), skills=[k for k, p in SK.items() if p.search(body)], skills_resp=[k for k, p in SK.items() if p.search(resp)], skills_company=[k for k, p in SK.items() if p.search(other) and not p.search(body)], skills_req=[k for k, p in SK.items() if p.search(req)], skills_pref=[k for k, p in SK.items() if p.search(pref)], status=j["status"], src=j["src"], ats=j["ats"], url=j["url"], merged=j.get("dups", 0), merged_from=[f"{a} [{b}]" for a, b in j.get("mt", [])], chars=len(t), text=t, req=req, pref=pref))
    return rows, stats
if __name__ == "__main__":
    rows, st = build(); (RAW / "dropped.json").write_text(json.dumps(DROPPED, ensure_ascii=False, indent=0)); (RAW / "jobs_full.json").write_text(json.dumps(rows, ensure_ascii=False)); print(dict(st)); C = collections.Counter
    I = [r for r in rows if r["level"] == "Intern"]; print("levels", C(r["level"] for r in rows)); print("intern companies", len({r["company"] for r in I}), C(r["company"] for r in I).most_common())
    for f in ("role", "audience", "cycle", "sponsorship", "status", "src"): print(f, C(r[f] for r in I).most_common())
    print("grad unknown", sum(r["grad"] == "Unknown" for r in I), "pay unknown", sum(r["pay"] == "Unknown" for r in I))
