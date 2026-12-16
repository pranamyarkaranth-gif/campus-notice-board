from datetime import datetime
import os
import socket
import threading
from flask import Flask, jsonify, render_template_string, request

app = Flask(__name__)

APP_VERSION = os.environ.get("APP_VERSION", "v1.0")
DATA_LOCK = threading.Lock()

CATEGORY_META = {
    "Event": {"status": "Open", "status_class": "status-open"},
    "Workshop": {"status": "Hands-On", "status_class": "status-info"},
    "Seminar": {"status": "Featured", "status_class": "status-active"},
    "Placement": {"status": "Career", "status_class": "status-urgent"},
}

EVENTS = [
    {
        "id": 1,
        "title": "24-Hour Campus Hackathon",
        "category": "Event",
        "date": "Dec 22",
        "venue": "Main Auditorium",
        "description": (
            "Build innovative cloud, AI, and civic-tech prototypes in teams of 2-4. "
            "Mentorship, overnight refreshments, and prizes worth ₹1,00,000."
        ),
        "posted_by": "Faculty Coordinator (EMP101)",
    },
    {
        "id": 2,
        "title": "Cloud & DevOps Bootcamp",
        "category": "Workshop",
        "date": "Dec 24",
        "venue": "ISE Seminar Hall",
        "description": (
            "Hands-on session covering Docker containers, Kubernetes self-healing "
            "deployments, and Jenkins CI/CD pipelines."
        ),
        "posted_by": "Dr. Meera Kulkarni (EMP104)",
    },
    {
        "id": 3,
        "title": "AI & GenAI Tech Talk",
        "category": "Seminar",
        "date": "Dec 27",
        "venue": "Auditorium",
        "description": (
            "Industry keynote on production LLM architectures, retrieval pipelines, "
            "and responsible AI engineering."
        ),
        "posted_by": "Prof. Arvind Bhat (EMP108)",
    },
    {
        "id": 4,
        "title": "Campus Placement Mock Drive",
        "category": "Placement",
        "date": "Dec 29",
        "venue": "Placement Cell",
        "description": (
            "Simulated coding rounds, system design interviews, and HR panels "
            "for pre-final and final-year students."
        ),
        "posted_by": "Placement Office (EMP112)",
    },
    {
        "id": 5,
        "title": "Annual Cultural & Tech Fest",
        "category": "Event",
        "date": "Jan 05",
        "venue": "Open Air Theatre",
        "description": (
            "Flagship inter-collegiate festival featuring robotics showcases, "
            "project expos, and live evening performances."
        ),
        "posted_by": "Student Affairs (EMP115)",
    },
]
NEXT_EVENT_ID = 6

pending_events = []
NEXT_REQUEST_ID = 1

REGISTRATIONS = [
    {
        "student_name": "Aarav Sharma",
        "usn": "4VV22IS001",
        "event": "24-Hour Campus Hackathon",
        "pod": socket.gethostname(),
        "registered_at": "09:30 AM",
    },
    {
        "student_name": "Diya Nair",
        "usn": "4VV22IS019",
        "event": "Cloud & DevOps Bootcamp",
        "pod": socket.gethostname(),
        "registered_at": "10:15 AM",
    },
]

HTML_TEMPLATE = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Campus Notice Board | High-Availability Portal</title>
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
      max-width: 1120px;
      margin: 0 auto;
    }

    header {
      background: rgba(30, 41, 59, 0.85);
      backdrop-filter: blur(10px);
      border: 1px solid var(--border);
      border-radius: 16px;
      padding: 1.6rem 2rem;
      margin-bottom: 1.25rem;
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
      padding: 0.42rem 0.85rem;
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

    .badge-role-student {
      background: var(--accent-soft);
      color: var(--accent);
      border-color: rgba(56, 189, 248, 0.4);
    }

    .badge-role-teacher {
      background: var(--amber-soft);
      color: var(--amber);
      border-color: rgba(251, 191, 36, 0.4);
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

    .identity-bar {
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: 14px;
      padding: 1.15rem 1.4rem;
      margin-bottom: 1.5rem;
      display: flex;
      flex-direction: column;
      gap: 1rem;
    }

    .identity-top {
      display: flex;
      flex-wrap: wrap;
      justify-content: space-between;
      align-items: center;
      gap: 0.85rem;
    }

    .role-switch {
      display: inline-flex;
      background: var(--input-bg);
      border: 1px solid var(--border);
      border-radius: 10px;
      padding: 0.25rem;
      gap: 0.25rem;
    }

    .role-btn {
      border: none;
      background: transparent;
      color: var(--muted);
      padding: 0.45rem 1.05rem;
      border-radius: 8px;
      font-size: 0.88rem;
      font-weight: 600;
      cursor: pointer;
      transition: all 0.15s ease;
    }

    .role-btn.active {
      background: linear-gradient(135deg, #0284c7, #4f46e5);
      color: #fff;
    }

    .identity-fields {
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
      gap: 0.9rem;
    }

    .flash-banner {
      padding: 0.85rem 1.15rem;
      border-radius: 12px;
      margin-bottom: 1.5rem;
      font-size: 0.92rem;
      font-weight: 500;
      display: flex;
      flex-wrap: wrap;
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

    .search-input,
    .form-control {
      width: 100%;
      background: var(--input-bg);
      color: var(--text);
      border: 1px solid var(--border);
      border-radius: 10px;
      padding: 0.56rem 0.82rem;
      font-size: 0.91rem;
      font-family: inherit;
      outline: none;
      transition: border-color 0.15s ease;
    }

    .search-input:focus,
    .form-control:focus {
      border-color: var(--accent);
    }

    .grid {
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(290px, 1fr));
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

    .card.hidden,
    .hidden {
      display: none !important;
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
      font-size: 1.18rem;
      font-weight: 700;
      margin-bottom: 0.45rem;
      color: #f1f5f9;
    }

    .card p {
      font-size: 0.92rem;
      color: #cbd5e1;
    }

    .card-bottom {
      display: flex;
      flex-direction: column;
      gap: 0.75rem;
      padding-top: 0.85rem;
      border-top: 1px solid rgba(148, 163, 184, 0.15);
    }

    .event-meta {
      display: flex;
      flex-wrap: wrap;
      gap: 0.75rem 1.2rem;
      font-size: 0.83rem;
      color: var(--muted);
    }

    .event-meta strong {
      color: #e2e8f0;
    }

    .btn-danger-sm {
      background: var(--rose-soft);
      color: var(--rose);
      border: 1px solid rgba(251, 113, 133, 0.45);
      border-radius: 8px;
      padding: 0.38rem 0.78rem;
      font-size: 0.8rem;
      font-weight: 600;
      cursor: pointer;
      transition: background 0.15s ease;
    }

    .btn-danger-sm:hover {
      background: rgba(251, 113, 133, 0.25);
    }

    .btn-approve-sm {
      background: var(--green-soft);
      color: var(--green);
      border: 1px solid rgba(52, 211, 153, 0.45);
      border-radius: 8px;
      padding: 0.38rem 0.78rem;
      font-size: 0.8rem;
      font-weight: 600;
      cursor: pointer;
    }

    .btn-approve-sm:hover {
      background: rgba(52, 211, 153, 0.25);
    }

    .action-row {
      display: flex;
      gap: 0.5rem;
      flex-wrap: wrap;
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

    .workspace-grid {
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(340px, 1fr));
      gap: 1.25rem;
      margin-bottom: 2rem;
    }

    .panel {
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: 14px;
      padding: 1.5rem;
      position: relative;
    }

    .panel-locked {
      opacity: 0.55;
      border-style: dashed;
    }

    .panel-header {
      display: flex;
      justify-content: space-between;
      align-items: flex-start;
      gap: 0.75rem;
      margin-bottom: 0.35rem;
    }

    .panel h3 {
      font-size: 1.12rem;
      font-weight: 700;
      color: #f1f5f9;
    }

    .panel .panel-subtitle {
      font-size: 0.85rem;
      color: var(--muted);
      margin-bottom: 1.1rem;
    }

    .form-group {
      margin-bottom: 0.9rem;
    }

    .form-group label {
      display: block;
      font-size: 0.82rem;
      font-weight: 600;
      color: #cbd5e1;
      margin-bottom: 0.32rem;
    }

    .form-row {
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
      gap: 0.8rem;
    }

    textarea.form-control {
      resize: vertical;
      min-height: 82px;
    }

    .coordinator-toggle-box {
      display: flex;
      align-items: center;
      gap: 0.65rem;
      background: var(--input-bg);
      border: 1px solid var(--border);
      border-radius: 10px;
      padding: 0.75rem 0.9rem;
      margin-top: 1.15rem;
      cursor: pointer;
      font-size: 0.88rem;
      font-weight: 600;
      color: #e2e8f0;
    }

    .coordinator-toggle-box input {
      width: 17px;
      height: 17px;
      accent-color: var(--accent);
      cursor: pointer;
    }

    .proposal-subpanel {
      margin-top: 1rem;
      padding-top: 1rem;
      border-top: 1px solid rgba(148, 163, 184, 0.2);
    }

    .proposal-subpanel h4 {
      font-size: 1rem;
      font-weight: 700;
      margin-bottom: 0.25rem;
      color: var(--accent);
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

    .btn-primary:disabled {
      cursor: not-allowed;
      opacity: 0.5;
    }

    .locked-note {
      background: rgba(15, 23, 42, 0.75);
      border: 1px dashed var(--border);
      border-radius: 10px;
      padding: 0.75rem 0.9rem;
      font-size: 0.84rem;
      color: var(--muted);
      margin-bottom: 0.9rem;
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
      vertical-align: top;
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
          <p>Department of Information Science &amp; Engineering &bull; Campus Events &amp; Notices</p>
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

    <section class="identity-bar" aria-label="Role and identity switcher">
      <div class="identity-top">
        <div class="role-switch" role="tablist" aria-label="Select role">
          <button
            type="button"
            id="role-student-btn"
            class="role-btn {{ 'active' if active_role == 'student' else '' }}"
            data-role="student"
          >
            Student
          </button>
          <button
            type="button"
            id="role-teacher-btn"
            class="role-btn {{ 'active' if active_role == 'teacher' else '' }}"
            data-role="teacher"
          >
            Teacher
          </button>
        </div>

        <span
          id="role-status-badge"
          class="badge {{ 'badge-role-student' if active_role == 'student' else 'badge-role-teacher' }}"
        >
          {{ 'Student Mode: Event Registration Only' if active_role == 'student' else 'Teacher Mode: Can Post Events' }}
        </span>
      </div>

      <div class="identity-fields">
        <div class="form-group" style="margin-bottom: 0;">
          <label for="identity-name">Full Name</label>
          <input
            type="text"
            id="identity-name"
            class="form-control"
            value="{{ identity_name }}"
            placeholder="Enter your full name"
          />
        </div>

        <div id="student-id-wrap" class="form-group {{ 'hidden' if active_role != 'student' else '' }}" style="margin-bottom: 0;">
          <label for="identity-usn">Student USN</label>
          <input
            type="text"
            id="identity-usn"
            class="form-control"
            value="{{ identity_usn }}"
            placeholder="e.g., 4VV22IS001"
          />
        </div>

        <div id="teacher-id-wrap" class="form-group {{ 'hidden' if active_role != 'teacher' else '' }}" style="margin-bottom: 0;">
          <label for="identity-emp-id">Teacher Employee ID (emp_id)</label>
          <input
            type="text"
            id="identity-emp-id"
            class="form-control"
            value="{{ identity_emp_id }}"
            placeholder="e.g., EMP104"
          />
        </div>
      </div>
    </section>

    {% if feedback %}
    <div class="flash-banner {{ 'flash-error' if feedback.is_error else 'flash-success' }}" role="status">
      <span>{{ feedback.message }}</span>
      <span class="pod-chip">Pod: {{ pod_name }}</span>
    </div>
    {% endif %}

    <div class="section-bar">
      <h2>Campus Events Dashboard</h2>
      <span id="event-counter">Showing {{ events|length }} of {{ events|length }} events &bull; High-Availability Cluster</span>
    </div>

    <div class="toolbar">
      <div class="filter-group" role="group" aria-label="Filter events by category">
        <button type="button" class="filter-btn active" data-filter="All">All</button>
        <button type="button" class="filter-btn" data-filter="Event">Event</button>
        <button type="button" class="filter-btn" data-filter="Workshop">Workshop</button>
        <button type="button" class="filter-btn" data-filter="Seminar">Seminar</button>
        <button type="button" class="filter-btn" data-filter="Placement">Placement</button>
      </div>
      <div class="search-wrap">
        <input
          type="search"
          id="event-search"
          class="search-input"
          placeholder="Search events by title, venue, category, or date..."
          aria-label="Search events"
        />
      </div>
    </div>

    <main class="grid" id="events-grid">
      {% for ev in events %}
      {% set meta = category_meta.get(ev.category, category_meta['Event']) %}
      <article
        class="card event-card"
        data-category="{{ ev.category }}"
        data-search="{{ (ev.title ~ ' ' ~ ev.category ~ ' ' ~ ev.date ~ ' ' ~ ev.venue ~ ' ' ~ ev.description)|lower }}"
      >
        <div>
          <div class="card-top">
            <span class="category">{{ ev.category }}</span>
            <span class="status-tag {{ meta.status_class }}">{{ meta.status }}</span>
          </div>
          <h3>{{ ev.title }}</h3>
          <p>{{ ev.description }}</p>
        </div>
        <div class="card-bottom">
          <div class="event-meta">
            <span>Date: <strong>{{ ev.date }}</strong></span>
            <span>Venue: <strong>{{ ev.venue }}</strong></span>
          </div>
          <form
            action="/delete-event/{{ ev.id }}"
            method="POST"
            class="delete-event-form teacher-auth-form {{ 'hidden' if not (active_role == 'teacher' and identity_name and identity_emp_id) else '' }}"
          >
            <input type="hidden" name="role" value="teacher" />
            <input type="hidden" name="teacher_name" class="sync-teacher-name" value="{{ identity_name }}" />
            <input type="hidden" name="emp_id" class="sync-emp-id" value="{{ identity_emp_id }}" />
            <button type="submit" class="btn-danger-sm">Delete</button>
          </form>
        </div>
      </article>
      {% endfor %}
    </main>

    <div class="empty-state" id="empty-events">
      No campus events match your current filter or search query.
    </div>

    <section class="workspace-grid">
      <div id="student-register-section" class="panel {{ 'hidden' if active_role != 'student' else '' }}">
        <div class="panel-header">
          <h3>Student Event Registration</h3>
          <span class="badge badge-role-student">Student Only</span>
        </div>
        <p class="panel-subtitle">Select an upcoming campus event to register using your Name and USN.</p>
        <form id="register-form" action="/register" method="POST">
          <input type="hidden" name="role" value="student" />
          <div class="form-row">
            <div class="form-group">
              <label for="reg-student-name">Student Name</label>
              <input
                type="text"
                id="reg-student-name"
                name="student_name"
                class="form-control sync-student-name"
                value="{{ identity_name }}"
                placeholder="e.g., Rohan Verma"
                required
              />
            </div>
            <div class="form-group">
              <label for="reg-usn">USN</label>
              <input
                type="text"
                id="reg-usn"
                name="usn"
                class="form-control sync-student-usn"
                value="{{ identity_usn }}"
                placeholder="e.g., 4VV22IS001"
                required
              />
            </div>
          </div>
          <div class="form-group">
            <label for="reg-event">Choose Campus Event</label>
            <select id="reg-event" name="event" class="form-control" required>
              {% for ev in events %}
              <option value="{{ ev.title }}">{{ ev.title }} ({{ ev.date }} &bull; {{ ev.venue }})</option>
              {% endfor %}
            </select>
          </div>
          <button type="submit" class="btn-primary">Register for Event</button>
        </form>

        <label class="coordinator-toggle-box" for="coordinator-toggle">
          <input type="checkbox" id="coordinator-toggle" {{ 'checked' if show_coordinator_form else '' }} />
          <span>I am a Student Coordinator (Request to Post Event)</span>
        </label>

        <div id="propose-event-wrapper" class="proposal-subpanel {{ 'hidden' if not show_coordinator_form else '' }}">
          <h4>Propose Event for Approval</h4>
          <p class="panel-subtitle">Proposals require Teacher approval before appearing on the live Campus Events Dashboard.</p>
          <form id="propose-event-form" action="/propose-event" method="POST">
            <input type="hidden" name="role" value="student" />
            <input type="hidden" name="is_coordinator" value="true" />
            <input type="hidden" name="student_name" class="sync-student-name" value="{{ identity_name }}" />
            <input type="hidden" name="usn" class="sync-student-usn" value="{{ identity_usn }}" />

            <div class="form-row">
              <div class="form-group">
                <label for="prop-title">Event Title</label>
                <input
                  type="text"
                  id="prop-title"
                  name="title"
                  class="form-control"
                  placeholder="e.g., Robotics Mini-Challenge"
                  required
                />
              </div>
              <div class="form-group">
                <label for="prop-category">Category</label>
                <select id="prop-category" name="category" class="form-control" required>
                  <option value="Event">Event</option>
                  <option value="Workshop">Workshop</option>
                  <option value="Seminar">Seminar</option>
                  <option value="Placement">Placement</option>
                </select>
              </div>
            </div>
            <div class="form-row">
              <div class="form-group">
                <label for="prop-date">Date</label>
                <input
                  type="text"
                  id="prop-date"
                  name="date"
                  class="form-control"
                  placeholder="e.g., Jan 14"
                  required
                />
              </div>
              <div class="form-group">
                <label for="prop-venue">Venue</label>
                <input
                  type="text"
                  id="prop-venue"
                  name="venue"
                  class="form-control"
                  placeholder="e.g., Innovation Lab"
                  required
                />
              </div>
            </div>
            <div class="form-group">
              <label for="prop-description">Description</label>
              <textarea
                id="prop-description"
                name="description"
                class="form-control"
                placeholder="Provide event details for faculty review..."
                required
              ></textarea>
            </div>
            <button type="submit" class="btn-primary">Submit Proposal for Teacher Approval</button>
          </form>
        </div>
      </div>

      <div id="post-event-locked-card" class="panel panel-locked {{ 'hidden' if active_role != 'student' else '' }}">
        <div class="panel-header">
          <h3>Post New Event / Notice</h3>
          <span class="badge badge-role-student">Student Mode: Event Registration Only</span>
        </div>
        <p class="panel-subtitle">Only faculty members with a valid Employee ID can publish or delete events directly.</p>
        <div class="locked-note">
          Switch the top role selector to <strong>Teacher</strong> and enter your Name &amp; <code>emp_id</code> to publish events, delete events, or review Student Coordinator proposals.
        </div>
        <button type="button" class="btn-primary" disabled>Post Event Disabled in Student Mode</button>
      </div>

      <div id="teacher-post-section" class="panel {{ 'hidden' if active_role != 'teacher' else '' }}">
        <div class="panel-header">
          <h3>Post New Event / Notice</h3>
          <span class="badge badge-role-teacher">Teacher Only</span>
        </div>
        <p class="panel-subtitle">Published events appear on the Campus Events Dashboard and Student Registration dropdown immediately.</p>
        <form id="add-event-form" action="/add-event" method="POST">
          <input type="hidden" name="role" value="teacher" />
          <div class="form-row">
            <div class="form-group">
              <label for="post-teacher-name">Teacher Name</label>
              <input
                type="text"
                id="post-teacher-name"
                name="teacher_name"
                class="form-control sync-teacher-name"
                value="{{ identity_name }}"
                placeholder="e.g., Dr. Meera Kulkarni"
                required
              />
            </div>
            <div class="form-group">
              <label for="post-emp-id">Employee ID (emp_id)</label>
              <input
                type="text"
                id="post-emp-id"
                name="emp_id"
                class="form-control sync-emp-id"
                value="{{ identity_emp_id }}"
                placeholder="e.g., EMP104"
                required
              />
            </div>
          </div>
          <div class="form-row">
            <div class="form-group">
              <label for="post-title">Event Title</label>
              <input
                type="text"
                id="post-title"
                name="title"
                class="form-control"
                placeholder="e.g., Kubernetes Hands-On Lab"
                required
              />
            </div>
            <div class="form-group">
              <label for="post-category">Category</label>
              <select id="post-category" name="category" class="form-control" required>
                <option value="Event">Event</option>
                <option value="Workshop">Workshop</option>
                <option value="Seminar">Seminar</option>
                <option value="Placement">Placement</option>
              </select>
            </div>
          </div>
          <div class="form-row">
            <div class="form-group">
              <label for="post-date">Date</label>
              <input
                type="text"
                id="post-date"
                name="date"
                class="form-control"
                placeholder="e.g., Jan 10"
                required
              />
            </div>
            <div class="form-group">
              <label for="post-venue">Venue</label>
              <input
                type="text"
                id="post-venue"
                name="venue"
                class="form-control"
                placeholder="e.g., ISE Seminar Hall"
                required
              />
            </div>
          </div>
          <div class="form-group">
            <label for="post-description">Description</label>
            <textarea
              id="post-description"
              name="description"
              class="form-control"
              placeholder="Describe the event agenda, eligibility, or prerequisites..."
              required
            ></textarea>
          </div>
          <button type="submit" class="btn-primary">Publish Event to Dashboard</button>
        </form>
      </div>
    </section>

    <section
      id="pending-requests-section"
      class="table-panel {{ 'hidden' if not (active_role == 'teacher' and identity_emp_id) else '' }}"
    >
      <div class="table-header">
        <h3>Pending Coordinator Requests</h3>
        <span class="count-pill">Pending: {{ pending_events|length }}</span>
      </div>
      {% if pending_events %}
      <div class="table-wrap">
        <table>
          <thead>
            <tr>
              <th>Title</th>
              <th>Coordinator Name</th>
              <th>USN</th>
              <th>Date</th>
              <th>Venue</th>
              <th>Status</th>
              <th>Actions</th>
            </tr>
          </thead>
          <tbody>
            {% for req in pending_events %}
            <tr>
              <td>
                <strong>{{ req.title }}</strong><br />
                <small style="color: var(--muted);">{{ req.category }} &bull; {{ req.description }}</small>
              </td>
              <td>{{ req.coordinator_name }}</td>
              <td><code>{{ req.usn }}</code></td>
              <td>{{ req.date }}</td>
              <td>{{ req.venue }}</td>
              <td><span class="status-tag status-active">{{ req.status }}</span></td>
              <td>
                <div class="action-row">
                  <form action="/approve-event/{{ req.req_id }}" method="POST" class="teacher-auth-form">
                    <input type="hidden" name="role" value="teacher" />
                    <input type="hidden" name="teacher_name" class="sync-teacher-name" value="{{ identity_name }}" />
                    <input type="hidden" name="emp_id" class="sync-emp-id" value="{{ identity_emp_id }}" />
                    <button type="submit" class="btn-approve-sm">Approve</button>
                  </form>
                  <form action="/reject-event/{{ req.req_id }}" method="POST" class="teacher-auth-form">
                    <input type="hidden" name="role" value="teacher" />
                    <input type="hidden" name="teacher_name" class="sync-teacher-name" value="{{ identity_name }}" />
                    <input type="hidden" name="emp_id" class="sync-emp-id" value="{{ identity_emp_id }}" />
                    <button type="submit" class="btn-danger-sm">Reject</button>
                  </form>
                </div>
              </td>
            </tr>
            {% endfor %}
          </tbody>
        </table>
      </div>
      {% else %}
      <p style="color: var(--muted); font-size: 0.9rem;">No pending Student Coordinator event requests at the moment.</p>
      {% endif %}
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
              <th>Event Name</th>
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
      const studentBtn = document.getElementById("role-student-btn");
      const teacherBtn = document.getElementById("role-teacher-btn");
      const roleBadge = document.getElementById("role-status-badge");
      const studentIdWrap = document.getElementById("student-id-wrap");
      const teacherIdWrap = document.getElementById("teacher-id-wrap");
      const studentSection = document.getElementById("student-register-section");
      const lockedPostCard = document.getElementById("post-event-locked-card");
      const teacherSection = document.getElementById("teacher-post-section");
      const pendingSection = document.getElementById("pending-requests-section");
      const deleteForms = document.querySelectorAll(".delete-event-form");

      const identityName = document.getElementById("identity-name");
      const identityUsn = document.getElementById("identity-usn");
      const identityEmpId = document.getElementById("identity-emp-id");
      const coordinatorToggle = document.getElementById("coordinator-toggle");
      const proposeWrapper = document.getElementById("propose-event-wrapper");

      let currentRole = "{{ active_role }}";

      function syncFieldGroup(selector, value) {
        document.querySelectorAll(selector).forEach((el) => {
          if (el.value !== value) {
            el.value = value;
          }
        });
      }

      function updateTeacherControls() {
        const isTeacher = currentRole === "teacher";
        const hasName = (identityName.value || "").trim().length > 0;
        const hasEmpId = (identityEmpId.value || "").trim().length > 0;

        deleteForms.forEach((form) => {
          form.classList.toggle("hidden", !(isTeacher && hasName && hasEmpId));
        });
        if (pendingSection) {
          pendingSection.classList.toggle("hidden", !(isTeacher && hasEmpId));
        }
      }

      function setRole(role) {
        currentRole = role;
        const isStudent = role === "student";
        studentBtn.classList.toggle("active", isStudent);
        teacherBtn.classList.toggle("active", !isStudent);

        roleBadge.textContent = isStudent
          ? "Student Mode: Event Registration Only"
          : "Teacher Mode: Can Post Events";
        roleBadge.className = "badge " + (isStudent ? "badge-role-student" : "badge-role-teacher");

        studentIdWrap.classList.toggle("hidden", !isStudent);
        teacherIdWrap.classList.toggle("hidden", isStudent);
        studentSection.classList.toggle("hidden", !isStudent);
        lockedPostCard.classList.toggle("hidden", !isStudent);
        teacherSection.classList.toggle("hidden", isStudent);

        updateTeacherControls();
      }

      studentBtn.addEventListener("click", () => setRole("student"));
      teacherBtn.addEventListener("click", () => setRole("teacher"));

      identityName.addEventListener("input", () => {
        syncFieldGroup(".sync-student-name", identityName.value);
        syncFieldGroup(".sync-teacher-name", identityName.value);
        updateTeacherControls();
      });

      identityUsn.addEventListener("input", () => {
        syncFieldGroup(".sync-student-usn", identityUsn.value);
      });

      identityEmpId.addEventListener("input", () => {
        syncFieldGroup(".sync-emp-id", identityEmpId.value);
        updateTeacherControls();
      });

      document.querySelectorAll(".sync-student-name").forEach((el) => {
        el.addEventListener("input", () => {
          identityName.value = el.value;
          syncFieldGroup(".sync-student-name", el.value);
          syncFieldGroup(".sync-teacher-name", el.value);
          updateTeacherControls();
        });
      });

      document.querySelectorAll(".sync-teacher-name").forEach((el) => {
        el.addEventListener("input", () => {
          identityName.value = el.value;
          syncFieldGroup(".sync-teacher-name", el.value);
          syncFieldGroup(".sync-student-name", el.value);
          updateTeacherControls();
        });
      });

      document.querySelectorAll(".sync-student-usn").forEach((el) => {
        el.addEventListener("input", () => {
          identityUsn.value = el.value;
          syncFieldGroup(".sync-student-usn", el.value);
        });
      });

      document.querySelectorAll(".sync-emp-id").forEach((el) => {
        el.addEventListener("input", () => {
          identityEmpId.value = el.value;
          syncFieldGroup(".sync-emp-id", el.value);
          updateTeacherControls();
        });
      });

      document.querySelectorAll(".teacher-auth-form").forEach((form) => {
        form.addEventListener("submit", () => {
          syncFieldGroup(".sync-teacher-name", identityName.value);
          syncFieldGroup(".sync-emp-id", identityEmpId.value);
        });
      });

      const proposeForm = document.getElementById("propose-event-form");
      if (proposeForm) {
        proposeForm.addEventListener("submit", (e) => {
          syncFieldGroup(".sync-student-name", identityName.value);
          syncFieldGroup(".sync-student-usn", identityUsn.value);
          if (!(identityName.value || "").trim() || !(identityUsn.value || "").trim()) {
            e.preventDefault();
            alert("Please enter both your Full Name and Student USN in the identity bar before submitting a proposal.");
            if (!(identityName.value || "").trim()) {
              identityName.focus();
            } else {
              identityUsn.focus();
            }
          }
        });
      }

      if (coordinatorToggle && proposeWrapper) {
        coordinatorToggle.addEventListener("change", () => {
          proposeWrapper.classList.toggle("hidden", !coordinatorToggle.checked);
        });
      }

      // Dashboard category filter + live search.
      const filterButtons = document.querySelectorAll(".filter-btn");
      const searchInput = document.getElementById("event-search");
      const cards = document.querySelectorAll(".event-card");
      const emptyState = document.getElementById("empty-events");
      const counter = document.getElementById("event-counter");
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
        counter.textContent = `Showing ${visibleCount} of ${totalCount} events • High-Availability Cluster`;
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
      updateTeacherControls();
    })();
  </script>
</body>
</html>
"""


def get_payload():
    """Extract request payload uniformly from JSON or HTML form data."""
    if request.is_json:
        return request.get_json(silent=True) or {}
    return request.form


def is_truthy(val):
    """Interpret checkbox/JSON boolean flags consistently."""
    if isinstance(val, bool):
        return val
    return str(val or "").strip().lower() in ("1", "true", "yes", "on")


def validate_teacher_auth(payload):
    """Return (teacher_name, emp_id, error_response) for teacher-only actions."""
    role = (payload.get("role") or "").strip().lower()
    teacher_name = (payload.get("teacher_name") or payload.get("name") or "").strip()
    emp_id = (payload.get("emp_id") or "").strip().upper()

    if (role and role != "teacher") or not emp_id:
        return (
            teacher_name,
            emp_id,
            render_board(
                feedback={
                    "is_error": True,
                    "message": "Unauthorized: A valid Teacher emp_id is required for this action.",
                },
                status_code=403,
                active_role="student" if role == "student" else "teacher",
                identity_name=teacher_name,
                identity_emp_id=emp_id,
            ),
        )
    return teacher_name, emp_id, None


def render_board(
    feedback=None,
    status_code=200,
    active_role="student",
    identity_name="",
    identity_usn="",
    identity_emp_id="",
    show_coordinator_form=False,
):
    """Render the role-based Campus Notice Board page with current state."""
    pod_name = socket.gethostname()
    with DATA_LOCK:
        events_snapshot = list(EVENTS)
        pending_snapshot = list(pending_events)
        registrations_snapshot = list(REGISTRATIONS)

    html = render_template_string(
        HTML_TEMPLATE,
        events=events_snapshot,
        pending_events=pending_snapshot,
        registrations=registrations_snapshot,
        category_meta=CATEGORY_META,
        pod_name=pod_name,
        version=APP_VERSION,
        feedback=feedback,
        active_role=active_role,
        identity_name=identity_name,
        identity_usn=identity_usn,
        identity_emp_id=identity_emp_id,
        show_coordinator_form=show_coordinator_form,
    )
    return html, status_code


@app.route("/")
def index():
    """Render the Campus Notice Board with live pod hostname and version."""
    return render_board()


@app.route("/register", methods=["POST"])
def register():
    """Handle Student-only event registration with mandatory Name and USN."""
    payload = get_payload()
    role = (payload.get("role") or "student").strip().lower()
    student_name = (payload.get("student_name") or payload.get("name") or "").strip()
    usn = (payload.get("usn") or "").strip().upper()
    event_name = (payload.get("event") or "").strip()

    if role != "student":
        return render_board(
            feedback={
                "is_error": True,
                "message": "Only Students can register for events. Switch to Student mode.",
            },
            status_code=403,
            active_role=role if role in ("student", "teacher") else "student",
            identity_name=student_name,
            identity_usn=usn,
        )

    if not student_name or not usn or not event_name:
        return render_board(
            feedback={
                "is_error": True,
                "message": "Student registration requires a valid Name, USN, and Event selection.",
            },
            status_code=400,
            active_role="student",
            identity_name=student_name,
            identity_usn=usn,
        )

    pod_name = socket.gethostname()
    entry = {
        "student_name": student_name,
        "usn": usn,
        "event": event_name,
        "pod": pod_name,
        "registered_at": datetime.now().strftime("%I:%M %p"),
    }

    with DATA_LOCK:
        REGISTRATIONS.append(entry)

    return render_board(
        feedback={
            "is_error": False,
            "message": f"Registered {student_name} ({usn}) for '{event_name}' on Pod {pod_name}.",
        },
        status_code=200,
        active_role="student",
        identity_name=student_name,
        identity_usn=usn,
    )


@app.route("/propose-event", methods=["POST"])
def propose_event():
    """Allow a Student Coordinator (with Name, USN, and flag) to submit an event for teacher approval."""
    global NEXT_REQUEST_ID

    payload = get_payload()
    role = (payload.get("role") or "student").strip().lower()
    student_name = (payload.get("student_name") or payload.get("name") or "").strip()
    usn = (payload.get("usn") or "").strip().upper()
    coordinator_flag = is_truthy(payload.get("is_coordinator"))
    title = (payload.get("title") or "").strip()
    category = (payload.get("category") or "Event").strip()
    date = (payload.get("date") or "").strip()
    venue = (payload.get("venue") or "").strip()
    description = (payload.get("description") or payload.get("message") or "").strip()

    if role != "student":
        return render_board(
            feedback={
                "is_error": True,
                "message": "Event proposals are for Student Coordinators. Teachers can publish directly.",
            },
            status_code=403,
            active_role="teacher" if role == "teacher" else "student",
            identity_name=student_name,
        )

    if not coordinator_flag:
        return render_board(
            feedback={
                "is_error": True,
                "message": "Please confirm you are a Student Coordinator before submitting an event proposal.",
            },
            status_code=400,
            active_role="student",
            identity_name=student_name,
            identity_usn=usn,
            show_coordinator_form=True,
        )

    if not student_name or not usn or not title or not date or not venue or not description:
        return render_board(
            feedback={
                "is_error": True,
                "message": "Coordinator proposal requires Name, USN, Event Title, Date, Venue, and Description.",
            },
            status_code=400,
            active_role="student",
            identity_name=student_name,
            identity_usn=usn,
            show_coordinator_form=True,
        )

    if category not in CATEGORY_META:
        category = "Event"

    with DATA_LOCK:
        req_id = NEXT_REQUEST_ID
        NEXT_REQUEST_ID += 1
        proposal = {
            "req_id": req_id,
            "title": title,
            "category": category,
            "date": date,
            "venue": venue,
            "description": description,
            "coordinator_name": student_name,
            "usn": usn,
            "status": "Pending Teacher Approval",
        }
        pending_events.append(proposal)

    return render_board(
        feedback={
            "is_error": False,
            "message": f"Proposal '{title}' submitted by {student_name} ({usn}) — Pending Teacher Approval.",
        },
        status_code=200,
        active_role="student",
        identity_name=student_name,
        identity_usn=usn,
        show_coordinator_form=True,
    )


@app.route("/add-event", methods=["POST"])
def add_event():
    """Handle Teacher-only event posting with mandatory Name and emp_id."""
    global NEXT_EVENT_ID

    payload = get_payload()
    teacher_name, emp_id, auth_error = validate_teacher_auth(payload)
    if auth_error:
        return auth_error

    title = (payload.get("title") or "").strip()
    category = (payload.get("category") or "Event").strip()
    date = (payload.get("date") or "").strip()
    venue = (payload.get("venue") or "").strip()
    description = (payload.get("description") or payload.get("message") or "").strip()

    if not teacher_name or not title or not date or not venue or not description:
        return render_board(
            feedback={
                "is_error": True,
                "message": "Teacher event posting requires Teacher Name, emp_id, Title, Date, Venue, and Description.",
            },
            status_code=400,
            active_role="teacher",
            identity_name=teacher_name,
            identity_emp_id=emp_id,
        )

    if category not in CATEGORY_META:
        category = "Event"

    with DATA_LOCK:
        event_id = NEXT_EVENT_ID
        NEXT_EVENT_ID += 1
        new_event = {
            "id": event_id,
            "title": title,
            "category": category,
            "date": date,
            "venue": venue,
            "description": description,
            "posted_by": f"{teacher_name} ({emp_id})",
        }
        EVENTS.insert(0, new_event)

    return render_board(
        feedback={
            "is_error": False,
            "message": f"Event '{title}' ({category}) published by {teacher_name} ({emp_id}).",
        },
        status_code=200,
        active_role="teacher",
        identity_name=teacher_name,
        identity_emp_id=emp_id,
    )


@app.route("/delete-event/<event_id>", methods=["POST"])
def delete_event(event_id):
    """Delete an event from the live dashboard; authorized only for Teachers with emp_id."""
    payload = get_payload()
    teacher_name, emp_id, auth_error = validate_teacher_auth(payload)
    if auth_error:
        return auth_error

    removed = None
    with DATA_LOCK:
        for idx, ev in enumerate(EVENTS):
            if str(ev["id"]) == str(event_id):
                removed = EVENTS.pop(idx)
                break

    if not removed:
        return render_board(
            feedback={
                "is_error": True,
                "message": f"Event '{event_id}' was not found.",
            },
            status_code=404,
            active_role="teacher",
            identity_name=teacher_name,
            identity_emp_id=emp_id,
        )

    return render_board(
        feedback={
            "is_error": False,
            "message": f"Event '{removed['title']}' deleted by Teacher ({emp_id}).",
        },
        status_code=200,
        active_role="teacher",
        identity_name=teacher_name,
        identity_emp_id=emp_id,
    )


@app.route("/approve-event/<req_id>", methods=["POST"])
def approve_event(req_id):
    """Approve a pending Student Coordinator proposal and publish it to the live dashboard."""
    global NEXT_EVENT_ID

    payload = get_payload()
    teacher_name, emp_id, auth_error = validate_teacher_auth(payload)
    if auth_error:
        return auth_error

    approved = None
    with DATA_LOCK:
        for idx, req in enumerate(pending_events):
            if str(req["req_id"]) == str(req_id):
                approved = pending_events.pop(idx)
                event_id = NEXT_EVENT_ID
                NEXT_EVENT_ID += 1
                EVENTS.insert(
                    0,
                    {
                        "id": event_id,
                        "title": approved["title"],
                        "category": approved["category"],
                        "date": approved["date"],
                        "venue": approved["venue"],
                        "description": approved["description"],
                        "posted_by": (
                            f"{approved['coordinator_name']} ({approved['usn']}) "
                            f"• Approved by {emp_id}"
                        ),
                    },
                )
                break

    if not approved:
        return render_board(
            feedback={
                "is_error": True,
                "message": f"Pending request '{req_id}' was not found.",
            },
            status_code=404,
            active_role="teacher",
            identity_name=teacher_name,
            identity_emp_id=emp_id,
        )

    return render_board(
        feedback={
            "is_error": False,
            "message": f"Approved '{approved['title']}' — now live on the Campus Events Dashboard.",
        },
        status_code=200,
        active_role="teacher",
        identity_name=teacher_name,
        identity_emp_id=emp_id,
    )


@app.route("/reject-event/<req_id>", methods=["POST"])
def reject_event(req_id):
    """Reject and remove a pending Student Coordinator proposal."""
    payload = get_payload()
    teacher_name, emp_id, auth_error = validate_teacher_auth(payload)
    if auth_error:
        return auth_error

    rejected = None
    with DATA_LOCK:
        for idx, req in enumerate(pending_events):
            if str(req["req_id"]) == str(req_id):
                rejected = pending_events.pop(idx)
                break

    if not rejected:
        return render_board(
            feedback={
                "is_error": True,
                "message": f"Pending request '{req_id}' was not found.",
            },
            status_code=404,
            active_role="teacher",
            identity_name=teacher_name,
            identity_emp_id=emp_id,
        )

    return render_board(
        feedback={
            "is_error": False,
            "message": f"Rejected event proposal '{rejected['title']}' ({emp_id}).",
        },
        status_code=200,
        active_role="teacher",
        identity_name=teacher_name,
        identity_emp_id=emp_id,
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
