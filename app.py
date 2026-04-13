from flask import Flask, render_template, request, send_file
import re
import PyPDF2
from io import BytesIO

app = Flask(__name__)

generated_summary = ""  # for download


@app.route('/')
def home():
    return render_template('index.html')


@app.route('/analyze', methods=['POST'])
def analyze():
    global generated_summary

    text = ""

    # 🔹 File Upload Handling
    if 'file' in request.files and request.files['file'].filename != "":
        file = request.files['file']

        if file.filename.endswith('.pdf'):
            reader = PyPDF2.PdfReader(file)
            for page in reader.pages:
                text += page.extract_text()

        elif file.filename.endswith('.txt'):
            text = file.read().decode('utf-8')

    else:
        text = request.form['text']

    # -------------------------
    # SUMMARY
    # -------------------------
    sentences = text.split('.')
    summary = '. '.join(sentences[:2]) + '.'

    generated_summary = summary

    # -------------------------
    # KEYWORDS
    # -------------------------
    words = re.findall(r'\b[a-zA-Z]{4,}\b', text.lower())

    stopwords = [
        'this','that','with','have','from','they','will','your',
        'about','there','their','which','would','these','those',
        'using','based','into','such','make','many','more',
        'should','clean','proper','professional','important'
    ]

    filtered = [w for w in words if w not in stopwords]

    freq = {}
    for word in filtered:
        freq[word] = freq.get(word, 0) + 1

    sorted_words = sorted(freq, key=freq.get, reverse=True)
    keywords = sorted_words[:5]

    if len(keywords) < 3:
        keywords += ["topic", "concept", "idea"]

    # -------------------------
    # QUESTIONS
    # -------------------------
    questions = [
        f"What is {keywords[0]}?",
        f"Explain the importance of {keywords[1]}.",
        f"How is {keywords[2]} used in real life?"
    ]

    return render_template('result.html',
                           summary=summary,
                           keywords=keywords,
                           questions=questions)


# 🔹 DOWNLOAD SUMMARY
@app.route('/download')
def download():
    global generated_summary

    file = BytesIO()
    file.write(generated_summary.encode('utf-8'))
    file.seek(0)

    return send_file(file,
                     as_attachment=True,
                     download_name="summary.txt",
                     mimetype='text/plain')


if __name__ == '__main__':
    app.run(debug=True)