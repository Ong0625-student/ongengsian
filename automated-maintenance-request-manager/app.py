# app.py
import gradio as gr
import os, datetime, sqlite3, requests
from db import query, init_schema
from ai_agent import categorize_and_prioritize
from vector_search import search_solutions
from email_utils import send_email          # ✅ 改动：引入 Gmail 发送函数
from calendar_utils import create_ics       # ✅ 改动：使用单事件 ICS 生成函数

DB_PATH = os.environ.get("DB_PATH", "maintenance.db")
UPLOAD_DIR = "uploads"

def ensure_upload_dir():
    os.makedirs(UPLOAD_DIR, exist_ok=True)

def get_tenant_choices():
    rows = query("SELECT tenant_id, first_name || ' ' || last_name || ' | ' || unit_number FROM tenants")
    return [r[1] for r in rows]

def label_to_tenant_id(label: str):
    row = query("SELECT tenant_id FROM tenants WHERE (first_name || ' ' || last_name || ' | ' || unit_number)=?", (label,), fetch="one")
    return row[0] if row else None

def get_vendors_by_category(category):
    mapping = {
        "Plumbing": "Plumbing",
        "Electrical": "Electrical",
        "HVAC": "HVAC",
        "Cleaning": "Cleaning",
        "General": None
    }
    spec = mapping.get(category)
    if spec:
        rows = query("SELECT vendor_id, company_name || ' (' || specialization || ')' FROM vendors WHERE specialization=?", (spec,))
    else:
        rows = query("SELECT vendor_id, company_name || ' (' || specialization || ')' FROM vendors")
    return rows

def external_weather(date_obj, lat=3.1390, lon=101.6869):
    try:
        url = f"https://api.open-meteo.com/v1/forecast?latitude={lat}&longitude={lon}&daily=temperature_2m_max,temperature_2m_min,precipitation_sum&timezone=Asia%2FKuala_Lumpur&start_date={date_obj}&end_date={date_obj}"
        r = requests.get(url, timeout=8)
        data = r.json()
        d = data["daily"]
        return f"Weather {d['time'][0]} — Max {d['temperature_2m_max'][0]}°C, Min {d['temperature_2m_min'][0]}°C, Rain {d['precipitation_sum'][0]} mm"
    except Exception as e:
        return f"(Weather lookup error: {e})"

# --- submit_request 函数 ---
def submit_request(tenant_label, description, preferred_date, file):
    ensure_upload_dir()
    if not tenant_label or not description:
        return "Please select a tenant and enter a description.", None

    tenant_id = label_to_tenant_id(tenant_label)
    if not tenant_id:
        return "Could not find the selected tenant. Try reloading choices.", None

    category, priority = categorize_and_prioritize(description)

    # Assign first available vendor
    vendor_rows = get_vendors_by_category(category)
    assigned_vendor_id = vendor_rows[0][0] if vendor_rows else None

    # Save upload
    attachment_path = None
    if file is not None:
        base = os.path.basename(file.name)
        save_path = os.path.join(UPLOAD_DIR, f"{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}_{base}")
        with open(file.name, "rb") as src, open(save_path, "wb") as dst:
            dst.write(src.read())
        attachment_path = save_path

    # Insert ticket
    query("""INSERT INTO maintenance_requests(tenant_id, category, subcategory, description, priority, status, scheduled_date, assigned_vendor_id, attachment_path)
             VALUES(?,?,?,?,?,?,?,?,?)""",
          (tenant_id, category, None, description, priority, "New", preferred_date or None, assigned_vendor_id, attachment_path), fetch=None)

    # Suggest solutions
    top_solutions = search_solutions(description, top_k=3)
    sol_lines = []
    for s in top_solutions:
        sol_lines.append(f"- [{s['issue_category']}] {s['problem_description']}\n  Steps: {s['solution_steps']}\n  Est. Cost: {s['estimated_cost']} | Time: {s['estimated_time']} | Level: {s['difficulty_level']} (score={s['similarity']:.2f})")
    sol_text = "\n".join(sol_lines) if sol_lines else "No similar solutions found."

    # --- Weather + Calendar ICS 文件生成 ---
    ics_path = None
    weather_text = ""
    if preferred_date:
        weather_text = external_weather(preferred_date)

        # ✅ 改动：安全解析日期（兼容 2025-8-22 / 2025-08-22）
        try:
            dt = datetime.datetime.strptime(preferred_date, "%Y-%m-%d")
        except ValueError:
            return f"⚠️ Invalid date format: {preferred_date}. Please use YYYY-MM-DD.", None
        dt = dt.replace(hour=10, minute=0)  # 默认 10:00am

        # ✅ 改动：生成 ICS 文件
        ics_path = create_ics(
            summary=f"Maintenance: {category}",
            start_dt=dt,
            duration_minutes=60,
            location="Tenant unit"
        )

    # ✅ 改动：邮件通知
    tenant_email_row = query("SELECT email FROM tenants WHERE tenant_id=?", (tenant_id,), fetch="one")
    tenant_email = tenant_email_row[0] if tenant_email_row else "tenant@gmail.com"
    vendor_email = None
    if assigned_vendor_id:
        vr = query("SELECT email FROM vendors WHERE vendor_id=?", (assigned_vendor_id,), fetch="one")
        vendor_email = vr[0] if vr else None

    subject = f"[Maintenance] New request ({category}, {priority})"
    html = f"<p>Category: <b>{category}</b><br>Priority: <b>{priority}</b><br>Description: {description}</p>"

    # ✅ 改动：发送邮件给租户 & 供应商
    send_email(tenant_email, subject, html)
    if vendor_email:
        send_email(vendor_email, subject, html)

    # --- 返回 Gradio Markdown + ICS 文件路径 ---
    message = f"""### ✅ Request submitted
**Category:** {category} | **Priority:** {priority}

**Description:** {description}

**Suggested solutions:**
{sol_text}

{('**'+weather_text+'**') if weather_text else ''}
"""
    return message, ics_path

# --- 其余函数保持不变 ---
def list_recent_requests(n=10):
    rows = query("SELECT request_id, category, priority, status, created_at, scheduled_date FROM maintenance_requests ORDER BY request_id DESC LIMIT ?", (n,))
    if not rows:
        return "No requests yet."
    lines = ["| ID | Category | Priority | Status | Created | Scheduled |",
             "|----|----------|----------|--------|---------|-----------|"]
    for r in rows:
        lines.append(f"| {r[0]} | {r[1]} | {r[2]} | {r[3]} | {r[4]} | {r[5] or '-'} |")
    return "\n".join(lines)

def refresh_tenants():
    return gr.update(choices=get_tenant_choices())

def build_ui():
    with gr.Blocks(title="Automated Maintenance Request Manager") as demo:
        gr.Markdown("# Automated Maintenance Request Manager")

        # --- Tab 1: 提交报修 ---
        with gr.Tab("Submit Request"):
            tenant = gr.Dropdown(label="Tenant", choices=get_tenant_choices())
            desc = gr.Textbox(label="Issue Description", lines=4, placeholder="Describe the issue... e.g., 'water is leaking under the sink'")
            date = gr.Textbox(label="Preferred Date (YYYY-MM-DD)", placeholder="2025-08-25")
            file = gr.File(label="Upload Photo (optional)", file_types=["image"])
            submit = gr.Button("Submit")
            out_md = gr.Markdown()
            out_ics = gr.File(label="Calendar Event (.ics)", interactive=False)  # ✅ 改动：显示 ICS 下载文件

            with gr.Row():
                refresh_btn = gr.Button("↻ Reload Tenants")

            submit.click(fn=submit_request,
                         inputs=[tenant, desc, date, file],
                         outputs=[out_md, out_ics])  # ✅ 改动：ICS 输出
            refresh_btn.click(fn=refresh_tenants, inputs=None, outputs=tenant)

        # --- Tab 2: 最近请求 ---
        with gr.Tab("Recent Requests"):
            refresh = gr.Button("Refresh")
            table = gr.Markdown()
            refresh.click(lambda: list_recent_requests(15), inputs=None, outputs=table)
            table.value = list_recent_requests(15)

        # --- Tab 3: 更新状态 & 分配维修人员 ---
        with gr.Tab("Update Status"):
            request_choices = [f"{r[0]} | {r[1]} | {r[2]}" for r in query("SELECT request_id, category, status FROM maintenance_requests ORDER BY request_id DESC LIMIT 20")]
            req_dropdown = gr.Dropdown(label="Select Request", choices=request_choices)

            new_status = gr.Dropdown(label="New Status", choices=["New", "In Progress", "Completed"])
            update_btn = gr.Button("Update Status")
            update_msg = gr.Markdown()

            vendor_rows = query("SELECT vendor_id, company_name || ' (' || specialization || ')' FROM vendors")
            vendor_choices = [f"{v[0]} | {v[1]}" for v in vendor_rows]
            vendor_dropdown = gr.Dropdown(label="Reassign Vendor", choices=vendor_choices)
            reassign_btn = gr.Button("Reassign Vendor")
            reassign_msg = gr.Markdown()

            def update_status(req_label, status):
                if not req_label or not status:
                    return "⚠️ Please select a request and status."
                req_id = req_label.split(" | ")[0]
                query("UPDATE maintenance_requests SET status=? WHERE request_id=?", (status, req_id))
                return f"✅ Request {req_id} updated to **{status}**"

            def reassign_vendor(req_label, vendor_label):
                if not req_label or not vendor_label:
                    return "⚠️ Please select a request and vendor."
                req_id = req_label.split(" | ")[0]
                vendor_id = vendor_label.split(" | ")[0]
                query("UPDATE maintenance_requests SET assigned_vendor_id=? WHERE request_id=?", (vendor_id, req_id))
                return f"✅ Request {req_id} reassigned to Vendor {vendor_id}"

            update_btn.click(fn=update_status, inputs=[req_dropdown, new_status], outputs=update_msg).then(
                fn=lambda: list_recent_requests(15), inputs=None, outputs=table
            )
            reassign_btn.click(fn=reassign_vendor, inputs=[req_dropdown, vendor_dropdown], outputs=reassign_msg).then(
                fn=lambda: list_recent_requests(15), inputs=None, outputs=table
            )

    return demo

if __name__ == "__main__":
    if not os.path.exists(DB_PATH):
        init_schema()
    app = build_ui()
    app.launch()
