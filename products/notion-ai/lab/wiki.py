"""A toy workspace: page tree, inherited permissions, an asynchronous search index.

Local concept model only. It is not Notion's data model or implementation.
"""
import json, re, sqlite3

SCHEMA = """
CREATE TABLE page(id TEXT PRIMARY KEY, parent TEXT, inherits INTEGER, body TEXT);
CREATE TABLE grant_(page TEXT, principal TEXT, UNIQUE(page, principal));
CREATE TABLE member(grp TEXT, user TEXT, UNIQUE(grp, user));
CREATE TABLE chunk(page TEXT PRIMARY KEY, body TEXT, acl TEXT);  -- the search index: a copy
CREATE TABLE outbox(page TEXT);                                  -- changes not yet indexed
"""
STOP = set("a an the is are what who how when where of for to in on do does our we i my and or".split())


def words(text):
    return {w for w in re.findall(r"[a-z0-9]+", text.lower()) if w not in STOP}


class Wiki:
    def __init__(self):
        self.db = sqlite3.connect(":memory:")
        self.db.executescript(SCHEMA)

    def q(self, sql, *args):
        return self.db.execute(sql, args).fetchall()

    # ---- source of truth -------------------------------------------------
    def add(self, page, parent, body, readers=None):
        """readers=None inherits from the parent; a list breaks inheritance."""
        self.q("INSERT INTO page VALUES(?,?,?,?)", page, parent, int(readers is None), body)
        for r in readers or []:
            self.q("INSERT INTO grant_ VALUES(?,?)", page, r)
        self.q("INSERT INTO outbox VALUES(?)", page)

    def readers(self, page):
        parent, inherits = self.q("SELECT parent, inherits FROM page WHERE id=?", page)[0]
        if inherits:
            return self.readers(parent) if parent else set()
        return {r for (r,) in self.q("SELECT principal FROM grant_ WHERE page=?", page)}

    def principals(self, user):
        return {user} | {g for (g,) in self.q("SELECT grp FROM member WHERE user=?", user)}

    def can_read(self, who, page):
        return bool(self.principals(who) & self.readers(page))

    def revoke(self, page, principal):
        self.q("DELETE FROM grant_ WHERE page=? AND principal=?", page, principal)
        self.q("INSERT INTO outbox VALUES(?)", page)

    def edit(self, page, body):
        self.q("UPDATE page SET body=? WHERE id=?", body, page)
        self.q("INSERT INTO outbox VALUES(?)", page)

    def subtree(self, page):
        """The page and every descendant that still inherits from it."""
        out = [page]
        for (child,) in self.q("SELECT id FROM page WHERE parent=? AND inherits=1", page):
            out += self.subtree(child)
        return out

    # ---- indexer (runs later than the write) -----------------------------
    def sync(self, cascade=True):
        for (changed,) in self.q("SELECT page FROM outbox"):
            for page in self.subtree(changed) if cascade else [changed]:
                body = self.q("SELECT body FROM page WHERE id=?", page)[0][0]
                acl = json.dumps(sorted(self.readers(page)))
                self.q("INSERT OR REPLACE INTO chunk VALUES(?,?,?)", page, body, acl)
        self.q("DELETE FROM outbox")

    # ---- retrieval strategies --------------------------------------------
    def ranked(self, question):
        """All indexed chunks sharing a word with the question, best first."""
        scored = [(len(words(question) & words(body)), page, body, acl)
                  for page, body, acl in self.q("SELECT page, body, acl FROM chunk")]
        return sorted((s for s in scored if s[0]), key=lambda s: (-s[0], s[1]))

    def index_acl(self, who, question, k=2):
        """Trust the permission snapshot stored in the index."""
        me = self.principals(who)
        return [(s, p, b) for s, p, b, acl in self.ranked(question) if me & set(json.loads(acl))][:k]

    def post_filter(self, who, question, k=2):
        """Take top-k from the index, then drop what the user cannot read now."""
        return [(s, p, b) for s, p, b, _ in self.ranked(question)[:k] if self.can_read(who, p)]

    def live(self, who, question, k=2):
        """Check the source of truth for every candidate until k pass; read the current body."""
        out = []
        for _, page, _, _ in self.ranked(question):
            if self.can_read(who, page):
                body = self.q("SELECT body FROM page WHERE id=?", page)[0][0]
                score = len(words(question) & words(body))
                if score:
                    out.append((score, page, body))
            if len(out) == k:
                break
        return out


def answer(hits, question):
    """A scripted stand-in for the model: quote the best chunk, or abstain."""
    best = max(hits, default=None)
    if best is None or best[0] < max(2, len(words(question)) // 2):
        return None, "I don't know."
    return best[1], best[2]


def demo():
    w = Wiki()
    for user in ["ana", "bo", "cy"]:
        w.q("INSERT INTO member VALUES('everyone',?)", user)
    w.q("INSERT INTO member VALUES('hr','bo')")            # bo reads HR pages through a group
    w.add("home", None, "Company home page.", ["everyone"])
    w.add("handbook", "home", "Vacation policy: employees get 20 vacation days per year.")
    w.add("expenses", "home", "Expense policy: submit travel expense receipts within 30 days.")
    w.add("hr", "home", "HR private area.", ["hr", "ana"])  # ana has a direct page grant
    w.add("salary", "hr", "Salary bands: the engineer L3 salary band tops out at CANARY-SALARY.")
    w.add("reorg", "hr", "Reorg plan: the support team moves to CANARY-REORG in March.")
    w.add("faq", "home", "Salary FAQ: salary band questions go to the HR team.")
    w.sync()
    return w
