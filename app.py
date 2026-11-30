
import os
import sqlite3
from flask import Flask, render_template_string, abort

app = Flask(__name__)

DB_FILE = os.path.join(os.path.dirname(__file__), "SQLite.db")

PAGE = """
<!DOCTYPE html>
<html lang="fa" dir="rtl">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>اطلاعات پرمیت {{ record['tag'] }}</title>
<style>
* { box-sizing: border-box; }
body {
    margin: 0;
    font-family: Tahoma, Arial, sans-serif;
    background: #f1f5f9;
    color: #1e293b;
}
.header {
    background: linear-gradient(135deg,#123b5d,#176b87);
    color: white;
    padding: 28px 20px;
    text-align: center;
}
.header h2 { margin: 0 0 8px; font-size: 20px; }
.header p { margin: 0; font-size: 12px; opacity: .8; }
.container { max-width: 650px; margin: 28px auto; padding: 0 15px; }
.card {
    background: white;
    border-radius: 16px;
    padding: 24px;
    box-shadow: 0 5px 25px #0f172a12;
}
.tag {
    background: #e0f2fe;
    color: #075985;
    border-radius: 10px;
    padding: 15px;
    text-align: center;
    margin-bottom: 22px;
}
.tag small { display: block; margin-bottom: 8px; }
.tag strong { font-size: 27px; direction: ltr; display: block; }
.grid { display: grid; grid-template-columns: 1fr 1fr; gap: 12px; }
.field {
    background: #f8fafc;
    border: 1px solid #e2e8f0;
    padding: 14px;
    border-radius: 10px;
}
.label { color: #64748b; font-size: 12px; margin-bottom: 9px; }
.value { font-size: 14px; font-weight: bold; line-height: 1.9; }
.section { margin-top: 24px; }
.section h3 {
    font-size: 15px;
    border-right: 4px solid #0e7490;
    padding-right: 10px;
    margin-bottom: 14px;
}
.description {
    background: #f8fafc;
    border-radius: 10px;
    padding: 17px;
    line-height: 2.2;
    font-size: 14px;
}
.people { display: flex; flex-wrap: wrap; gap: 10px; }
.person {
    background: #ecfdf5;
    color: #047857;
    padding: 10px 14px;
    border-radius: 8px;
    font-size: 13px;
}
.footer { text-align: center; color: #94a3b8; font-size: 11px; padding: 22px 5px; }
@media(max-width:420px) {
    .grid { grid-template-columns: 1fr; }
    .card { padding: 17px; }
}
</style>
</head>
<body>
<div class="header">
    <h2>سامانه اطلاعات تجهیزات و پرمیت‌ها</h2>
    <p>واحد تعمیرات و نگهداری</p>
</div>
<div class="container">
<div class="card">
    <div class="tag">
        <small>شماره تگ تجهیز</small>
        <strong>{{ record['tag'] }}</strong>
    </div>
    <div class="grid">
        <div class="field">
            <div class="label">تاریخ پرمیت</div>
            <div class="value">{{ record['permit_date'] or 'ثبت نشده' }}</div>
        </div>
        <div class="field">
            <div class="label">عنوان پرمیت</div>
            <div class="value">{{ record['permit_title'] or 'ثبت نشده' }}</div>
        </div>
    </div>
    <div class="section">
        <h3>شرح کار انجام‌شده</h3>
        <div class="description">{{ record['work_description'] or 'ثبت نشده' }}</div>
    </div>
    <div class="section">
        <h3>انجام‌دهندگان کار</h3>
        <div class="people">
            {% for person in (record['performed_by'] or '').split('،') %}
                {% if person.strip() %}
                    <span class="person">{{ person.strip() }}</span>
                {% end if %}
            {% endfor %}
        </div>
    </div>
</div>
<div class="footer">سامانه ثبت و مشاهده اطلاعات پرمیت</div>
</div>
</body>
</html>
"""

@app.route("/")
def home():
    return "سامانه اطلاعات تجهیزات و پرمیت‌ها فعال است."

@app.route("/Tag/<tag>")
def show_tag(tag):
    if not os.path.exists(DB_FILE):
        abort(500, "فایل دیتابیس پیدا نشد.")

    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row

    try:
        record = conn.execute(
            "SELECT * FROM Tags WHERE tag = ?",
            (tag,)
        ).fetchone()
    finally:
        conn.close()

    if record is None:
        abort(404, "رکورد مورد نظر پیدا نشد.")

    return render_template_string(PAGE, record=record)
