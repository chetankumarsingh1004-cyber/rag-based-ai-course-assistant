import os
import json
import threading
import webbrowser
import numpy as np
import requests
from flask import Flask, render_template, request, jsonify
from sklearn.metrics.pairwise import cosine_similarity

app = Flask(__name__)
app.config["TEMPLATES_AUTO_RELOAD"] = True
app.config["SEND_FILE_MAX_AGE_DEFAULT"] = 0

# ---------- settings ----------
OLLAMA_EMBED_URL = "http://localhost:11434/api/embed"
OLLAMA_GENERATE_URL = "http://localhost:11434/api/generate"
EMBED_MODEL = "bge-m3"
LLM_BACKEND = os.environ.get("LLM_BACKEND", "ollama")        # "ollama" or "openai"
OLLAMA_LLM = os.environ.get("OLLAMA_LLM", "llama3.2")
OPENAI_MODEL = os.environ.get("OPENAI_MODEL", "gpt-4o-mini")  # put your own model name here
TOP_RESULTS = 5

# Load embeddings. embeddings.npy + chunks.json work with any pandas version.
if os.path.exists("embeddings.npy") and os.path.exists("chunks.json"):
    EMB_MATRIX = np.load("embeddings.npy")
    with open("chunks.json", encoding="utf-8") as f:
        CHUNKS = json.load(f)
else:
    import joblib
    _df = joblib.load("embedding.joblib")
    EMB_MATRIX = np.vstack(_df["embedding"].values)
    CHUNKS = _df[["number", "title", "start", "end", "text"]].to_dict("records")

openai_client = None
if LLM_BACKEND == "openai":
    from openai import OpenAI
    openai_client = OpenAI(api_key=os.environ["OPENAI_API_KEY"])  # set as environment variable


def mmss(seconds):
    seconds = int(float(seconds))
    return f"{seconds // 60}:{seconds % 60:02d}"


def create_embedding(text):
    r = requests.post(
        OLLAMA_EMBED_URL,
        json={"model": EMBED_MODEL, "input": [text], "keep_alive": "30m"},
        timeout=300,
    )
    return r.json()["embeddings"][0]


def ask_llm(prompt):
    if LLM_BACKEND == "openai":
        res = openai_client.responses.create(model=OPENAI_MODEL, input=prompt)
        return res.output_text
    r = requests.post(
        OLLAMA_GENERATE_URL,
        json={"model": OLLAMA_LLM, "prompt": prompt, "stream": False},
        timeout=600,
    )
    return r.json()["response"]


def answer_question(question):
    q_emb = create_embedding(question)
    sims = cosine_similarity(EMB_MATRIX, [q_emb]).flatten()
    top_idx = sims.argsort()[::-1][:TOP_RESULTS]

    sources = []
    for i in top_idx:
        row = CHUNKS[i]
        sources.append({
            "number": str(row["number"]),
            "title": row["title"],
            "start": mmss(row["start"]),
            "end": mmss(row["end"]),
            "text": row["text"].strip(),
        })

    chunks_json = str([{
        "video_number": s["number"], "video_title": s["title"],
        "start_time": s["start"], "end_time": s["end"], "text": s["text"],
    } for s in sources])

    prompt = f'''I am teaching web development using the Sigma web development course. Below are video subtitle chunks with video title, video number, start time (mm:ss), end time (mm:ss) and the text spoken at that time:

{chunks_json}

-------------------------------------------

"{question}"
The user asked this question related to the video chunks. Answer in a friendly, human way (do not mention the chunk format above, it is only for you). Say where and how much of this topic is taught: which video number and title, and at what timestamp (use mm:ss). Guide the user to that video. If the user asks something unrelated to the course, say that you can only answer questions related to the course.
'''
    return ask_llm(prompt), sources


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/chat", methods=["POST"])
def chat():
    question = (request.get_json(silent=True) or {}).get("message", "").strip()
    if not question:
        return jsonify({"error": "Please type a question."}), 400
    try:
        answer, sources = answer_question(question)
    except Exception as e:
        return jsonify({"error": f"Something went wrong: {e}. Check that Ollama is running."}), 500
    return jsonify({"answer": answer, "sources": sources})


def open_browser(url):
    """Open the app in Chrome, else Edge, else the default browser."""
    candidates = [
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
        r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
    ]
    for path in candidates:
        if os.path.exists(path):
            webbrowser.register("mybrowser", None, webbrowser.BackgroundBrowser(path))
            webbrowser.get("mybrowser").open(url)
            return
    webbrowser.open(url)


if __name__ == "__main__":
    HOST, PORT = "127.0.0.1", 5000
    # Opens the page in a separate browser window after the server starts.
    # The link printed in the terminal still works for VS Code's built-in browser.
    threading.Timer(1.5, open_browser, args=[f"http://{HOST}:{PORT}"]).start()
    app.run(host=HOST, port=PORT, debug=True, use_reloader=False)