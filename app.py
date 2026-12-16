import os
import socket
from flask import Flask, jsonify, render_template_string

app = Flask(__name__)

APP_VERSION = os.environ.get("APP_VERSION", "v1.0")

NOTICES = [
    {
        "title": "Exam Timetable",
        "category": "Academics",
        "date": "May 18, 2026",
        "status": "Urgent",
        "status_class": "status-urgent",
        "summary": (
            "End-semester examination schedules for B.Tech, M.Tech, and MCA "
            "programs have been published. Verify your room allotment 48 hours prior."
        ),
    },
    {
        "title": "Tech Fest Registration",
        "category": "Campus Events",
        "date": "May 25, 2026",
        "status": "Open",
        "status_class": "status-open",
        "summary": (
            "Registrations for InnovateX 2026 Hackathons, Robotics Arena, and "
            "Cloud Native Workshops are open until midnight this Friday."
        ),
    },
    {
        "title": "Placement Drive",
        "category": "Career Cell",
        "date": "June 02, 2026",
        "status": "Active",
        "status_class": "status-active",
        "summary": (
            "Pre-placement talks and aptitude assessments for final-year students "
            "begin at 9:00 AM in the Main Auditorium. Carry two copies of your resume."
        ),
    },
    {
        "title": "Library Hours",
        "category": "Facilities",
        "date": "Effective Today",
        "status": "Extended",
        "status_class": "status-info",
        "summary": (
            "The Central Knowledge Center will remain open 24/7 during the "
            "examination period with quiet study pods and high-speed Wi-Fi access."
        ),
    },
]

HTML_TEMPLATE = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Campus Notice Board | National Institute of Technology</title>
  <style>
    :root {
      --bg: #0f172a;
      --surface: #1e293b;
      --surface-hover: #26354d;
      --border: #334155;
      --text: #f8fafc;
      --muted: #94a3b8;
      --accent: #38bdf8;
      --accent-soft: rgba(56, 189, 248, 0.14);
      --green: #34d399;
      --green-soft: rgba(52, 211, 153, 0.14);
      --amber: #fbbf24;
      --amber-soft: rgba(251, 191, 36, 0.14);
      --rose: #fb7185;
      --rose-soft: rgba(251, 113, 133, 0.14);
      --indigo: #818cf8;
      --indigo-soft: rgba(129, 140, 248, 0.14);
    }

    * {
      box-sizing: border-box;
      margin: 0;
      padding: 0;
    }

    body {
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Inter, sans-serif;
      background: radial-gradient(circle at top right, #1e293b 0%, var(--bg) 55%);
      color: var(--text);
      min-height: 100vh;
      line-height: 1.6;
      padding: 2rem 1rem 3rem;
    }

    .container {
      max-width: 1020px;
      margin: 0 auto;
    }

    header {
      background: rgba(30, 41, 59, 0.85);
      backdrop-filter: blur(10px);
      border: 1px solid var(--border);
      border-radius: 16px;
      padding: 1.75rem 2rem;
      margin-bottom: 2rem;
      display: flex;
      flex-wrap: wrap;
      justify-content: space-between;
      align-items: center;
      gap: 1.25rem;
      box-shadow: 0 12px 32px rgba(0, 0, 0, 0.25);
    }

    .college-brand {
      display: flex;
      align-items: center;
      gap: 1rem;
    }

    .crest {
      width: 52px;
      height: 52px;
      border-radius: 12px;
      background: linear-gradient(135deg, #0284c7, #6366f1);
      display: grid;
      place-items: center;
      font-weight: 800;
      font-size: 1.25rem;
      letter-spacing: 0.04em;
      color: #fff;
      flex-shrink: 0;
    }

    .college-brand h1 {
      font-size: clamp(1.35rem, 2.5vw, 1.75rem);
      font-weight: 700;
      letter-spacing: -0.02em;
    }

    .college-brand p {
      color: var(--muted);
      font-size: 0.92rem;
    }

    .telemetry {
      display: flex;
      flex-wrap: wrap;
      gap: 0.65rem;
      align-items: center;
    }

    .badge {
      display: inline-flex;
      align-items: center;
      gap: 0.45rem;
      padding: 0.45rem 0.85rem;
      border-radius: 999px;
      font-size: 0.82rem;
      font-weight: 600;
      border: 1px solid transparent;
    }

    .badge-version {
      background: var(--accent-soft);
      color: var(--accent);
      border-color: rgba(56, 189, 248, 0.35);
    }

    .badge-pod {
      background: var(--green-soft);
      color: var(--green);
      border-color: rgba(52, 211, 153, 0.35);
      font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
    }

    .pulse {
      width: 8px;
      height: 8px;
      border-radius: 50%;
      background: var(--green);
      box-shadow: 0 0 0 0 rgba(52, 211, 153, 0.7);
      animation: pulse 2s infinite;
    }

    @keyframes pulse {
      0% { box-shadow: 0 0 0 0 rgba(52, 211, 153, 0.7); }
      70% { box-shadow: 0 0 0 8px rgba(52, 211, 153, 0); }
      100% { box-shadow: 0 0 0 0 rgba(52, 211, 153, 0); }
    }

    .section-bar {
      display: flex;
      justify-content: space-between;
      align-items: baseline;
      margin-bottom: 1.25rem;
      padding: 0 0.25rem;
      flex-wrap: wrap;
      gap: 0.5rem;
    }

    .section-bar h2 {
      font-size: 1.15rem;
      font-weight: 600;
      color: #e2e8f0;
    }

    .section-bar span {
      font-size: 0.85rem;
      color: var(--muted);
    }

    .grid {
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(280px, 1fr));
      gap: 1.25rem;
    }

    .card {
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: 14px;
      padding: 1.4rem 1.5rem;
      display: flex;
      flex-direction: column;
      justify-content: space-between;
      gap: 1rem;
      transition: transform 0.18s ease, border-color 0.18s ease, background 0.18s ease;
    }

    .card:hover {
      transform: translateY(-3px);
      background: var(--surface-hover);
      border-color: #475569;
    }

    .card-top {
      display: flex;
      justify-content: space-between;
      align-items: center;
      gap: 0.75rem;
    }

    .category {
      font-size: 0.76rem;
      text-transform: uppercase;
      letter-spacing: 0.08em;
      color: var(--muted);
      font-weight: 600;
    }

    .status-tag {
      font-size: 0.75rem;
      font-weight: 600;
      padding: 0.22rem 0.65rem;
      border-radius: 999px;
    }

    .status-urgent {
      background: var(--rose-soft);
      color: var(--rose);
      border: 1px solid rgba(251, 113, 133, 0.35);
    }

    .status-open {
      background: var(--green-soft);
      color: var(--green);
      border: 1px solid rgba(52, 211, 153, 0.35);
    }

    .status-active {
      background: var(--amber-soft);
      color: var(--amber);
      border: 1px solid rgba(251, 191, 36, 0.35);
    }

    .status-info {
      background: var(--indigo-soft);
      color: var(--indigo);
      border: 1px solid rgba(129, 140, 248, 0.35);
    }

    .card h3 {
      font-size: 1.2rem;
      font-weight: 700;
      margin-bottom: 0.45rem;
      color: #f1f5f9;
    }

    .card p {
      font-size: 0.93rem;
      color: #cbd5e1;
    }

    .card-footer {
      display: flex;
      justify-content: space-between;
      align-items: center;
      padding-top: 0.85rem;
      border-top: 1px solid rgba(148, 163, 184, 0.15);
      font-size: 0.82rem;
      color: var(--muted);
    }

    footer {
      margin-top: 2.5rem;
      text-align: center;
      color: var(--muted);
      font-size: 0.82rem;
    }

    footer code {
      background: var(--surface);
      padding: 0.15rem 0.45rem;
      border-radius: 6px;
      border: 1px solid var(--border);
      color: var(--accent);
    }
  </style>
</head>
<body>
  <div class="container">
    <header>
      <div class="college-brand">
        <div class="crest">CNB</div>
        <div>
          <h1>Campus Notice Board</h1>
          <p>Department of Computer Science &amp; Engineering &bull; Official Bulletin</p>
        </div>
      </div>
      <div class="telemetry">
        <span class="badge badge-version">Version: {{ version }}</span>
        <span class="badge badge-pod">
          <span class="pulse" aria-hidden="true"></span>
          Served by Pod: {{ pod_name }}
        </span>
      </div>
    </header>

    <div class="section-bar">
      <h2>Active Campus Announcements</h2>
      <span>High-Availability Cluster &bull; Auto-Healing Enabled</span>
    </div>

    <main class="grid">
      {% for notice in notices %}
      <article class="card">
        <div>
          <div class="card-top">
            <span class="category">{{ notice.category }}</span>
            <span class="status-tag {{ notice.status_class }}">{{ notice.status }}</span>
          </div>
          <h3>{{ notice.title }}</h3>
          <p>{{ notice.summary }}</p>
        </div>
        <div class="card-footer">
          <span>Published</span>
          <strong>{{ notice.date }}</strong>
        </div>
      </article>
      {% endfor %}
    </main>

    <footer>
      Health Probe: <code>GET /health</code> &bull; Refresh page to observe Kubernetes pod load balancing.
    </footer>
  </div>
</body>
</html>
"""


@app.route("/")
def index():
    """Render the Campus Notice Board with live pod hostname and version."""
    pod_name = socket.gethostname()
    return render_template_string(
        HTML_TEMPLATE,
        notices=NOTICES,
        pod_name=pod_name,
        version=APP_VERSION,
    )


@app.route("/health")
def health():
    """Health check endpoint used by Kubernetes liveness/readiness probes."""
    return jsonify(
        {
            "status": "OK",
            "pod": socket.gethostname(),
            "version": APP_VERSION,
        }
    ), 200


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
