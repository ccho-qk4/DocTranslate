# DocTranslate

A simple Flask web app that translates Korean documents to English and lets users download as DOCX or PDF.

## Features
- Upload .txt or .md files
- Translate Korean → English (offline via Argos Translate if installed)
- Download translated output as DOCX or PDF

## Setup (Windows PowerShell)

1. Create and activate a virtual environment:
```
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

2. Install dependencies:
```
pip install -r requirements.txt
```

3. (Recommended) Install Argos language pack for Korean → English:
```
python - << 'PY'
import argostranslate.package, os, tempfile, urllib.request
# Korean to English package URL (may change over time). Fallback to GUI install if this fails.
url = 'https://www.argosopentech.com/argospm/index/ko_en/1_9_0/ko_en.argosmodel'
tmp = tempfile.mktemp(suffix='.argosmodel')
urllib.request.urlretrieve(url, tmp)
argostranslate.package.install_from_path(tmp)
print('Installed Argos ko->en package')
PY
```
If the direct URL changes, you can also run `argos-translate-gui` and install the Korean → English pair.

4. Run the app:
```
$env:FLASK_APP='app.py'; $env:FLASK_ENV='development'; python app.py
```

5. Open http://localhost:5000 in your browser.

## Notes
- For higher quality translations, consider integrating a cloud service (Azure Translator, Google Cloud Translate, or DeepL). Add your API key via environment variables and swap the `translate_text_ko_to_en` function.
- To support .docx uploads, parse with `python-docx`. For PDFs, consider `pypdf` OCR or `pytesseract` for scanned PDFs. This starter keeps scope to text/MD for simplicity.
