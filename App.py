import os
import uuid
from flask import Flask, render_template, request, redirect, url_for, flash
 
from utils.parser import extract_text
from utils.extractor import build_candidate_profile
from utils.ranker import rank_candidates
 
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
UPLOAD_DIR = os.path.join(BASE_DIR, "uploads")
ALLOWED_EXT = {"pdf", "docx", "txt"}
 
app = Flask(__name__)
app.secret_key = "dev-secret-change-me"
app.config["MAX_CONTENT_LENGTH"] = 20 * 1024 * 1024  # 20 MB total upload cap
 
os.makedirs(UPLOAD_DIR, exist_ok=True)
 
 
def allowed_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXT
 
 
@app.route("/")
def index():
    return render_template("index.html")
 
 
@app.route("/screen", methods=["POST"])
def screen():
    job_description = request.form.get("job_description", "").strip()
    files = request.files.getlist("resumes")
 
    if not job_description:
        flash("Please paste a job description.")
        return redirect(url_for("index"))
 
    valid_files = [f for f in files if f and f.filename and allowed_file(f.filename)]
    if not valid_files:
        flash("Please upload at least one .pdf, .docx, or .txt resume.")
        return redirect(url_for("index"))
 
    candidates = []
    skipped = []
 
    for file in valid_files:
        ext = file.filename.rsplit(".", 1)[1].lower()
        temp_name = f"{uuid.uuid4().hex}.{ext}"
        temp_path = os.path.join(UPLOAD_DIR, temp_name)
        file.save(temp_path)
 
        try:
            text = extract_text(temp_path)
            if not text or not text.strip():
                skipped.append(f"{file.filename} (no extractable text)")
                continue
            profile = build_candidate_profile(text, file.filename)
            profile["source_filename"] = file.filename
            candidates.append(profile)
        except Exception as e:
            skipped.append(f"{file.filename} ({e})")
        finally:
            os.remove(temp_path)
 
    if not candidates:
        flash("Couldn't extract text from any uploaded file. Try a different format.")
        return redirect(url_for("index"))
 
    ranked = rank_candidates(job_description, candidates)
 
    return render_template(
        "results.html",
        candidates=ranked,
        job_description=job_description,
        skipped=skipped,
    )
 
 
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)