"""
Report Builder (Layer 4)
Generates structured HTML + JSON reports from test run results.
Includes: step timeline, heal log, pass/fail badges, screenshot embeds.
"""
import json
from datetime import datetime
from pathlib import Path

REPORTS_DIR = Path("output/reports")
REPORTS_DIR.mkdir(parents=True, exist_ok=True)


def save_json_report(report: dict) -> str:
    """Save run report as JSON. Returns file path."""
    run_id = report.get("run_id", "unknown")
    path = REPORTS_DIR / f"{run_id}.json"
    path.write_text(json.dumps(report, indent=2), encoding="utf-8")
    return str(path)


def build_html_report(report: dict) -> str:
    """Generate a self-contained HTML report from a run report dict."""
    run_id   = report.get("run_id", "unknown")
    title    = report.get("title", "Test Run")
    url      = report.get("url", "")
    status   = report.get("status", "unknown")
    started  = report.get("started_at", "")
    finished = report.get("finished_at", "")
    total    = report.get("steps_total", 0)
    passed   = report.get("steps_passed", 0)
    failed   = report.get("steps_failed", 0)
    healed   = report.get("locators_healed", 0)
    duration = report.get("duration_ms", 0)
    steps    = report.get("steps", [])

    status_color  = "#22c55e" if status == "passed" else "#ef4444"
    status_emoji  = "✅" if status == "passed" else "❌"
    pass_pct      = round(passed / total * 100) if total else 0

    steps_html = ""
    for i, s in enumerate(steps):
        s_status   = s.get("status", "unknown")
        s_color    = "#22c55e" if s_status == "passed" else "#ef4444"
        s_icon     = "✅" if s_status == "passed" else "❌"
        heal_badge = (
            f'<span style="background:#f59e0b22;color:#f59e0b;'
            f'padding:2px 8px;border-radius:10px;font-size:11px;margin-left:8px;">'
            f'🩹 healed via {s.get("heal_method","")}</span>'
            if s.get("healed") else ""
        )
        screenshot_html = ""
        if s.get("screenshot"):
            screenshot_html = (
                f'<div style="margin-top:8px;">'
                f'<img src="{s["screenshot"]}" style="max-width:600px;border-radius:6px;'
                f'border:1px solid #ef444455;" alt="failure screenshot"/></div>'
            )
        error_html = ""
        if s.get("error"):
            error_html = (
                f'<pre style="background:#1a1a1a;color:#ef4444;padding:10px;'
                f'border-radius:6px;font-size:11px;margin-top:6px;'
                f'white-space:pre-wrap;">{s["error"]}</pre>'
            )

        steps_html += f"""
        <div style="border:1px solid #2a2a3a;border-left:3px solid {s_color};
             border-radius:8px;padding:14px 18px;margin-bottom:10px;">
          <div style="display:flex;align-items:center;gap:10px;">
            <span style="font-size:14px;">{s_icon}</span>
            <span style="font-weight:600;color:#e0e0f0;">{i+1}. [{s.get('action','?').upper()}] {s.get('target','')}</span>
            {heal_badge}
            <span style="margin-left:auto;color:#666;font-size:11px;">{s.get('duration_ms',0)}ms</span>
          </div>
          <div style="margin-top:6px;font-size:12px;color:#888;">
            Locator: <code style="color:#7c6cfc;">{s.get('locator_used','—')}</code>
            &nbsp;·&nbsp; Strategy: <code style="color:#00f5c4;">{s.get('strategy_used','—')}</code>
          </div>
          {error_html}
          {screenshot_html}
        </div>"""

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<title>{title} — Test Report</title>
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{ background: #0a0a12; color: #e0e0f0;
         font-family: 'JetBrains Mono', monospace; padding: 32px 24px; }}
  code {{ font-family: inherit; }}
  .card {{ background: rgba(255,255,255,0.03); border: 1px solid #2a2a3a;
           border-radius: 12px; padding: 20px 24px; margin-bottom: 20px; }}
</style>
</head>
<body>
  <div style="text-align:center;margin-bottom:36px;">
    <div style="font-size:26px;font-weight:800;
         background:linear-gradient(135deg,#00f5c4,#7c6cfc);
         -webkit-background-clip:text;-webkit-text-fill-color:transparent;">
      ⚗️ Agentic AI Test Report
    </div>
    <div style="color:#666;font-size:12px;margin-top:6px;">Run ID: {run_id}</div>
  </div>

  <!-- Summary Card -->
  <div class="card">
    <div style="display:flex;align-items:center;gap:16px;flex-wrap:wrap;">
      <div>
        <div style="font-size:22px;font-weight:800;color:{status_color};">
          {status_emoji} {status.upper()}
        </div>
        <div style="color:#888;font-size:12px;margin-top:4px;">{title}</div>
      </div>
      <div style="margin-left:auto;display:flex;gap:24px;text-align:center;">
        <div><div style="font-size:20px;font-weight:700;color:#22c55e;">{passed}</div>
             <div style="font-size:11px;color:#666;">Passed</div></div>
        <div><div style="font-size:20px;font-weight:700;color:#ef4444;">{failed}</div>
             <div style="font-size:11px;color:#666;">Failed</div></div>
        <div><div style="font-size:20px;font-weight:700;color:#f59e0b;">{healed}</div>
             <div style="font-size:11px;color:#666;">Healed</div></div>
        <div><div style="font-size:20px;font-weight:700;color:#7c6cfc;">{duration}ms</div>
             <div style="font-size:11px;color:#666;">Duration</div></div>
      </div>
    </div>

    <!-- Progress bar -->
    <div style="background:#1a1a2e;border-radius:4px;height:6px;margin-top:16px;">
      <div style="background:#22c55e;width:{pass_pct}%;height:100%;border-radius:4px;"></div>
    </div>
    <div style="font-size:11px;color:#666;margin-top:6px;">{pass_pct}% steps passed</div>
  </div>

  <!-- Meta -->
  <div class="card" style="font-size:12px;color:#888;display:flex;gap:32px;flex-wrap:wrap;">
    <div>🌐 <span style="color:#e0e0f0;">{url}</span></div>
    <div>🕐 Started: <span style="color:#e0e0f0;">{started}</span></div>
    <div>🏁 Finished: <span style="color:#e0e0f0;">{finished}</span></div>
  </div>

  <!-- Steps -->
  <div style="font-weight:700;color:#7c6cfc;margin-bottom:12px;font-size:13px;">
    📋 STEP RESULTS
  </div>
  {steps_html}

  <div style="text-align:center;color:#333;font-size:11px;margin-top:32px;">
    Generated by Agentic AI Test Platform · {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}
  </div>
</body>
</html>"""
    return html


def save_html_report(report: dict) -> str:
    """Save run report as HTML. Returns file path."""
    run_id = report.get("run_id", "unknown")
    path = REPORTS_DIR / f"{run_id}.html"
    path.write_text(build_html_report(report), encoding="utf-8")
    return str(path)


def save_report(report: dict) -> dict:
    """Save both JSON + HTML. Returns dict of paths."""
    return {
        "json": save_json_report(report),
        "html": save_html_report(report),
    }


def list_reports() -> list[dict]:
    """List all saved reports with metadata."""
    reports = []
    for path in sorted(REPORTS_DIR.glob("*.json"), reverse=True):
        try:
            data = json.loads(path.read_text())
            reports.append({
                "run_id": data.get("run_id"),
                "title": data.get("title"),
                "status": data.get("status"),
                "steps_total": data.get("steps_total"),
                "steps_passed": data.get("steps_passed"),
                "locators_healed": data.get("locators_healed"),
                "started_at": data.get("started_at"),
                "json_path": str(path),
                "html_path": str(path).replace(".json", ".html"),
            })
        except Exception:
            continue
    return reports
