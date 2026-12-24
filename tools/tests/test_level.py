"""Run: python3 tools/tests/test_level.py"""
import sys, unittest
from pathlib import Path
T = Path(__file__).resolve().parents[1]; sys.path[:0] = [str(T), str(T / "history"), str(T / "new_grad")]
import level as L
import analyze as A

class Years(unittest.TestCase):
    def test_cases(self):
        for text, want in [("- 3+ years of non-internship professional software development experience", 3), ("0-2 years of experience in relevant skills", 0),
                           ("BS in CS and 0 - 2 years of software engineer career experience", 0), ("Up to 2 years of embedded software development experience", 0),
                           ("• 1+ years of industry experience\nPreferred Qualifications:\n• 2+ years of relevant work experience", 1),
                           ("2+ years' experience with Java", 2), ("Bachelor's Degree AND 2+ years technical engineering experience", 2), ("2-4 years of software experience", 2)]:
            self.assertEqual(L.years(text), want, text)

class Level(unittest.TestCase):
    def test_cases(self):
        for title, text, want in [("Software Engineer, New Grad", "", L.ENTRY), ("Software Engineer III, AI/ML", "", L.SENIOR), ("Software Engineer II", "", L.SENIOR),
                ("Software Development Engineer II (New Grad / Early Career)", "", L.ENTRY), ("Member of Technical Staff, New Grad", "", L.ENTRY),
                ("Senior Audio Triage Engineer", "", L.SENIOR), ("Software Engineer", "3+ years of software experience", L.SENIOR),
                ("Software Engineer, Infrastructure, PhD, Early Career", "", L.RESEARCH), ("Forward Deployed Software Engineer, New Grad", "", L.CUSTOMER),
                ("Software Engineer - SoC Level Validation Engineer", "", L.OFF), ("UTG - Software Quality Engineer - New Grad", "", L.OFF)]:
            self.assertEqual(L.classify(title, text)[0], want, title)

class Cycle(unittest.TestCase):
    def x(self, title, terms=()): return dict(title=title, terms=list(terms), date_posted=1729000000)
    def test_title_year_beats_term_tag(self):
        self.assertEqual(A.cycle("intern", self.x("2025 Intern - Software Engineer", ["Summer 2024"]))[0], 2025)
        self.assertEqual(A.cycle("intern", self.x("Software Development Engineer Internship - 2025 - US", ["Summer 2026"]))[0], 2025)
    def test_term_used_without_title_year(self): self.assertEqual(A.cycle("intern", self.x("Software Intern", ["Summer 2026"]))[0], 2026)
    def test_new_grad_inferred(self): self.assertEqual(A.cycle("new_grad", self.x("Software Engineer"))[1], "inferred from first-listed date")

if __name__ == "__main__": unittest.main()
