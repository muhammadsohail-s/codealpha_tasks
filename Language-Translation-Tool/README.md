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

## How to Check on Your PC (Step by Step)

No installation is required. You only need a web browser and internet.

1. Download this repository: green **Code** button on GitHub → **Download ZIP**, then right-click the ZIP → **Extract All**.
2. Open the `Language-Translation-Tool` folder.
3. Double-click `index.html`. It opens in your browser.
4. Type any English text in the left box, for example: `Hello, how are you?`
5. Keep **From: English** and **To: Urdu** (the default), then click **Translate**.
6. The Urdu translation appears in the right box.
7. Try the extra buttons: **copy** the translation, **listen** to it with the speaker button, **swap** the languages, or **download** the result.

Optional — serve it with a local static server instead:

```bash
npx serve .
```

## How to Use

1. Type or paste text into the input box (up to 5,000 characters).
2. Select the source language (or keep **Auto-detect**) and the target language.
3. Click **Translate** (or press `Ctrl + Enter`).
4. Read the translated text, then copy it, listen to it, or download it using the buttons provided.
5. Use the swap button to translate back in the opposite direction.

## Troubleshooting

- **Translation does not appear:** check your internet connection; the free translation service has daily limits, so wait a moment and try again.
- **No sound on listen:** allow sound in your browser and check that your device volume is on. Some languages may not have a voice installed on your device.

## Author

Muhammad Sohail

## Internship

CodeAlpha
