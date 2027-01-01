import json
import math
import unittest

from lab import adjust, run, STUDY, VIEWS
from server import app, ROUTES


class Study(unittest.TestCase):
    def test_bh_ties_null_one(self):
        self.assertEqual(adjust([0,1,1]), [0,1,1])
        self.assertEqual(adjust([.02,.01,.02,1]), [.08/3,.08/3,.08/3,1])
        self.assertEqual(adjust([.01,.01], True), [.015,.015])
        with self.assertRaises(ValueError):
            adjust([math.nan])

    def test_every_family_vs_scipy_snapshot(self):
        for c,view in VIEWS.items():
            for p,block in view["contrasts"].items():
                for family in ("BH10","BH120","BY120"):
                    result = run("islets", (("cell",c),("pair",p),("family",family)))
                    self.assertEqual(len(result["rows"]),10)
                    for row in result["rows"]:
                        if family != "BY120":
                            self.assertAlmostEqual(row["adjusted"],row["q" if family=="BH10" else "globalQ"])
                        else:
                            self.assertGreaterEqual(row["adjusted"]+1e-12,row["globalQ"])
                        self.assertAlmostEqual(row["p"]*block["assignments"],round(row["p"]*block["assignments"]))
                        self.assertLessEqual(row["low"],row["high"])
                        self.assertLessEqual(row["retained"],block["n"])
                        a,b = [row["means"][["ND","PD","T2D"].index(g)] for g in p.split("-")]
                        self.assertAlmostEqual(a-b,row["effect"])

    def test_mixed_models_balanced_check(self):
        for row in STUDY["models"].values():
            for stat in ("group","interaction","trend"):
                if stat+"P" in row:
                    self.assertAlmostEqual(row[stat+"P"],row["check"+stat.title()+"P"],
                                           delta=3e-5 if stat=="trend" else 1e-8)

    def test_evidence_and_missingness(self):
        a = STUDY["audit"]
        self.assertEqual(a["matchedEntries"],a["profiles"]*a["genes"])
        self.assertEqual(a["merge"]["entries"],7901614370)
        self.assertEqual(len(STUDY["de"]),9)
        for row in STUDY["de"].values():
            self.assertEqual(row["pRestored"],row["default"]["noP"])
            self.assertEqual(row["qRestored"],row["qOnly"])
            self.assertEqual(row["default"]["noQ"],row["pRestored"]+row["qRestored"])
            self.assertEqual(row["neither"]["noQ"],0)
        self.assertEqual(sum(r["hitMismatch"] for r in STUDY["de"].values()),12)

    def test_counterexamples(self):
        s = run("islets")
        self.assertEqual(s["focus"]["retained"],12)
        self.assertEqual(s["passed"],2)
        self.assertEqual(run("islets",(("family","BH120"),))["familyPassed"],0)
        self.assertEqual(s["geneAudit"]["hitMismatch"],4)
        self.assertEqual(s["geneAudit"]["default"]["hits"],s["geneAudit"]["provided"]["hits"])
        self.assertFalse(run("islets",(("focus","Alpha_identity"),))["focus"]["between"])

    def request(self,path,query="",method="GET",code=200):
        status = []
        payload = b"".join(app(dict(PATH_INFO=path, QUERY_STRING=query, REQUEST_METHOD=method),
                                lambda s,h: status.append(int(s.split()[0]))))
        self.assertEqual(status,[code])
        return payload

    def test_http(self):
        for path in ROUTES:
            self.assertIn(b'<main id="app">',self.request(path))
        self.assertEqual(len(ROUTES),8)
        self.assertEqual(self.request("/health",method="HEAD"),b"")
        self.assertTrue(json.loads(self.request("/health"))["ok"])
        self.assertEqual(json.loads(self.request("/api/islets"))["assignments"],924)
        self.assertEqual(len(json.loads(self.request("/sources.json"))),13)
        for q in ("cell=Beta&cell=Delta","cell=unknown","focus=", "pair", "x=y","gene=Mean",
                  "gene=Beta&cell=Beta&focus=Glycolysis&family=BH10&pair=T2D-ND&x=5"):
            self.request("/api/islets",q,code=400)
        self.request("/data/evidence.json",code=404)
        self.request("/api/islets",method="POST",code=405)
