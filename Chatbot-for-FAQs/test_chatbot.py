"""Tests for the FAQ chatbot. Run with: python -m unittest -v"""

import unittest

from chatbot import load_chatbot, preprocess


class TestPreprocess(unittest.TestCase):
    def test_lowercase_punctuation_and_stop_words(self):
        tokens = preprocess("What services do you offer?")
        self.assertIn("servic", tokens)
        self.assertNotIn("what", tokens)
        self.assertNotIn("you", tokens)

    def test_synonym_normalization(self):
        self.assertIn("cost", preprocess("What is your price?"))


class TestFAQChatbot(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bot = load_chatbot()

    def test_exact_question(self):
        result = self.bot.ask("What services do you offer?")
        self.assertEqual(result["matched_question"], "What services do you offer?")
        self.assertGreater(result["confidence"], 0.5)

    def test_reworded_question(self):
        result = self.bot.ask("How much will it cost me?")
        self.assertEqual(
            result["matched_question"], "How much do your services cost?"
        )

    def test_whatsapp_question(self):
        result = self.bot.ask("Can you automate replies on WhatsApp?")
        self.assertIn("WhatsApp", result["answer"])

    def test_contact_question(self):
        result = self.bot.ask("How can I contact you?")
        self.assertIn("sohailai.site", result["answer"])

    def test_unknown_question_falls_back(self):
        result = self.bot.ask("What is the capital of Mars?")
        self.assertIsNone(result["matched_question"])
        self.assertIn("could not find", result["answer"])


if __name__ == "__main__":
    unittest.main()
