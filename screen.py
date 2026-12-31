#!/usr/bin/env python3
"""新ひろくん五法スクリーニング（日経225）。

Yahoo Finance から日足を取得し、入口条件に合う銘柄を
RSI（単純平均）の低い順に docs/index.html へ出力します。
条件定義は既存検証 goho-exit-rsi40-20261230/validate.py と同一です。
"""
import csv
import html
import json
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parent
JST = timezone(timedelta(hours=9))


def fetch(code):
    url = (f"https://query1.finance.yahoo.com/v8/finance/chart/{code}.T"
           "?range=1y&interval=1d")
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=30) as r:
        data = json.load(r)
    result = data["chart"]["result"][0]
    ts = result["timestamp"]
    q = result["indicators"]["quote"][0]
    bars = []
    for i, t in enumerate(ts):
        o, c, v = q["open"][i], q["close"][i], q["volume"][i]
        if o is None or c is None or not v:  # 休日フィラー足（出来高0）を除外
            continue
        date = datetime.fromtimestamp(t, JST).strftime("%Y-%m-%d")
        bars.append({"date": date, "open": o, "close": c})
    return bars


def rsi14(closes):
    """RSI14（単純平均）。検証コードと同じ計算。"""
    gains = losses = 0.0
    for j in range(len(closes) - 14, len(closes)):
        diff = closes[j] - closes[j - 1]
        gains += max(diff, 0)
        losses += max(-diff, 0)
    if losses == 0:
        return 100.0
    return 100 - 100 / (1 + (gains / 14) / (losses / 14))


def judge(bars):
    """入口条件: 終値>75日線 かつ 終値<5日線 かつ 陰線 かつ RSI<40 かつ 終値<1万円。"""
    if len(bars) < 91:  # 検証コードの i>=90 と同じ
        return None
    closes = [b["close"] for b in bars]
    close, open_ = closes[-1], bars[-1]["open"]
    ma5 = sum(closes[-5:]) / 5
    ma75 = sum(closes[-75:]) / 75
    rsi = rsi14(closes)
    if close > ma75 and close < ma5 and close < open_ and rsi < 40 and close < 10000:
        return {"date": bars[-1]["date"], "close": close, "ma5": ma5,
                "ma75": ma75, "rsi": rsi}
    return None


def batch(n):
    if n <= 5:
        return "強", "#1a7f37"
    if n <= 14:
        return "弱", "#bf8700"
    return "危険", "#cf222e"


def main():
    with open(ROOT / "constituents.csv", encoding="utf-8") as f:
        stocks = list(csv.DictReader(f))

    def work(s):
        try:
            return s, fetch(s["code"]), None
        except Exception as e:  # 取得失敗は件数だけ数えて続行
            return s, None, str(e)

    with ThreadPoolExecutor(max_workers=10) as ex:
        results = list(ex.map(work, stocks))

    fetched = [(s, b) for s, b, e in results if b]
    failed = [s["code"] for s, b, e in results if not b]
    target_date = max(b[-1]["date"] for s, b in fetched)

    signals = []
    for s, bars in fetched:
        if bars[-1]["date"] != target_date:
            continue
        hit = judge(bars)
        if hit:
            signals.append({"code": s["code"], "name": s["name"], **hit})
    signals.sort(key=lambda x: x["rsi"])

    label, color = batch(len(signals))
    now = datetime.now(JST).strftime("%Y-%m-%d %H:%M")
    rows = "\n".join(
        f"<tr><td>{html.escape(x['name'])}</td><td>{x['code']}</td>"
        f"<td>{x['close']:,.1f}</td><td>{x['rsi']:.1f}</td>"
        f"<td>{x['ma5']:,.1f}</td><td>{x['ma75']:,.1f}</td></tr>"
        for x in signals) or '<tr><td colspan="6">シグナルなし</td></tr>'
    page = f"""<!DOCTYPE html>
<html lang="ja"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>新ひろくん五法スクリーニング</title>
<style>
body{{font-family:sans-serif;margin:16px;line-height:1.6}}
table{{border-collapse:collapse;width:100%}}
th,td{{border:1px solid #ccc;padding:6px 8px;text-align:right}}
th:first-child,td:first-child{{text-align:left}}
.badge{{display:inline-block;color:#fff;background:{color};border-radius:8px;padding:2px 12px;font-weight:bold}}
</style></head><body>
<h1>新ひろくん五法スクリーニング（日経225）</h1>
<p>判定日: {target_date}（大引け後の確定日足）／更新: {now} JST</p>
<p>シグナル <strong>{len(signals)}銘柄</strong> <span class="badge">{label}バッチ</span>
（0〜5銘柄=強、6〜14銘柄=弱、15銘柄以上=危険）</p>
<table><tr><th>銘柄名</th><th>コード</th><th>終値</th><th>RSI14</th><th>5日線</th><th>75日線</th></tr>
{rows}
</table>
<p>入口条件: 終値が75日線より上＋5日線より下＋陰線＋RSI14（単純平均）40未満＋終値1万円未満。RSI低い順。</p>
<p>※仮想検証用のスクリーニングです。投資助言ではありません。株価はYahoo Finance取得値で、遅延・誤差の可能性があります。取得失敗: {len(failed)}銘柄。</p>
</body></html>
"""
    docs = ROOT / "docs"
    docs.mkdir(exist_ok=True)
    (docs / "index.html").write_text(page, encoding="utf-8")
    (docs / "results.json").write_text(json.dumps(
        {"date": target_date, "updated": now, "count": len(signals),
         "batch": label, "failed": failed, "signals": signals},
        ensure_ascii=False, indent=2), encoding="utf-8")

    print(f"判定日 {target_date} シグナル {len(signals)}銘柄 {label}バッチ"
          f"（取得失敗 {len(failed)}銘柄）")
    for x in signals:
        print(f"  {x['name']}（{x['code']}）終値{x['close']:,.1f} RSI{x['rsi']:.1f}")


if __name__ == "__main__":
    main()
