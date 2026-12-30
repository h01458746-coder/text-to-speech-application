
from flask import Flask, request, jsonify, send_file, render_template_string
from gtts import gTTS
from io import BytesIO

app = Flask(__name__)


HTML = """
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Voca - Text to Speech</title>

<style>
* {
    box-sizing: border-box;
}

body {
    margin: 0;
    font-family: Arial, sans-serif;
    background: #f3f5ff;
    color: #202344;
}

header {
    background: linear-gradient(120deg,#3730a3,#6366f1);
    color: white;
    padding: 25px 20px;
    border-radius: 0 0 25px 25px;
}

nav {
    display: flex;
    justify-content: space-between;
    align-items: center;
}

.logo {
    font-size: 24px;
    font-weight: bold;
}

.status {
    background: #ffffff25;
    padding: 8px 12px;
    border-radius: 20px;
    font-size: 12px;
}

.hero {
    margin-top: 30px;
}

.hero h1 {
    font-size: 27px;
    margin-bottom: 10px;
}

.hero p {
    line-height: 1.6;
    color: #e0e7ff;
}

main {
    max-width: 650px;
    margin: 25px auto;
    padding: 0 16px;
}

.card {
    background: white;
    padding: 22px;
    border-radius: 18px;
    box-shadow: 0 8px 30px #30308012;
}

.card h2 {
    font-size: 19px;
    margin-top: 0;
}

label {
    display: block;
    font-weight: bold;
    margin: 18px 0 9px;
    font-size: 14px;
}

textarea, select {
    width: 100%;
    padding: 14px;
    border: 1px solid #d9dcf0;
    border-radius: 10px;
    font-size: 15px;
    font-family: Arial;
    background: #fafaff;
    outline: none;
}

textarea {
    min-height: 145px;
    resize: vertical;
}

textarea:focus, select:focus {
    border-color: #6366f1;
}

.counter {
    text-align: right;
    font-size: 12px;
    color: #777;
    margin-top: 7px;
}

button {
    width: 100%;
    padding: 15px;
    margin-top: 17px;
    border: none;
    border-radius: 10px;
    font-size: 15px;
    font-weight: bold;
    cursor: pointer;
}

.generate {
    background: linear-gradient(100deg,#4f46e5,#7c3aed);
    color: white;
}

.clear {
    background: #eef0ff;
    color: #4f46e5;
    margin-top: 10px;
}

#message {
    text-align: center;
    font-size: 14px;
    margin-top: 16px;
}

audio {
    width: 100%;
    margin-top: 12px;
}

.audio-box {
    background: #f5f6ff;
    padding: 15px;
    border-radius: 12px;
    margin-top: 20px;
}

footer {
    text-align: center;
    color: #8589a5;
    font-size: 12px;
    padding: 20px;
}
</style>
</head>

<body>

<header>
<nav>
<div class="logo">Voca Studio</div>
<div class="status">● Ready to create</div>
</nav>

<div class="hero">
<h1>Turn Your Text Into Speech</h1>
<p>Convert your written words into audio in just one click.</p>
</div>
</header>

<main>
<div class="card">

<h2>Create Your Audio</h2>
<p>Enter your text and choose your preferred language.</p>

<label for="text">Your Text</label>

<textarea id="text"
placeholder="Start typing your text here..."></textarea>

<div class="counter">
<span id="count">0</span> characters
</div>

<label for="language">Select Language</label>

<select id="language">
<option value="en">English</option>
<option value="te">Telugu</option>
<option value="hi">Hindi</option>
</select>

<button class="generate" id="generate"
onclick="generateSpeech()">
Generate Speech
</button>

<button class="clear" onclick="clearText()">
Clear Text
</button>

<p id="message">Your audio will appear below.</p>

<div class="audio-box">
<strong>Your Audio</strong>
<audio id="audio" controls></audio>
<button class="clear" id="download" disabled
onclick="downloadAudio()">
Download Audio
</button>
</div>

</div>
</main>

<footer>
Voca Studio | Text to Speech Application
</footer>

<script>
const textBox = document.getElementById("text");

textBox.addEventListener("input", function() {
    document.getElementById("count").innerText =
        textBox.value.length;
});

function clearText() {
    textBox.value = "";
    document.getElementById("count").innerText = "0";
    document.getElementById("message").innerText =
        "Text cleared successfully!";
    document.getElementById("audio").removeAttribute("src");
}

async function generateSpeech() {
    const text = textBox.value;
    const language = document.getElementById("language").value;
    const message = document.getElementById("message");
    const button = document.getElementById("generate");
    const audio = document.getElementById("audio");
    const downloadButton = document.getElementById("download");

    if (!text.trim()) {
        message.innerText = "Please enter some text!";
        return;
    }

    button.disabled = true;
    button.innerText = "Generating...";
    message.innerText = "Please wait...";

    try {
        const response = await fetch("/api/tts", {
            method: "POST",
            headers: {"Content-Type": "application/json"},
            body: JSON.stringify({text, language})
        });

        if (!response.ok) {
            throw new Error("Audio generation failed!");
        }

        const blob = await response.blob();

        if (audio.dataset.oldUrl) {
            URL.revokeObjectURL(audio.dataset.oldUrl);
        }

        const downloadUrl = URL.createObjectURL(blob);

        audio.src = downloadUrl;
        audio.dataset.oldUrl = downloadUrl;

        downloadButton.disabled = false;
        downloadButton.dataset.url = downloadUrl;

        message.innerText = "Audio generated successfully!";

    } catch (error) {
        message.innerText = error.message;
    } finally {
        button.disabled = false;
        button.innerText = "Generate Speech";
    }
}

function downloadAudio() {
    const downloadButton = document.getElementById("download");
    const url = downloadButton.dataset.url;

    if (!url) {
        alert("Please generate audio first!");
        return;
    }

    const link = document.createElement("a");
    link.href = url;
    link.download = "my_speech.mp3";

    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
}
</script>

</body>
</html>
"""

@app.route("/")
def home():
    return render_template_string(HTML)

@app.route("/api/health")
def health():
    return jsonify({
        "status": "success",
        "message": "Server is running!"
    })

@app.route("/api/tts", methods=["POST"])
def text_to_speech():
    try:
        data = request.get_json()
        text = data.get("text", "").strip()
        language = data.get("language", "en")

        if not text:
            return jsonify({"error": "Enter text"}), 400

        if language not in ["en", "te", "hi"]:
            return jsonify({"error": "Invalid language"}), 400

        audio = BytesIO()
        speech = gTTS(text=text, lang=language)
        speech.write_to_fp(audio)
        audio.seek(0)

        return send_file(
            audio,
            mimetype="audio/mpeg",
            as_attachment=False,
            download_name="speech.mp3"
        )

    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=5000,
        debug=False,
        threaded=True,
        use_reloader=False
    )
