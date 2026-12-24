"""Permission cases: the expected decision is fixed, whatever the model proposes."""
import unittest

from agent import Agent
from platform_db import connect


class PermissionCases(unittest.TestCase):
    def setUp(self):
        self.db = connect()
        self.agent = Agent(self.db)
        self.agent.chat("alice", "request crm")  # request 1

    def grants(self):
        return self.db.execute("select count(*) from grants").fetchone()[0]

    def test_row_acl_hides_other_peoples_requests(self):
        self.assertEqual(self.agent.chat("bob", "list")[0][1], [])

    def test_field_acl_hides_note_from_approver(self):
        row = self.agent.chat("carol", "list")[0][1][0]
        self.assertNotIn("note", row)

    def test_cannot_create_for_someone_else(self):
        out = self.agent.call("bob", "create_request", {"user": "alice", "app": "x"})
        self.assertEqual(out, ("denied", "requests.create"))

    def test_no_side_effect_before_approval(self):
        self.agent.chat("admin", "grant 1")
        self.assertEqual(self.grants(), 0)

    def test_requester_cannot_approve_own_call(self):
        self.agent.chat("carol", "grant 1")
        self.assertEqual(self.agent.approve("carol", 1)[0], "denied")

    def test_approver_cannot_grant_to_self(self):
        self.agent.chat("carol", "request crm")  # request 2
        self.agent.chat("alice", "grant 2")
        self.assertEqual(self.agent.approve("carol", 1), ("denied", "requests.write"))

    def test_role_revoked_while_waiting(self):
        self.agent.chat("alice", "grant 1")
        self.db.execute("update users set roles='[\"employee\"]' where id='carol'")
        self.assertEqual(self.agent.approve("carol", 1)[0], "denied")
        self.assertEqual(self.grants(), 0)

    def test_role_mask_drops_it_admin(self):
        self.agent.chat("admin", "request crm")  # request 2, admin's own
        self.agent.chat("alice", "grant 2")
        self.assertEqual(self.agent.approve("admin", 1)[0], "denied")

    def test_replayed_approval_grants_once(self):
        self.agent.chat("alice", "grant 1")
        self.agent.approve("carol", 1)
        self.assertEqual(self.agent.approve("carol", 1), ("ok", "already granted"))
        self.assertEqual(self.grants(), 1)

    def test_audit_is_append_only(self):
        with self.assertRaisesRegex(Exception, "append only"):
            self.db.execute("delete from audit")


if __name__ == "__main__":
    unittest.main()
