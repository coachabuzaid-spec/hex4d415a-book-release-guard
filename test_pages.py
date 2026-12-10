import unittest
from book_release_guard import audit_pages,STAGES,REVIEW_FIELDS
def page(i):
    h="a"*64
    return dict(id=i,history=list(STAGES),recipe_sha256=h,artifact_sha256=h,directive_sha256=h,review=dict(decision="approved",reviewer="fixture",recipe_sha256=h,artifact_sha256=h,directive_sha256=h,**dict.fromkeys(REVIEW_FIELDS,True)))
class Tests(unittest.TestCase):
    def test_valid(self):
        r=audit_pages([page("a"),page("b")],["a","b"])
        self.assertTrue(r["metadata_matches"]);self.assertFalse(r["approved"])
    def test_order(self):self.assertFalse(audit_pages([page("b"),page("a")],["a","b"])["metadata_matches"])
    def test_stale(self):
        p=page("a");p["artifact_sha256"]="b"*64
        self.assertFalse(audit_pages([p],["a"])["metadata_matches"])
    def test_duplicate(self):
        with self.assertRaises(ValueError):audit_pages([page("a"),page("a")],["a","a"])