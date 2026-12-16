import sqlite3
import tempfile
import unittest
from pathlib import Path
from app import app
from screening import assess

ad = "An internship advertisement asks students to pay ₹2,000 for guaranteed placement."


class Tests(unittest.TestCase):
    def test_example(self):
        result = assess(ad)
        self.assertEqual(result["level"], "High")
        self.assertEqual(len(result["missing"]), 3)
        self.assertIn("₹2,000", result["findings"][0][1])

    def test_complete(self):
        result = assess("Company: Alba Labs\nApply through https://alba.example or jobs@alba.example. No registration fee. Monthly stipend ₹2,000.")
        self.assertFalse(result["missing"])
        self.assertEqual(result["level"], "Low")
        self.assertFalse(result["findings"])

    def test_domain(self):
        result = assess("Contact hr@other.example")
        self.assertIn("Website", result["missing"])
        self.assertTrue(assess("Contact hr@other.example", website="alba.example")["findings"])

    def test_flow(self):
        with tempfile.TemporaryDirectory() as folder, app.test_client() as client:
            path = Path(folder)/"test.sqlite"
            old = app.config["DATABASE"]
            self.addCleanup(app.config.update, DATABASE=old)
            app.config["DATABASE"] = path
            self.assertEqual(client.get("/").status_code, 200)
            self.assertEqual(client.post("/check",data={"ad":" "}).status_code,400)
            self.assertEqual(client.post("/report").status_code,400)
            response = client.post("/check",data={"ad":ad})
            self.assertIn(b"High risk", response.data)
            with client.session_transaction() as s:
                token = s["token"]
            response = client.post("/report",data=dict(ad=ad,token=token,reason="Payment request"),follow_redirects=True)
            self.assertIn(b"Report saved",response.data)
            db = sqlite3.connect(path)
            self.assertEqual(db.execute("SELECT ad,score FROM reports").fetchone(), (ad,assess(ad)["score"]))
            db.close()
