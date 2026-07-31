"""
Vercel-compatible web entry point for InstaBuilt.
This serves a landing page — the actual game is a desktop Pygame app.
"""
from flask import Flask, jsonify, render_template_string

app = Flask(__name__)

HTML = """<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>InstaBuilt — Modular Construction Simulator</title>
    <style>
        *{margin:0;padding:0;box-sizing:border-box}
        body{background:#16181a;color:#e0e0e0;font-family:system-ui,sans-serif;min-height:100vh;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center;padding:2rem}
        h1{font-size:3rem;color:#ff8c00;margin-bottom:.5rem}
        h2{font-size:1.2rem;color:#00aeef;margin-bottom:2rem;font-weight:400}
        .card{background:#1e2228;border-radius:12px;padding:2rem;max-width:600px;box-shadow:0 4px 24px rgba(0,0,0,.4)}
        .card p{line-height:1.7;margin-bottom:1rem;color:#a0a8b4}
        .features{display:grid;grid-template-columns:1fr 1fr;gap:.75rem;margin:1.5rem 0}
        .feature{background:#252a33;border-radius:8px;padding:1rem;font-size:.9rem}
        .feature span{display:block;font-size:1.5rem;margin-bottom:.25rem}
        .cta{display:inline-block;margin-top:1rem;padding:.8rem 2rem;background:#ff8c00;color:#000;border-radius:8px;text-decoration:none;font-weight:700;font-size:1.1rem}
        .cta:hover{background:#e67e00}
        .footer{margin-top:2rem;color:#555;font-size:.8rem}
    </style>
</head>
<body>
    <h1>🏗️ InstaBuilt</h1>
    <h2>Modular Construction Simulator</h2>
    <div class="card">
        <p><strong>InstaBuilt is a desktop game</strong> — it runs locally on your Windows PC as a native application. This page is a landing page only.</p>
        <div class="features">
            <div class="feature"><span>🏭</span>14 Unique Careers</div>
            <div class="feature"><span>🏗️</span>3D Isometric City</div>
            <div class="feature"><span>🏆</span>Competitive Racing</div>
            <div class="feature"><span>📈</span>Deep Progression</div>
            <div class="feature"><span>💼</span>CEO Endgame</div>
            <div class="feature"><span>👷</span>Bob the Mentor</div>
        </div>
        <p>Download and run <code>main.py</code> with Python 3.11+ and Pygame to play.</p>
        <a class="cta" href="https://github.com/student/instabuilt" target="_blank">📥 Download on GitHub</a>
    </div>
    <div class="footer">v1.0 · Built with Pygame · Desktop only</div>
</body>
</html>"""

@app.route("/")
def index():
    return render_template_string(HTML)

@app.route("/api/status")
def status():
    return jsonify({"name": "InstaBuilt", "version": "1.0", "type": "desktop", "online": True})

# Vercel WSGI entry point
handler = app
