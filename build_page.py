#!/usr/bin/env python3
"""
Pasqual Daily - build the Claude page (artifact) for today's issue, with Save buttons.

    python3 build_page.py picks.json page.html

Run it after build_issue.py, from the same picks.json, so the story numbers match the email
and the Notion rows. The daily run publishes page.html to CLAUDE_PAGE as is (never by hand).

Save buttons: the page calls the viewer's Notion connector (declared once on the artifact as
the "mcp" capability) to tick or untick "Saved" on that story's row in the Pasqual Daily Archive.
Rows are found by Issue Date + Story # (Batch empty), so nothing about Notion has to be
written into the page. If the connector is unavailable, the page still reads normally and says
how to save from chat.
"""
import datetime as dt
import html
import json
import math
import sys

from build_issue import SECTIONS, number, tags

e = html.escape
ARCHIVE_DS = "collection://4234c58e-ac20-81a4-8fc5-000bf61a9243"
COLORS = {"A": "--sa", "B": "--sb", "C": "--sc", "D": "--sd", "E": "--se", "F": "--sf", "G": "--sg"}

CSS = """:root{--bg:#FBFAF7;--ink:#111417;--muted:#5F676D;--text:#3E454B;--rule:#E6E2DA;--chip:#F1EEE7;--teal:#0F6E78;--gold:#B8913A;--red:#8E1F2F;
--sa:#0F6E78;--sb:#8E1F2F;--sc:#6A3A63;--sd:#2E7158;--se:#2D3E4C;--sf:#B0182F;--sg:#9C7A2E;
--sans:Helvetica,Arial,sans-serif;--serif:Georgia,'Times New Roman',serif}
@media (prefers-color-scheme: dark){:root:not([data-theme="light"]){--bg:#14181B;--ink:#F2EFE8;--muted:#9AA3A9;--text:#C9CED2;--rule:#2A3035;--chip:#222830;--teal:#4FB3BC;--gold:#D4B064;--red:#E07A86;
--sa:#4FB3BC;--sb:#E07A86;--sc:#C79BC0;--sd:#6FC2A1;--se:#9DB2C4;--sf:#F0717F;--sg:#D4B064;color-scheme:dark}}
:root[data-theme="dark"]{--bg:#14181B;--ink:#F2EFE8;--muted:#9AA3A9;--text:#C9CED2;--rule:#2A3035;--chip:#222830;--teal:#4FB3BC;--gold:#D4B064;--red:#E07A86;
--sa:#4FB3BC;--sb:#E07A86;--sc:#C79BC0;--sd:#6FC2A1;--se:#9DB2C4;--sf:#F0717F;--sg:#D4B064;color-scheme:dark}
body{margin:0;background:var(--bg);color:var(--ink);font-family:var(--sans);padding-left:max(16px,env(safe-area-inset-left,0px));padding-right:max(16px,env(safe-area-inset-right,0px))}
main{max-width:680px;margin:0 auto;padding-block:28px 40px}
.mast{display:flex;justify-content:space-between;align-items:flex-end;gap:12px;flex-wrap:wrap}
.mast h1{font-family:var(--serif);font-size:32px;margin:0;color:var(--ink)}
.mast .d{font-size:12px;color:var(--muted);text-align:right}
.bar{display:flex;height:4px;margin-top:14px}.bar i{display:block}
.test{font-size:12px;font-weight:700;color:var(--red);margin:10px 0 0}
.brief{background:var(--chip);border-radius:12px;padding:16px 18px;margin-top:22px}
.k{font-size:11px;font-weight:800;letter-spacing:2px;color:var(--teal);text-transform:uppercase;margin:0 0 6px}
.brief ul{list-style:none;margin:0;padding:0;display:grid;gap:6px}.brief li{display:flex;gap:12px;font-size:14px;line-height:20px}.brief b{color:var(--gold);font-variant-numeric:tabular-nums}
.save{font-size:13px;color:var(--text);margin:14px 0 0;min-height:18px}
.part{font-size:13px;font-weight:800;letter-spacing:2px;color:var(--teal);text-transform:uppercase;margin:40px 0 0;padding-bottom:10px;border-bottom:2px solid var(--ink)}
section h3{font-size:22px;font-weight:800;margin:22px 0 6px;display:flex;align-items:center;gap:10px}
.sq{width:10px;height:10px;border-radius:2px;display:inline-block}.cnt{font-size:13px;font-weight:600;color:var(--muted)}
.story{display:grid;grid-template-columns:46px 1fr;padding:18px 0;border-top:1px solid var(--rule)}
.num{font-size:24px;font-weight:300;color:var(--gold);line-height:26px;font-variant-numeric:tabular-nums}
.bd{min-width:0}.meta{font-size:12px;color:var(--muted);margin-bottom:6px}.tag{font-weight:700;margin-right:6px}
.unc{color:var(--red);font-weight:800;letter-spacing:.5px;margin-right:6px}
h4{font-size:18px;font-weight:800;line-height:24px;margin:0 0 6px;text-wrap:balance}
.bd p{font-size:15px;color:var(--text);line-height:22px;margin:0 0 10px;max-width:65ch}
.acts{display:flex;flex-wrap:wrap;align-items:center;gap:8px}
.chip{display:inline-block;font-size:12px;font-weight:700;color:var(--ink);text-decoration:none;background:var(--chip);border-radius:999px;padding:6px 14px}
.chip:hover,.chip:focus-visible{outline:2px solid var(--teal);outline-offset:1px}
.sv{font:700 12px var(--sans);color:var(--teal);background:transparent;border:1px solid var(--rule);border-radius:999px;padding:5px 12px;cursor:pointer;min-height:30px}
.sv:hover,.sv:focus-visible{outline:2px solid var(--teal);outline-offset:1px}
.sv[aria-pressed="true"]{background:var(--teal);border-color:var(--teal);color:var(--bg)}
.sv[disabled]{opacity:.6;cursor:progress}
.msg{font-size:12px;color:var(--red)}
.low,.note{border-top:1px solid var(--rule);padding:12px 0;margin:0;font-size:13px}.low{font-weight:700;color:var(--red)}.note{color:var(--muted)}
footer{margin-top:40px;border-top:2px solid var(--ink);padding-top:14px;font-size:12px;line-height:18px;color:var(--muted)}footer b{color:var(--ink)}footer p{margin:0 0 8px}
footer ul.skip{margin:0;padding-left:18px}footer ul.skip li{margin:0 0 4px;overflow-wrap:anywhere}footer ul.skip a{color:var(--text)}"""

# Runs in the published page. Notion is reached through the viewer's own connector.
JS = r"""
(function(){
const SERVER="Notion", QUERY="notion-query-data-sources", UPDATE="notion-update-page";
const D=JSON.parse(document.getElementById("issue-data").textContent);
const note=document.getElementById("savenote");
const btns=[...document.querySelectorAll(".sv")];
const rows=new Map();   // Story # -> {url, saved}
let loaded=false, mcp=null;
const qInput={data:{mode:"rows",data_source_url:D.ds,limit:100,filter_properties:["Story #","Saved"],
  filter:{type:"group",operator:"and",filters:[
    {type:"property",property:"Issue Date",propertyType:"date",operator:"date_is",value:{type:"exact",value:D.iso}},
    {type:"property",property:"Batch",propertyType:"text",operator:"is_empty"}]}}};
const FIX={needs_reauth:"Reconnect Notion in claude.ai Settings, Connectors, then try again.",
  server_not_connected:"Add the Notion connector in claude.ai Settings, Connectors to save from here.",
  selection_required:"Choose which Notion connection this page should use, then try again.",
  not_in_manifest:"Notion is turned off for this page. Turn it on from the page's Permissions menu.",
  blocked_by_policy:"Your organization blocks this Notion action here. Save from the Newsletter Inbox chat instead.",
  approval_required:"Saving needs your OK. Tap Save again and allow Notion."};
function chatHint(){note.textContent='To keep a story for later, tell Claude in chat: "save" plus the numbers, for example "save 3, 7".';}
function count(){let n=0;rows.forEach(r=>{if(r.saved)n++});return n;}
function paint(){
  btns.forEach(b=>{const r=rows.get(+b.dataset.n);const on=!!(r&&r.saved);
    b.setAttribute("aria-pressed",on?"true":"false");b.textContent=on?"✓ Saved":"☆ Save";});
  if(loaded){const n=count();note.textContent=n?`${n} saved from this issue. Tap again to unsave.`:"Tap Save on any story to keep it in your archive.";}
}
function take(payload){
  let p=payload; if(typeof p==="string"){try{p=JSON.parse(p)}catch(_){return false}}
  const list=p&&Array.isArray(p.results)?p.results:null; if(!list)return false;
  rows.clear();
  list.forEach(r=>{const n=Number(r["Story #"]);if(n&&typeof r.url==="string"&&r.url.startsWith("https://"))rows.set(n,{url:r.url,saved:r.Saved==="__YES__"||r.Saved===true});});
  loaded=true; paint(); return true;
}
async function load(fresh){
  const res=await mcp.callTool(SERVER,QUERY,qInput,fresh?{cache:{refresh:true}}:{cache:false});
  if(!take(res.payload))throw {code:"tool_error",message:"unexpected answer"};
}
function msgFor(b,text){const m=b.parentElement.querySelector(".msg");if(m)m.textContent=text||"";}
async function toggle(b){
  const n=+b.dataset.n; msgFor(b,""); b.disabled=true;
  try{
    if(!loaded) await load(false);
    const r=rows.get(n);
    if(!r){msgFor(b,"This story is not in the archive yet.");return;}
    const want=!r.saved; b.textContent=want?"Saving…":"Removing…";
    try{
      await mcp.callTool(SERVER,UPDATE,{page_id:r.url,command:"update_properties",properties:{"Saved":want?"__YES__":"__NO__"}},{cache:false});
      r.saved=want;
    }catch(err){
      if(err&&FIX[err.code]){msgFor(b,FIX[err.code]);}
      else{msgFor(b,"Notion did not confirm. Checked again below; tap once more if it still shows the old state.");
        try{await load(true)}catch(_){}}
    }
  }catch(err){
    msgFor(b,(err&&FIX[err.code])||"Could not reach your archive just now. Try again in a moment.");
  }finally{b.disabled=false;paint();}
}
if(!window.claude||typeof window.claude.use!=="function"){chatHint();return;}
window.claude.use("mcp").then(m=>{
  if(!m){chatHint();return;}
  mcp=m;
  btns.forEach(b=>{b.hidden=false;b.addEventListener("click",()=>toggle(b));});
  note.textContent="Tap Save on any story to keep it in your archive.";
  paint();
  // A watch never asks for permission: it fills in saved stories for a returning viewer, silently otherwise.
  try{mcp.watchTool(SERVER,QUERY,qInput,ev=>{if(ev.type==="data")take(ev.result.payload);},{cache:{staleTime:0,gcTime:300000}});}catch(_){}
}).catch(chatHint);
})();
"""


def iso_date(label):
    return dt.datetime.strptime(label.split(", ", 1)[1], "%B %d, %Y").date().isoformat()


def story_html(s):
    var = COLORS[s["section"]]
    meta = " ".join(f'<span class="tag" style="color:var({var})">{e(t)}</span>' for t in tags(s))
    if "Unconfirmed" in (s.get("flags") or ""):
        meta += ' <span class="unc">UNCONFIRMED</span>'
    meta += f' <span class="emo">{e(s["emoji"])}</span>'
    take = s["take"]
    if (s.get("flags") or "").startswith("Update:") and s["flags"][7:].strip() not in take:
        take = take.rstrip() + " " + s["flags"][7:].strip()
    href = s["url"] if s["url"].startswith(("https://", "http://")) else "#"
    return (f'<article class="story"><div class="num">{s["n"]:02d}</div><div class="bd"><div class="meta">{meta.strip()}</div>'
            f'<h4>{e(s["headline"])}</h4><p>{e(take)}</p><div class="acts">'
            f'<a class="chip" href="{e(href)}" target="_blank" rel="noopener">Read on {e(s["outlet"])} &#8594;</a>'
            f'<button class="sv" type="button" data-n="{s["n"]}" aria-pressed="false" hidden>&#9734; Save</button>'
            f'<span class="msg" role="status"></span></div></div></article>')


def section_html(key, items, note_f=""):
    name, _, minimum = SECTIONS[key]
    out = f'<section><h3><span class="sq" style="background:var({COLORS[key]})"></span>{name}<span class="cnt">{len(items)}</span></h3>'
    if key == "E" and not any(s["emoji"] == "🍏" for s in items):
        out += '<p class="note">Quiet Apple cycle; strongest non-Apple tech follows.</p>'
    out += "".join(story_html(s) for s in items)
    if key == "F" and note_f:
        out += f'<p class="note">{e(note_f)}</p>'
    if len(items) < minimum:
        out += '<p class="low">Low News Today</p>'
    return out + "</section>"


def build(data):
    stories = number([dict(s) for s in data["stories"]])
    by = {k: [s for s in stories if s["section"] == k] for k in SECTIONS}
    words = sum(len((s["headline"] + " " + s["take"]).split()) for s in stories)
    mins = max(3, math.ceil(words / 200))
    url_to = {s["url"]: s for s in stories}
    top = [url_to[u] for u in data.get("top3_urls", []) if u in url_to][:3]
    brief = "".join(f'<li><b>{s["n"]:02d}</b><span>{e(s["headline"])}</span></li>' for s in top)
    counts = " · ".join(f"{k} {len(by[k])}" for k in SECTIONS)
    cov = "".join(f'<p><b>{e(str(a))}:</b> {e(str(b))}</p>' for a, b in (data.get("coverage") or []))
    sk = data.get("skipped") or []
    if sk:
        cov += ("<p><b>Also from Blooloop, IAAPA and gaming sources, not in today's picks:</b></p><ul class=\"skip\">"
                + "".join(f'<li><a href="{e(x.get("url") or "#")}" target="_blank" rel="noopener">{e((x.get("title") or "")[:90])}</a> '
                          f'<span>({e(x.get("reason") or "")})</span></li>' for x in sk) + "</ul>")
    payload = json.dumps({"iso": iso_date(data["date"]), "ds": ARCHIVE_DS}).replace("<", "\\u003c")
    test = '<p class="test">TEST ISSUE: not logged to Notion, so Save will not find these stories.</p>' if data.get("test") else ""
    return (
        '<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
        f'<title>Pasqual Daily</title><style>{CSS}</style></head><body><main>'
        f'<div class="mast"><h1>Pasqual Daily</h1><div class="d">{e(data["date"])}<br>{len(stories)} stories &middot; {mins} min read</div></div>'
        '<div class="bar"><i style="flex:60;background:var(--teal)"></i><i style="flex:25;background:var(--gold)"></i><i style="flex:15;background:var(--red)"></i></div>'
        f'{test}<div class="brief"><p class="k">Today in 30 seconds</p><ul>{brief}</ul></div>'
        '<p class="save" id="savenote" role="status">Loading save buttons&#8230;</p>'
        '<h2 class="part">🎢 Daily Themed Industry Digest</h2>' + "".join(section_html(k, by[k]) for k in "ABCD")
        + '<h2 class="part">☕ Pasqual Daily Coffee</h2>' + "".join(section_html(k, by[k], data.get("villarreal_note", "")) for k in "EFG")
        + f'<footer><p class="k">Coverage</p><p><b>Stories per section:</b> {counts}</p>{cov}</footer></main>'
        f'<script type="application/json" id="issue-data">{payload}</script><script>{JS}</script></body></html>')


if __name__ == "__main__":
    data = json.load(open(sys.argv[1], encoding="utf-8"))
    page = build(data)
    open(sys.argv[2], "w", encoding="utf-8").write(page)
    print(f"page built, {len(page.encode())} bytes, date {iso_date(data['date'])}")
