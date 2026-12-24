"""Plugin manifests, fake users and the fake downstream systems. Everything here is made up."""
import re

USERS = {
    "alice": {"type": "fte", "groups": {"all", "eng"}},
    "carol": {"type": "contractor", "groups": {"all"}},
}
APPS = {"figma": "figma", "github": "github", "git hub": "github", "jira": "jira"}
DOCS = [  # (id, groups allowed to read, text)
    ("KB-1", {"all"}, "vpn setup guide: install the client then sign in with sso"),
    ("KB-2", {"eng"}, "production access policy: on call engineers request a two hour window"),
    ("KB-3", {"all"}, "travel expense policy: submit receipts within 30 days"),
]


def one_of(table):
    """Resolver: map free text to a canonical value, or None if nothing or several match."""
    def resolve(text):
        hits = {v for k, v in table.items() if re.search(rf"\b{k}\b", text.lower())}
        return hits.pop() if len(hits) == 1 else None
    return resolve


def pattern(regex):
    def resolve(text):
        m = re.search(regex, text, re.I)
        return m.group(0).upper() if m else None
    return resolve


def knowledge(user, slots):
    words = set(re.findall(r"\w+", slots["question"].lower()))
    readable = [(len(words & set(re.findall(r"\w+", t))), i, t) for i, g, t in DOCS if g & user["groups"]]  # filter BEFORE ranking
    score, doc, text = max(readable)
    return f"[{doc}] {text}" if score >= 2 else "I could not find anything you can access."


def ticket(user, slots):
    return f"{slots['ticket_id']} is In Progress (assigned to IT)."


def access(user, slots):
    if slots["role"] == "admin" and user["type"] != "fte":  # the downstream system enforces its own rule
        raise PermissionError("IAM refused: contractors cannot hold admin roles")
    return f"Request filed: {slots['role']} on {slots['app']}."


def password(user, slots):
    return f"Password reset link sent for {slots['system']}."


def leave(user, slots):
    return f"Leave request filed for {slots['date']}."


# slot = (name, question, resolver, infer). infer=False: never take it from the first message, always ask.
PLUGINS = {
    "search_policy": {
        "examples": ["how do i set up the vpn", "what is the travel expense policy", "what is the production access policy"],
        "slots": [("question", "What do you want to know?", str, True)], "write": False, "run": knowledge},
    "check_ticket": {
        "examples": ["what is the status of my ticket", "any update on INC1234", "check ticket status"],
        "slots": [("ticket_id", "Which ticket number?", pattern(r"INC\d{4}"), True)], "write": False, "run": ticket},
    "request_access": {
        "examples": ["i need access to figma", "give me access to github", "request jira access"],
        "slots": [("app", "Which app: figma, github or jira?", one_of(APPS), True),
                  ("role", "Which role: viewer or admin?", one_of({"viewer": "viewer", "admin": "admin"}), False)],
        "write": True, "run": access},
    "reset_password": {
        "examples": ["reset my password", "i forgot my vpn password", "i am locked out of my email"],
        "slots": [("system", "Which system: vpn or email?", one_of({"vpn": "vpn", "email": "email"}), True)],
        "write": True, "run": password},
    "request_leave": {
        "examples": ["i want to take a day off", "request vacation", "book leave on friday"],
        "slots": [("date", "Which date (YYYY-MM-DD)?", pattern(r"\d{4}-\d{2}-\d{2}"), True)],
        "write": True, "run": leave, "launch": lambda u: u["type"] == "fte"},
}
