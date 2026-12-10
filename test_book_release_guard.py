import unittest
from book_release_guard import STAGES,REVIEW_FIELDS,validate_history,advance,sha256_bytes,review_matches,release_ready

R=sha256_bytes(b"synthetic recipe")
A=sha256_bytes(b"synthetic artifact")
D=sha256_bytes(b"synthetic directive")
def review():
    return dict(decision="approved",recipe_sha256=R,artifact_sha256=A,directive_sha256=D,reviewer="synthetic reviewer",**dict.fromkeys(REVIEW_FIELDS,True))

class GuardTests(unittest.TestCase):
    def test_prefixes(self):
        for n in range(len(STAGES)+1): self.assertTrue(validate_history(list(STAGES[:n])))
    def test_invalid(self):
        for h in (None,tuple(STAGES),[STAGES[1]],[STAGES[0]]*2,list(reversed(STAGES)),list(STAGES)+["extra"]):
            with self.subTest(h=h),self.assertRaises(ValueError):validate_history(h)
    def test_advance(self):
        h=[]
        for s in STAGES:
            n=advance(h,s)
            self.assertEqual(n[:-1],h)
            h=n
        self.assertEqual(h,list(STAGES))
        with self.assertRaises(ValueError):advance(h,STAGES[-1])
    def test_skip(self):
        with self.assertRaises(ValueError):advance([],STAGES[2])
    def test_hash(self):
        self.assertEqual(sha256_bytes(b"abc"),"ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad")
        with self.assertRaises(ValueError):sha256_bytes("abc")
    def test_valid_review(self): self.assertTrue(review_matches(review(),R,A,D))
    def test_stale(self):
        for r,a,d in (("0"*64,A,D),(R,"0"*64,D),(R,A,"0"*64)):
            self.assertFalse(review_matches(review(),r,a,d))
    def test_missing_review(self):
        for record in ({},None,[],dict(review(),reviewer=" "),dict(review(),reviewer=True),dict(review(),decision="rejected")):
            self.assertFalse(review_matches(record,R,A,D))
    def test_flags(self):
        for k in REVIEW_FIELDS:
            for v in (False,1,None,"true"):
                self.assertFalse(review_matches(dict(review(),**{k:v}),R,A,D))
    def test_invalid_digest(self):
        for v in ("",None,"A"*64,"g"*64,123):
            self.assertFalse(review_matches(review(),R,v,D))
    def test_release_requires_all_stages(self):
        for n in range(len(STAGES)):
            self.assertFalse(release_ready(list(STAGES[:n]),review(),R,A,D))
        self.assertTrue(release_ready(list(STAGES),review(),R,A,D))
    def test_release_requires_current_review(self):
        self.assertFalse(release_ready(list(STAGES),review(),R,"0"*64,D))
if __name__=="__main__":unittest.main()