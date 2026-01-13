# core/preview_builder.py
from pathlib import Path
import json

TEMPLATE = """<!doctype html>
<html lang="ja">
<head>
<meta charset="utf-8">
<title>S-Estate Preview</title>
<meta name="viewport" content="width=device-width, initial-scale=1">

<style>
:root {
  --bg: #0b0f1a;
  --card: rgba(255,255,255,0.06);
  --line: rgba(255,255,255,0.12);
  --accent: #4fd1c5;
}

* { box-sizing: border-box; }

body {
  margin: 0;
  background: var(--bg);
  color: #fff;
  font-family: system-ui, -apple-system, BlinkMacSystemFont;
}

.app {
  max-width: 1100px;
  margin: 0 auto;
  padding: 32px;
}

header { margin-bottom: 28px; }

header h1 { margin: 0; font-size: 28px; }

header p { opacity: 0.7; margin-top: 6px; }

.main {
  display: grid;
  grid-template-columns: 280px 1fr;
  gap: 24px;
}

.card {
  background: var(--card);
  border-radius: 16px;
  padding: 20px;
}

.plan {
  border: 1px solid var(--line);
  border-radius: 12px;
  padding: 14px;
  margin-bottom: 12px;
  cursor: pointer;
}

.plan.active {
  border-color: var(--accent);
  background: rgba(79,209,197,0.08);
}

.fake-ui {
  border: 1px dashed var(--line);
  border-radius: 12px;
  padding: 20px;
  margin-top: 16px;
}

button {
  background: var(--accent);
  border: none;
  border-radius: 10px;
  padding: 10px 16px;
  font-weight: 600;
  cursor: pointer;
}
</style>
</head>

<body>
<div class="app">
  <header>
    <h1>System Preview</h1>
    <p>Prompt → 自動生成 → 触って確認</p>
  </header>

  <div class="card" style="margin-bottom:20px">
    <strong>Prompt</strong>
    <div style="margin-top:8px; opacity:.85">__PROMPT__</div>
  </div>

  <div class="main">
    <div class="card">
      <strong>Plans</strong>
      <div id="planList"></div>
    </div>

    <div class="card">
      <h2 id="title">プランを選択してください</h2>
      <p id="desc" style="opacity:.8"></p>

      <div class="fake-ui">
        <strong>擬似管理画面</strong>
        <p style="opacity:.7; font-size:13px">
          実装前のイメージ確認用 UI
        </p>
        <button onclick="alert('保存しました（ダミー）')">保存</button>
      </div>
    </div>
  </div>
</div>

<script>
const plans = __PLANS_JSON__;

const list = document.getElementById("planList");
const title = document.getElementById("title");
const desc = document.getElementById("desc");

plans.forEach(p => {
  const el = document.createElement("div");
  el.className = "plan";
  el.innerHTML =
    "<strong>" + p.label + "</strong><br>" +
    "<span style='opacity:.7'>" + p.description + "</span>";

  el.onclick = () => {
    document.querySelectorAll(".plan").forEach(x => x.classList.remove("active"));
    el.classList.add("active");
    title.textContent = p.label;
    desc.textContent = p.description;
  };

  list.appendChild(el);
});
</script>
</body>
</html>
"""

def build_preview(preview_dir: str, prompt: str, plans: list[dict]) -> None:
    root = Path(preview_dir)
    root.mkdir(parents=True, exist_ok=True)

    html = TEMPLATE
    html = html.replace("__PROMPT__", prompt)
    html = html.replace(
        "__PLANS_JSON__",
        json.dumps(plans, ensure_ascii=False)
    )

    (root / "index.html").write_text(html, encoding="utf-8")
