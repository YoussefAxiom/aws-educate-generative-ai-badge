import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import doc_qa  # noqa: E402

DOC = """# Badge record

The badge is issued by AWS Training and Certification.

## Earning criteria

Pass the assessment to earn the badge. The assessment is online.

## Skills

The badge lists skills such as AI and machine learning.
"""


class DocQaTest(unittest.TestCase):
    def setUp(self):
        self.path = Path("/tmp/doc_qa_fixture.md")
        self.path.write_text(DOC, encoding="utf-8")
        self.chunks = doc_qa.passages(DOC)

    def test_passages_carry_their_line_range(self):
        criteria = [chunk for chunk in self.chunks if "assessment" in chunk["text"]][0]
        self.assertGreater(criteria["start"], 1)
        self.assertGreaterEqual(criteria["end"], criteria["start"])

    def test_question_finds_the_right_passage(self):
        result = doc_qa.answer("what are the earning criteria", str(self.path))
        self.assertTrue(result["found"])
        self.assertIn("Pass the assessment", result["passage"])
        self.assertTrue(result["citation"].startswith(str(self.path)))

    def test_citation_names_the_file_and_lines(self):
        result = doc_qa.answer("which skills are listed", str(self.path))
        self.assertRegex(result["citation"], r":\d+-\d+$")

    def test_unrelated_question_is_refused(self):
        result = doc_qa.answer("how do I bake sourdough bread", str(self.path))
        self.assertFalse(result["found"])
        self.assertIsNone(result["passage"])

    def test_stopwords_alone_do_not_match(self):
        self.assertEqual(doc_qa.rank("what is the", self.chunks), [])

    def test_structured_prompt_contains_the_context_and_the_question(self):
        result = doc_qa.answer("earning criteria", str(self.path))
        prompt = doc_qa.prompt_for("earning criteria", result)
        self.assertIn("Pass the assessment", prompt)
        self.assertIn("Question: earning criteria", prompt)
        self.assertIn("only from the context", prompt)

    def test_main_returns_one_when_nothing_matches(self):
        self.assertEqual(doc_qa.main(["doc_qa.py", "sourdough starter", str(self.path)]), 1)


if __name__ == "__main__":
    unittest.main()
