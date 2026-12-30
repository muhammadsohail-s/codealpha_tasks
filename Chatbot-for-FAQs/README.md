# Chatbot for FAQs

## Description

An FAQ chatbot created as part of my CodeAlpha internship. FAQs about **Sohail AI** (AI automation, website development, SEO and digital growth services) were collected as questions and answers. When a user asks a question, the chatbot preprocesses the text, matches it with the most similar FAQ using TF-IDF and cosine similarity, and displays the best matching answer as a chatbot response.

The project includes both a Python chatbot and a web chat UI with the same matching logic.

## Features

- 28 collected FAQs about Sohail AI services in `faqs.json`
- NLP preprocessing: lowercasing, punctuation cleaning, tokenization, stop-word removal, synonym normalization and stemming
- Uses **NLTK** (tokenizer + Porter stemmer) when installed, with a built-in fallback so it also runs on the Python standard library alone
- **TF-IDF vectors + cosine similarity** for intent matching
- Confidence threshold with a helpful fallback answer when no FAQ matches
- Interactive command-line chat and single-question mode
- Web chat UI (`index.html`) with suggested questions, typing indicator and matched-FAQ confidence display
- Unit tests for preprocessing and matching

## Technologies Used

- Python 3
- NLTK (optional, for NLP preprocessing)
- TF-IDF and cosine similarity (implemented in the project)
- HTML, CSS and vanilla JavaScript for the chat UI

## Project Structure

```text
Chatbot-for-FAQs/
├── chatbot.py        # Python chatbot (preprocessing, TF-IDF, cosine similarity)
├── faqs.json         # Collected FAQ dataset (28 questions and answers)
├── index.html        # Web chat UI (same matching logic in JavaScript)
├── requirements.txt  # Optional NLTK dependency
├── test_chatbot.py   # Unit tests
└── README.md         # Project documentation
```

## Installation

```bash
pip install -r requirements.txt
```

NLTK is optional. Without it, the chatbot automatically uses its built-in tokenizer and stemmer.

## How to Run

Interactive chat:

```bash
python chatbot.py
```

Ask a single question:

```bash
python chatbot.py --ask "How much do your services cost?"
```

Web chat UI: open `index.html` in any modern browser (no server needed).

Run the tests:

```bash
python -m unittest -v
```

## How It Works

1. FAQs are collected in `faqs.json` as question/answer pairs.
2. Every FAQ question is preprocessed: cleaned, tokenized, stop words removed, synonyms normalized (for example *price* → *cost*) and words stemmed.
3. Preprocessed questions are converted into TF-IDF vectors.
4. The user's question goes through the same preprocessing and vectorization.
5. Cosine similarity finds the most similar FAQ; if the confidence is above the threshold, its answer is shown as the chatbot response. Otherwise, a fallback message with contact details is shown.

## Example

```text
You: How much will a website cost?
Bot: Pricing depends on the size and complexity of the project. Share your
     requirements and you will receive a clear quote before any work starts,
     with no hidden charges.
```

## Author

Muhammad Sohail

## Internship

CodeAlpha
