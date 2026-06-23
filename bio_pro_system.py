import requests
from bs4 import BeautifulSoup
import json
import time
import pandas as pd
import sys
from datetime import datetime
import os

# --- 配置區 ---
TARGETS = [
    {"url": "https://en.wikipedia.org/wiki/Moderna", "desc": "Moderna"},
    {"url": "https://en.wikipedia.org/wiki/Amgen", "desc": "Amgen"},
    {"url": "https://en.wikipedia.org/wiki/Gilead_Sciences", "desc": "Gilead Sciences"},
    {"url": "https://en.wikipedia.org/wiki/Biogen", "desc": "Biogen"},
    {"url": "https://en.wikipedia.org/wiki/Regeneron_Pharmaceuticals", "desc": "Regeneron Pharmaceuticals"},
    {"url": "https://en.wikipedia.org/wiki/Vertex_Pharmaceuticals", "desc": "Vertex Pharmaceuticals"},
    {"url": "https://en.wikipedia.org/wiki/Illumina", "desc": "Illumina"},
    {"url": "https://en.wikipedia.org/wiki/CRISPR_Therapeutics", "desc": "CRISPR Therapeutics"},
    {"url": "https://en.wikipedia.org/wiki/Novavax", "desc": "Novavax"},    
    {"url": "https://en.wikipedia.org/wiki/Regeneron_Pharmaceuticals", "desc": "Regeneron Pharmaceuticals"},
    {"url": "https://en.wikipedia.org/wiki/Vertex_Pharmaceuticals", "desc": "Vertex Pharmaceuticals"},
    {"url": "https://en.wikipedia.org/wiki/Illumina", "desc": "Illumina"},
    {"url": "https://en.wikipedia.org/wiki/CRISPR_Therapeutics", "desc": "CRISPR Therapeutics"},
    {"url": "https://en.wikipedia.org/wiki/Novavax", "desc": "Novavax"}
]
EXCEL_FILE = "Biotech_Finance_Report.xlsx"
HTML_FILE = "biotech_dashboard.html"

# --- 1. 財務數據挖掘引擎 ---
def scrape_finance():
    data_list = []
    for target in TARGETS:
        try:
            res = requests.get(target['url'], timeout=10, headers={"User-Agent": "Mozilla/5.0"})
            if res.status_code == 200:
                soup = BeautifulSoup(res.text, "html.parser")
                infobox = soup.find("table", class_="infobox")
                finance = {"公司": target['desc'], "資產": "N/A", "負債": "N/A", "股權": "N/A"}
                if infobox:
                    for row in infobox.find_all("tr"):
                        text = row.get_text().lower()
                        if "assets" in text: finance["資產"] = row.find_all("td")[-1].get_text().strip()
                        if "liabilities" in text: finance["負債"] = row.find_all("td")[-1].get_text().strip()
                        if "equity" in text: finance["股權"] = row.find_all("td")[-1].get_text().strip()
                data_list.append(finance)
        except: continue
    return data_list

# --- 2. 數據導出引擎 ---
def export_excel(data):
    df = pd.DataFrame(data)
    df.to_excel(EXCEL_FILE, index=False)

# --- 3. Apple 美學 Dashboard 渲染器 ---
def update_html(data):
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    html = f"""
    <!DOCTYPE html>
    <html lang="zh-HK">
    <head>
        <meta http-equiv="refresh" content="10">
        <style>
            :root {{ --bg: #F5F5F7; --card: rgba(255,255,255,0.8); }}
            body {{ font-family: -apple-system, BlinkMacSystemFont, "SF Pro Text", sans-serif; background: var(--bg); padding: 40px; color: #1d1d1f; }}
            .card {{ background: white; padding: 24px; border-radius: 18px; box-shadow: 0 4px 20px rgba(0,0,0,0.05); margin: 15px 0; cursor: pointer; transition: 0.3s; }}
            .card:hover {{ transform: scale(1.01); box-shadow: 0 8px 30px rgba(0,0,0,0.1); }}
            /* 毛玻璃彈窗 */
            .modal-bg {{ display: none; position: fixed; top:0; left:0; width:100%; height:100%; background: rgba(0,0,0,0.2); backdrop-filter: blur(10px); z-index:100; }}
            .modal {{ background: var(--card); backdrop-filter: blur(20px); width: 400px; padding: 30px; border-radius: 24px; margin: 15% auto; box-shadow: 0 20px 50px rgba(0,0,0,0.2); }}
        </style>
    </head>
    <body>
        <h1>Biotech 實時監控系統</h1>
        <p style="color:#86868b">最後更新時間: {timestamp}</p>
        <div id="list"></div>
        <div id="modal" class="modal-bg" onclick="this.style.display='none'">
            <div class="modal" onclick="event.stopPropagation()">
                <h2 id="mTitle">財務詳情</h2>
                <div id="mContent"></div>
            </div>
        </div>
        <script>
            const db = {json.dumps(data)};
            const list = document.getElementById('list');
            db.forEach(item => {{
                let d = document.createElement('div');
                d.className = 'card';
                d.innerHTML = `<h3>${{item['公司']}}</h3><p>點擊查看財務數據</p>`;
                d.onclick = () => {{
                    document.getElementById('mTitle').innerText = item['公司'];
                    document.getElementById('mContent').innerHTML = Object.entries(item).map(([k,v]) => `<p><b>${{k}}:</b> ${{v}}</p>`).join('');
                    document.getElementById('modal').style.display = 'block';
                }};
                list.appendChild(d);
            }});
        </script>
    </body>
    </html>
    """
    with open(HTML_FILE, "w", encoding="utf-8") as f:
        f.write(html)

# --- 4. 主循環 ---
def main():
    print("[*] 系統啟動，每10秒更新一次。Ctrl+C 停止。")
    try:
        while True:
            data = scrape_finance()
            if data:
                export_excel(data)
                update_html(data)
                print(f"[{datetime.now().strftime('%H:%M:%S')}] 數據已更新並導出至 Excel")
            time.sleep(10)
    except KeyboardInterrupt:
        print("\n[!] 監控已停止。")

if __name__ == "__main__":
    main()