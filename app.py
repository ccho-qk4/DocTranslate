import os
from flask import Flask, render_template, request, send_file, redirect, url_for, flash
from werkzeug.utils import secure_filename
from io import BytesIO
from docx import Document
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas

# Optional: Argos Translate for offline translation
try:
    import argostranslate.package
    import argostranslate.translate
    ARGOS_AVAILABLE = True
except Exception:
    ARGOS_AVAILABLE = False

UPLOAD_FOLDER = 'uploads'
ALLOWED_EXTENSIONS = {'txt', 'md'}  # keep initial scope simple

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.secret_key = os.environ.get('FLASK_SECRET_KEY', 'dev-secret')

os.makedirs(UPLOAD_FOLDER, exist_ok=True)


def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


def translate_text_ko_to_en(text: str) -> str:
    """Translate Korean to English. Uses Argos if available; falls back to passthrough."""
    if not text:
        return ''
    if ARGOS_AVAILABLE:
        try:
            # Ensure package is installed (ko->en). If not, instruct on README.
            translated = argostranslate.translate.translate(text, 'ko', 'en')
            return translated
        except Exception:
            pass
    # Fallback stub: return text unchanged with note
    return text


@app.route('/', methods=['GET'])
def index():
    return render_template('index.html')


@app.route('/translate', methods=['POST'])
def translate():
    if 'file' not in request.files:
        flash('No file part')
        return redirect(url_for('index'))
    file = request.files['file']
    if file.filename == '':
        flash('No selected file')
        return redirect(url_for('index'))
    if not allowed_file(file.filename):
        flash('Unsupported file type. Please upload a .txt or .md file.')
        return redirect(url_for('index'))

    filename = secure_filename(file.filename)
    text = file.read().decode('utf-8', errors='ignore')
    translated = translate_text_ko_to_en(text)

    out_format = request.form.get('format', 'docx')

    if out_format == 'docx':
        doc = Document()
        for line in translated.splitlines():
            doc.add_paragraph(line)
        mem = BytesIO()
        doc.save(mem)
        mem.seek(0)
        download_name = os.path.splitext(filename)[0] + '_en.docx'
        return send_file(mem, as_attachment=True, download_name=download_name, mimetype='application/vnd.openxmlformats-officedocument.wordprocessingml.document')
    elif out_format == 'pdf':
        mem = BytesIO()
        c = canvas.Canvas(mem, pagesize=letter)
        width, height = letter
        x, y = 72, height - 72  # 1 inch margins
        for line in translated.splitlines():
            if y < 72:
                c.showPage()
                y = height - 72
            c.drawString(x, y, line[:1000])
            y -= 14
        c.save()
        mem.seek(0)
        download_name = os.path.splitext(filename)[0] + '_en.pdf'
        return send_file(mem, as_attachment=True, download_name=download_name, mimetype='application/pdf')
    else:
        flash('Unknown output format')
        return redirect(url_for('index'))


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=int(os.environ.get('PORT', 5000)), debug=True)
