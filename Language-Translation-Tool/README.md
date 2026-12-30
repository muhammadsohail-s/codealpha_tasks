# Language Translation Tool

## Description

A free online language translation tool created as part of my CodeAlpha internship. The user enters text, selects the source and target languages, and the text is sent to a translation API. The translated response is then displayed clearly on the screen.

## Features

- Text input with source and target language selection (80 languages)
- Automatic source-language detection
- Swap-languages button
- Copy button for the translated text
- Text-to-speech for both the original text and the translation
- Download translation as a text file
- Character counter (5,000 characters) and sample text
- Recent translations history for the current session
- Right-to-left layout support for Urdu, Arabic, Persian, Pashto and Hebrew
- Fully responsive design for mobile, tablet and desktop

## Technologies Used

- HTML5
- CSS3
- Vanilla JavaScript (Fetch API, SpeechSynthesis API, Clipboard API)
- Translation APIs: Google Translate (keyless endpoint) with MyMemory Translation API as automatic fallback

The official Google Cloud Translation and Microsoft Translator APIs require a paid API key with billing, so this project uses free public endpoints with automatic fallback. No API key is stored in the code.

## Project Structure

```text
Language-Translation-Tool/
├── index.html   # Complete application — UI, styles and JavaScript
└── README.md    # Project documentation
```

## How to Run

No installation is required.

1. Open `index.html` directly in any modern browser, or
2. Serve the folder with a local static server:

```bash
npx serve .
```

## Usage

1. Type or paste text into the input box.
2. Select the source language (or keep **Auto-detect**) and the target language.
3. Click **Translate** (or press `Ctrl + Enter`).
4. Copy the result, listen to it, or download it using the buttons provided.

## Author

Muhammad Sohail

## Internship

CodeAlpha
