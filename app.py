from datetime import datetime
import os
import socket
import threading
from flask import Flask, jsonify, render_template_string, request

app = Flask(__name__)

APP_VERSION = os.environ.get("APP_VERSION", "v1.0")
DATA_LOCK = threading.Lock()

CATEGORY_META = {
    "Exam": {"status": "Urgent", "status_class": "status-urgent"},
    "Event": {"status": "Open", "status_class": "status-open"},
    "Placement": {"status": "Active", "status_class": "status-active"},
    "General": {"status": "Notice", "status_class": "status-info"},
}

EVENTS = [
    "Tech Fest Hackathon",
    "AI Workshop",
    "Placement Prep",
    "Cloud Native Bootcamp",
]

NOTICES = [
    {
        "title": "Exam Timetable",
        "category": "Exam",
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
        "category": "Event",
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
        "category": "Placement",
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
        "category": "General",
        "date": "Effective Today",
        "status": "Extended",
        "status_class": "status-info",
        "summary": (
            "The Central Knowledge Center will remain open 24/7 during the "
            "examination period with quiet study pods and high-speed Wi-Fi access."
        ),
    },
]

REGISTRATIONS = [
    {
        "student_name": "Aarav Sharma",
        "usn": "1NT22CS014",
        "event": "Tech Fest Hackathon",
        "pod": socket.gethostname(),
        "registered_at": "09:30 AM",
    },
    {
        "student_name": "Diya Nair",
        "usn": "1NT22CS048",
        "event": "AI Workshop",
        "pod": socket.gethostname(),
        "registered_at": "10:15 AM",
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
      --input-bg: #0f172a;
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
      max-width: 1080px;
      margin: 0 auto;
    }

    header {
      background: rgba(30, 41, 59, 0.85);
      backdrop-filter: blur(10px);
      border: 1px solid var(--border);
      border-radius: 16px;
      padding: 1.75rem 2rem;
      margin-bottom: 1.5rem;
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

    .flash-banner {
      padding: 0.85rem 1.15rem;
      border-radius: 12px;
      margin-bottom: 1.5rem;
      font-size: 0.92rem;
      font-weight: 500;
      display: flex;
      justify-content: space-between;
      align-items: center;
      gap: 1rem;
    }

    .flash-success {
      background: var(--green-soft);
      border: 1px solid rgba(52, 211, 153, 0.4);
      color: #a7f3d0;
    }

    .flash-error {
      background: var(--rose-soft);
      border: 1px solid rgba(251, 113, 133, 0.4);
      color: #fecdd3;
    }

    .section-bar {
      display: flex;
      justify-content: space-between;
      align-items: baseline;
      margin-bottom: 1rem;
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

    .toolbar {
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: 14px;
      padding: 0.9rem 1rem;
      margin-bottom: 1.25rem;
      display: flex;
      flex-wrap: wrap;
      justify-content: space-between;
      align-items: center;
      gap: 0.85rem;
    }

    .filter-group {
      display: flex;
      flex-wrap: wrap;
      gap: 0.5rem;
    }

    .filter-btn {
      background: transparent;
      color: var(--muted);
      border: 1px solid var(--border);
      border-radius: 999px;
      padding: 0.4rem 0.9rem;
      font-size: 0.84rem;
      font-weight: 600;
      cursor: pointer;
      transition: all 0.15s ease;
    }

    .filter-btn:hover {
      color: var(--text);
      border-color: #64748b;
    }

    .filter-btn.active {
      background: var(--accent-soft);
      color: var(--accent);
      border-color: rgba(56, 189, 248, 0.5);
    }

    .search-wrap {
      flex: 1 1 240px;
      max-width: 340px;
    }

    .search-input {
      width: 100%;
      background: var(--input-bg);
      color: var(--text);
      border: 1px solid var(--border);
      border-radius: 10px;
      padding: 0.52rem 0.85rem;
      font-size: 0.9rem;
      outline: none;
      transition: border-color 0.15s ease;
    }

    .search-input:focus {
      border-color: var(--accent);
    }

    .grid {
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(280px, 1fr));
      gap: 1.25rem;
      margin-bottom: 2.25rem;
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

    .card.hidden {
      display: none;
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

    .empty-state {
      display: none;
      text-align: center;
      padding: 2rem;
      background: var(--surface);
      border: 1px dashed var(--border);
      border-radius: 14px;
      color: var(--muted);
      margin-bottom: 2.25rem;
    }

    .empty-state.visible {
      display: block;
    }

    .panels {
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(320px, 1fr));
      gap: 1.25rem;
      margin-bottom: 2rem;
    }

    .panel {
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: 14px;
      padding: 1.5rem;
    }

    .panel h3 {
      font-size: 1.1rem;
      font-weight: 700;
      margin-bottom: 0.3rem;
      color: #f1f5f9;
    }

    .panel .panel-subtitle {
      font-size: 0.85rem;
      color: var(--muted);
      margin-bottom: 1.1rem;
    }

    .form-group {
      margin-bottom: 0.95rem;
    }

    .form-group label {
      display: block;
      font-size: 0.82rem;
      font-weight: 600;
      color: #cbd5e1;
      margin-bottom: 0.35rem;
    }

    .form-control {
      width: 100%;
      background: var(--input-bg);
      color: var(--text);
      border: 1px solid var(--border);
      border-radius: 10px;
      padding: 0.6rem 0.8rem;
      font-size: 0.92rem;
      font-family: inherit;
      outline: none;
      transition: border-color 0.15s ease;
    }

    .form-control:focus {
      border-color: var(--accent);
    }

    textarea.form-control {
      resize: vertical;
      min-height: 88px;
    }

    .btn-primary {
      width: 100%;
      background: linear-gradient(135deg, #0284c7, #4f46e5);
      color: #fff;
      border: none;
      border-radius: 10px;
      padding: 0.7rem 1rem;
      font-size: 0.94rem;
      font-weight: 600;
      cursor: pointer;
      transition: opacity 0.15s ease, transform 0.12s ease;
    }

    .btn-primary:hover {
      opacity: 0.93;
    }

    .btn-primary:active {
      transform: scale(0.99);
    }

    .table-panel {
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: 14px;
      padding: 1.5rem;
      margin-bottom: 2rem;
    }

    .table-header {
      display: flex;
      flex-wrap: wrap;
      justify-content: space-between;
      align-items: center;
      gap: 0.75rem;
      margin-bottom: 1rem;
    }

    .table-header h3 {
      font-size: 1.1rem;
      font-weight: 700;
    }

    .count-pill {
      background: var(--indigo-soft);
      color: var(--indigo);
      border: 1px solid rgba(129, 140, 248, 0.35);
      padding: 0.3rem 0.75rem;
      border-radius: 999px;
      font-size: 0.82rem;
      font-weight: 600;
    }

    .table-wrap {
      overflow-x: auto;
    }

    table {
      width: 100%;
      border-collapse: collapse;
      font-size: 0.9rem;
    }

    th, td {
      text-align: left;
      padding: 0.75rem 0.85rem;
      border-bottom: 1px solid rgba(148, 163, 184, 0.15);
    }

    th {
      color: var(--muted);
      font-size: 0.78rem;
      text-transform: uppercase;
      letter-spacing: 0.06em;
      font-weight: 600;
    }

    tbody tr:hover {
      background: rgba(255, 255, 255, 0.03);
    }

    .pod-chip {
      font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
      font-size: 0.8rem;
      color: var(--green);
      background: var(--green-soft);
      border: 1px solid rgba(52, 211, 153, 0.3);
      padding: 0.18rem 0.55rem;
      border-radius: 999px;
      display: inline-block;
    }

    footer {
      margin-top: 1.5rem;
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

    {% if feedback %}
    <div class="flash-banner {{ 'flash-error' if feedback.is_error else 'flash-success' }}" role="status">
      <span>{{ feedback.message }}</span>
      <span class="pod-chip">Pod: {{ pod_name }}</span>
    </div>
    {% endif %}

    <div class="section-bar">
      <h2>Active Campus Announcements</h2>
      <span id="notice-counter">Showing {{ notices|length }} of {{ notices|length }} notices &bull; High-Availability Cluster</span>
    </div>

    <div class="toolbar">
      <div class="filter-group" role="group" aria-label="Filter notices by category">
        <button type="button" class="filter-btn active" data-filter="All">All</button>
        <button type="button" class="filter-btn" data-filter="Exam">Exam</button>
        <button type="button" class="filter-btn" data-filter="Event">Event</button>
        <button type="button" class="filter-btn" data-filter="Placement">Placement</button>
        <button type="button" class="filter-btn" data-filter="General">General</button>
      </div>
      <div class="search-wrap">
        <input
          type="search"
          id="notice-search"
          class="search-input"
          placeholder="Search notices by title, category, or keyword..."
          aria-label="Search notices"
        />
      </div>
    </div>

    <main class="grid" id="notices-grid">
      {% for notice in notices %}
      <article
        class="card notice-card"
        data-category="{{ notice.category }}"
        data-search="{{ (notice.title ~ ' ' ~ notice.category ~ ' ' ~ notice.status ~ ' ' ~ notice.summary)|lower }}"
      >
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

    <div class="empty-state" id="empty-notices">
      No campus notices match your current filter or search query.
    </div>

    <section class="panels">
      <div class="panel">
        <h3>Event Registration</h3>
        <p class="panel-subtitle">Register for upcoming campus tech events and placement prep sessions.</p>
        <form action="/register" method="POST">
          <div class="form-group">
            <label for="student_name">Student Name</label>
            <input
              type="text"
              id="student_name"
              name="student_name"
              class="form-control"
              placeholder="e.g., Rohan Verma"
              required
            />
          </div>
          <div class="form-group">
            <label for="usn">USN</label>
            <input
              type="text"
              id="usn"
              name="usn"
              class="form-control"
              placeholder="e.g., 1NT22CS075"
              required
            />
          </div>
          <div class="form-group">
            <label for="event">Select Event</label>
            <select id="event" name="event" class="form-control" required>
              {% for ev in events %}
              <option value="{{ ev }}">{{ ev }}</option>
              {% endfor %}
            </select>
          </div>
          <button type="submit" class="btn-primary">Register Student</button>
        </form>
      </div>

      <div class="panel">
        <h3>Post a New Notice</h3>
        <p class="panel-subtitle">Publish an announcement directly to the top of the notice board.</p>
        <form action="/add-notice" method="POST">
          <div class="form-group">
            <label for="title">Title</label>
            <input
              type="text"
              id="title"
              name="title"
              class="form-control"
              placeholder="e.g., Cloud Lab Viva Schedule"
              required
            />
          </div>
          <div class="form-group">
            <label for="category">Category</label>
            <select id="category" name="category" class="form-control" required>
              <option value="Exam">Exam</option>
              <option value="Event">Event</option>
              <option value="Placement">Placement</option>
              <option value="General">General</option>
            </select>
          </div>
          <div class="form-group">
            <label for="message">Message</label>
            <textarea
              id="message"
              name="message"
              class="form-control"
              placeholder="Enter notice details, venue, or deadline..."
              required
            ></textarea>
          </div>
          <button type="submit" class="btn-primary">Publish Notice</button>
        </form>
      </div>
    </section>

    <section class="table-panel">
      <div class="table-header">
        <h3>Registered Students</h3>
        <span class="count-pill">Total Registrations: {{ registrations|length }}</span>
      </div>
      <div class="table-wrap">
        <table>
          <thead>
            <tr>
              <th>#</th>
              <th>Student Name</th>
              <th>USN</th>
              <th>Event</th>
              <th>Handled by Pod</th>
              <th>Time</th>
            </tr>
          </thead>
          <tbody>
            {% for reg in registrations %}
            <tr>
              <td>{{ loop.index }}</td>
              <td><strong>{{ reg.student_name }}</strong></td>
              <td><code>{{ reg.usn }}</code></td>
              <td>{{ reg.event }}</td>
              <td><span class="pod-chip">{{ reg.pod }}</span></td>
              <td>{{ reg.registered_at }}</td>
            </tr>
            {% endfor %}
          </tbody>
        </table>
      </div>
    </section>

    <footer>
      Health Probe: <code>GET /health</code> &bull; Refresh page to observe Kubernetes pod load balancing.
    </footer>
  </div>

  <script>
    (function () {
      const filterButtons = document.querySelectorAll(".filter-btn");
      const searchInput = document.getElementById("notice-search");
      const cards = document.querySelectorAll(".notice-card");
      const emptyState = document.getElementById("empty-notices");
      const counter = document.getElementById("notice-counter");
      const totalCount = cards.length;
      let activeFilter = "All";

      function applyFilters() {
        const query = (searchInput.value || "").trim().toLowerCase();
        let visibleCount = 0;

        cards.forEach((card) => {
          const category = card.dataset.category || "";
          const haystack = card.dataset.search || "";
          const matchesCategory = activeFilter === "All" || category === activeFilter;
          const matchesSearch = !query || haystack.includes(query);

          if (matchesCategory && matchesSearch) {
            card.classList.remove("hidden");
            visibleCount += 1;
          } else {
            card.classList.add("hidden");
          }
        });

        emptyState.classList.toggle("visible", visibleCount === 0);
        counter.textContent = `Showing ${visibleCount} of ${totalCount} notices • High-Availability Cluster`;
      }

      filterButtons.forEach((btn) => {
        btn.addEventListener("click", () => {
          filterButtons.forEach((b) => b.classList.remove("active"));
          btn.classList.add("active");
          activeFilter = btn.dataset.filter || "All";
          applyFilters();
        });
      });

      searchInput.addEventListener("input", applyFilters);
    })();
  </script>
</body>
</html>
"""


def render_board(feedback=None, status_code=200):
    """Render the interactive Campus Notice Board page with current state."""
    pod_name = socket.gethostname()
    with DATA_LOCK:
        notices_snapshot = list(NOTICES)
        registrations_snapshot = list(REGISTRATIONS)

    html = render_template_string(
        HTML_TEMPLATE,
        notices=notices_snapshot,
        registrations=registrations_snapshot,
        events=EVENTS,
        pod_name=pod_name,
        version=APP_VERSION,
        feedback=feedback,
    )
    return html, status_code


@app.route("/")
def index():
    """Render the Campus Notice Board with live pod hostname and version."""
    return render_board()


@app.route("/register", methods=["POST"])
def register():
    """Handle student event registration and display updated registrations."""
    payload = request.get_json(silent=True) if request.is_json else request.form
    student_name = (payload.get("student_name") or "").strip()
    usn = (payload.get("usn") or "").strip().upper()
    event = (payload.get("event") or "").strip()

    if not student_name or not usn or not event:
        return render_board(
            feedback={
                "is_error": True,
                "message": "Please fill in Student Name, USN, and Event to register.",
            },
            status_code=400,
        )

    pod_name = socket.gethostname()
    entry = {
        "student_name": student_name,
        "usn": usn,
        "event": event,
        "pod": pod_name,
        "registered_at": datetime.now().strftime("%I:%M %p"),
    }

    with DATA_LOCK:
        REGISTRATIONS.append(entry)

    return render_board(
        feedback={
            "is_error": False,
            "message": f"Registered {student_name} ({usn}) for {event} on Pod {pod_name}.",
        },
        status_code=200,
    )


@app.route("/add-notice", methods=["POST"])
def add_notice():
    """Add a new campus notice to the top of the notice board."""
    payload = request.get_json(silent=True) if request.is_json else request.form
    title = (payload.get("title") or "").strip()
    category = (payload.get("category") or "General").strip()
    message = (payload.get("message") or "").strip()

    if not title or not message:
        return render_board(
            feedback={
                "is_error": True,
                "message": "Please provide both a Notice Title and Message.",
            },
            status_code=400,
        )

    if category not in CATEGORY_META:
        category = "General"

    meta = CATEGORY_META[category]
    notice = {
        "title": title,
        "category": category,
        "date": datetime.now().strftime("%b %d, %Y"),
        "status": meta["status"],
        "status_class": meta["status_class"],
        "summary": message,
    }

    with DATA_LOCK:
        NOTICES.insert(0, notice)

    return render_board(
        feedback={
            "is_error": False,
            "message": f"Notice '{title}' published under {category}.",
        },
        status_code=200,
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
