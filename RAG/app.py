import os
from flask import Flask, render_template, request, session
from werkzeug.utils import secure_filename

from rag.ingest import ingest_file
from rag.qa import answer_question

app = Flask(__name__)
app.secret_key = "rag-secret-key"

BASE_DIR = os.path.abspath(os.path.dirname(__file__))
UPLOAD_FOLDER = os.path.join(BASE_DIR, "uploads")

os.makedirs(UPLOAD_FOLDER, exist_ok=True)

@app.route("/", methods=["GET", "POST"])
def index():
    answer = ""
    question = ""

    if request.method == "POST":

        # Handle file upload
        if "file" in request.files:
            file = request.files["file"]
            if file and file.filename != "":
                filename = secure_filename(file.filename)
                file_path = os.path.join(UPLOAD_FOLDER, filename)
                file.save(file_path)

                # ✅ STORE IN SESSION (THIS IS THE KEY)
                session["uploaded_file"] = filename

                ingest_file(file_path)

        # Handle question
        question = request.form.get("question")
        if question:
            answer = answer_question(question)

    return render_template(
        "index.html",
        answer=answer,
        question=question,
        uploaded_file=session.get("uploaded_file")  # ✅ READ FROM SESSION
    )

if __name__ == "__main__":
    app.run(debug=True)
