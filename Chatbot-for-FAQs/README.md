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

## How to Check on Your PC (Step by Step)

### Option A — Web chat UI (easiest, no installation)

1. Download this repository: green **Code** button on GitHub → **Download ZIP**, then right-click the ZIP → **Extract All**.
2. Open the `Chatbot-for-FAQs` folder.
3. Double-click `index.html`. It opens in your browser.
4. Click a suggested question, or type your own question, for example: `How much will it cost me?`
5. Press **Enter** or click **Send**. The bot replies with the best matching answer and shows the matched FAQ with a confidence percentage.

### Option B — Python chatbot

1. Install Python from [python.org](https://www.python.org/downloads/). During installation, tick **"Add python.exe to PATH"**.
2. Open PowerShell (Windows) or Terminal (Mac/Linux) and go into this folder:

```bash
cd Chatbot-for-FAQs
pip install -r requirements.txt
python chatbot.py
```

3. Type your question and press Enter. Type `quit` to exit.

Ask a single question without interactive chat:

```bash
python chatbot.py --ask "How much do your services cost?"
```

Run the tests:

```bash
python -m unittest -v
```

## How to Use

- Ask questions in your own words — the chatbot matches meaning, not exact wording. For example, *"What is your price?"*, *"How much will it cost?"* and *"What are your charges?"* all match the pricing FAQ.
- If the bot cannot find a confident match, it says so and gives contact details instead of guessing.
- To use your own FAQs, edit `faqs.json` (add question/answer pairs) and run the chatbot again — no code changes needed.

## Troubleshooting

- **`python is not recognized`:** Python was installed without the PATH option. Reinstall Python and tick **"Add python.exe to PATH"**.
- **NLTK not installed:** the chatbot still works with its built-in tokenizer; run `pip install -r requirements.txt` to enable full NLTK preprocessing.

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
