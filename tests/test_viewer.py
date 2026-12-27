"""Renderer regression tests. Set VIEWER_CHROME to run the browser interaction test."""
import base64
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import render


def payload(html):
    return json.loads(html.split('<script id="family-data" type="application/json">', 1)[1].split('</script>', 1)[0])


def fixture():
    return {
        "people": [
            dict(id="P1", name="Žaneta", birth="1890", death="1987", living=False, public=True,
                 photo="Research/portrait.jpg", aliases=["ידידה"], translations={"ru": {"name": "Жанета"}}),
            dict(id="P2", name="PrivateCanary", living=True, public=True),
            dict(id="P3", name="UncertainCanary", public=True),
            dict(id="P4", name="UnapprovedCanary", living=False),
        ],
        "sources": [
            dict(id="S1", title="Ledger", kind="original", locator="no. 12", public=True,
                 path="Research/private_scan.pdf", url="https://example.invalid/canary",
                 transcription="PrivateTranscription"),
            dict(id="S2", title="UnusedCanary", kind="original", locator="X", public=True)
        ],
        "claims": [
            dict(id="C1", text="Birth entry", date="1890-02-03", place="Village", lat=33.42, lon=45,
                 person="P1", kind="birth", status="documented", sources=["S1"], public=True),
            dict(id="C2", text="ContextCanary", person="P1", kind="context",
                 status="documented", sources=["S1"]),
            dict(id="C3", text="ReviewCanary", person="P1", public=True, review_needed=True,
                 status="probable", sources=["S1"]),
        ],
        "relations": [
            dict(id="R1", kind="parent", a="P1", b="P2", status="testimony",
                 reasoning="ReasonCanary", sources=["S1"], public=True),
            dict(id="R2", kind="adoptive", a="P2", b="P3", status="possible", sources=["S1"]),
            dict(id="R3", kind="partner", a="P1", b="P4", status="excluded", sources=["S1"]),
        ],
        "leads": [dict(id="L1", title="LeadCanary", person="P1", next="Interview")],
        "notes": [dict(id="N1", title="Memo", kind="interview", text="SecretCanary")],
        "changes": [dict(id="X", text="ChangeCanary", date="2012")],
        "meta": {"unrelated": "MetaCanary"},
    }


class ViewerTest(unittest.TestCase):
    def test_privacy(self):
        data = fixture()
        html = render.build(data, public=True, maps=True, context=True)
        rows = payload(html)
        self.assertEqual([p["name"] for p in rows["people"]], ["Žaneta"])
        self.assertEqual([s["id"] for s in rows["sources"]], ["S1"])
        self.assertEqual([c["id"] for c in rows["claims"]], ["C1"])
        self.assertEqual(rows["relations"], [])
        for value in ("canary", "ידידה", "Жанета", "private_scan", "PrivateTranscription", "portrait.jpg", "33.42"):
            self.assertNotIn(value.lower(), html.lower())
        self.assertIn("img-src 'none'", html)
        data["sources"][0].pop("public")
        self.assertEqual(payload(render.build(data, public=True))["claims"], [])

    def test_private_options(self):
        data = fixture()
        html = render.build(data, lang="he")
        self.assertIn('<html lang="he" dir="rtl">', html)
        self.assertNotIn("lat", payload(html)["claims"][0])
        self.assertNotIn("ContextCanary", html)
        self.assertNotIn("SecretCanary", html)
        self.assertNotIn("MetaCanary", html)
        self.assertIn("Жанета", html)
        extended = render.build(data, maps=True, context=True)
        self.assertIn("ContextCanary", extended)
        self.assertEqual(payload(extended)["claims"][0]["lat"], 33.42)
        self.assertEqual(data, fixture())

    def test_local_attachment_paths(self):
        data = fixture()
        for raw in ("Research/a.txt", r"Research\a.txt", "a.txt", "./Research/a.txt"):
            data["sources"][0]["path"] = raw
            view = payload(render.build(data))
            self.assertEqual(view["sources"][0]["path"], "Research/a.txt")
            self.assertEqual(view["people"][0]["photo"], "Research/portrait.jpg")
        for bad in ("", "//host/path", "../bad", "Research/../outside", r"c:\local.png"):
            data["people"][0]["photo"] = bad
            self.assertNotIn("photo", payload(render.build(data))["people"][0])

    def test_review_does_not_leak(self):
        data = fixture()
        data["people"][1].update(living=False)
        data["claims"][0].update(review_needed=True)
        data["relations"][0].update(review_needed=True, status="established")
        for lang in ("en", "ru", "he"):
            private = payload(render.build(data, lang=lang))
            for group in ("claims", "relations"):
                self.assertTrue(private[group][0]["review_needed"])
            shared = payload(render.build(data, lang=lang, public=True))
            self.assertEqual(shared["claims"], [])
            self.assertEqual(shared["relations"], [])
            self.assertEqual(shared["sources"], [])
            self.assertNotIn("birth", shared["people"][0])

    def test_private_nested_content_rejected(self):
        data = fixture()
        data["sources"][0]["locator"] = {"private": "arbitrary metadata"}
        with self.assertRaises(ValueError):
            render.build(data, public=True)

    def test_content_policy_and_injection(self):
        raw = '</script><img src="//example.invalid/" onerror="alert(1)">'
        html = render.build({"people": [dict(name=raw, id="P")]})
        self.assertNotIn(raw, html)
        self.assertEqual(payload(html)["people"][0]["name"], raw)
        self.assertEqual(html.count("</script>"), 3)
        for name in ("style", "script"):
            content = html.split("<"+name+">")[1].split("</"+name+">")[0]
            digest = base64.b64encode(hashlib.sha256(content.encode()).digest()).decode()
            self.assertIn(name + "-src 'sha256-" + digest + "'", html)
        self.assertIn("default-src 'none'", html)

    def test_private_evidence_link(self):
        for public in (True,False):
            html = render.build(fixture(), public=public, evidence_index=True)
            settings = json.loads(html.split('<script id="view-settings" type="application/json">')[1].split('</script>')[0])
            self.assertEqual(settings.get('evidenceIndex',False),not public)

    def test_view_settings(self):
        html = render.build(fixture(), focus="P2", scope="branch", compact=True)
        settings = json.loads(html.split('<script id="view-settings" type="application/json">')[1].split('</script>')[0])
        self.assertEqual(settings, {"focus": "P2", "scope": "branch", "compact": True})
        self.assertEqual(len(payload(html)["people"]), 4)  # scope only changes printing
        with self.assertRaises(ValueError):
            render.build(fixture(), focus="P2", public=True)
        with self.assertRaises(ValueError):
            render.build(fixture(), scope="other")

    @unittest.skipUnless(shutil.which("node"), "Node required for offline DOM stub")
    def test_script_offline(self):
        # Execute the real viewer with inert, in-memory elements. No browser,
        # file access, external URLs, print process or PDF renderer is involved.
        data = fixture()
        data["historyKey"] = "demo"
        data["leads"][0]["assessment"]=dict(scope='question',reopen_when='Private trigger',
            avenues=dict(names=dict(status='searched',reason='Checked name forms',nicknames='Kit',events=['E'])))
        data["events"]=[dict(id='E',lead='L1',outcome='no-match',result='No entry in index')]
        for seq, r in enumerate([data["people"][0], data["sources"][0], data["claims"][0]], 1):
            r["history"] = {"added": dict(seq=seq, when="2026-01-23T11:00:00Z", session=2)}
        data["claims"][0]["history"]["updated"] = dict(seq=4, when="2026-01-24T12:00:00Z",
            fields=["status"], before="probable", why="Second witness")
        html = render.build(data, focus="P2", scope="branch")
        shared = payload(render.build(data, public=True))
        self.assertNotIn("historyKey", shared)
        self.assertNotIn("Second witness", json.dumps(shared))
        self.assertNotIn("Private trigger", json.dumps(shared))
        script = html.split("<script>")[1].split("</script>")[0]
        stub = r"""
const assert=require("node:assert/strict");
class Element {
  constructor(tag){this.tag=tag;this.events={};this.children=[];this.style={};this.dataset={}}
  append(...kids){this.children.push(...kids)}
  prepend(...kids){this.children.unshift(...kids)}
  get classList(){return {add:x=>this.className+=" "+x,remove:x=>this.className=this.className.split(" ").filter(k=>k!==x).join(" ")}}
  getBoundingClientRect(){return {left:10,top:20}}
  get clientWidth(){return 240}
  get clientHeight(){return 200}
  get offsetLeft(){return parseFloat(this.style.left)||0}
  get offsetTop(){return parseFloat(this.style.top)||0}
  focus(){}
  add(k){this.append(k)}
  addEventListener(k,fn){this.events[k]=fn}
  replaceChildren(...kids){this.children=kids}
  remove(){}
  scrollIntoView(){}
  get lastChild(){return this.children.at(-1)}
  setAttribute(k,v){this[k]=v}
  *walk(){yield this;for(const kid of this.children)if(kid instanceof Element)yield* kid.walk()}
  count(tag){return [...this.walk()].filter(n=>n.tag===tag).length}
  has(text){return [...this.walk()].some(n=>n.textContent===text)}
}
const localStorage={value:'{"visit":2,"read":1}',getItem(){return this.value},setItem(k,v){this.value=v}};
const window=new Element(),paper=new Element(),matchMedia=()=>({matches:false});
const Option=function(){};window.scrollTo=()=>{};
const document={documentElement:{lang:"en",dataset:{}},body:new Element(),querySelector:()=>new Element(),
  createElementNS:(_,t)=>new Element(t),createElement:t=>new Element(t),getElementById:k=>k==="paper"?paper:{textContent:JSON.stringify(inputs[k])}};
"""
        checks = r"""
assert.equal(selected,"P2");
assert.equal(root.dataset.theme,"light");
assert.equal(mediaItems("P1").length,2);
assert.equal(mediaItems("P2").length,1);
assert(bySource.get("S1").direct.has("P1"));
assert(bySource.get("S1").related.has("P2"));
assert(!bySource.get("S1").direct.has("P2"));
assert.equal(mediaItems("P4").length,0);
assert.equal(bySource.get("S1").pages[0].url,"Research/private_scan.pdf");
assert.equal(mediaItems("",true).length,0);
assert.equal(shortDate("1900-02-29"),"1900-02-29");
assert.equal(shortDate("about 1912"),"about 1912");
assert.equal(shortDate("1900-09-03").includes("1900"),true);
assert.equal(monogram("P1"),"Ž");
drawTree();
const findClass=cls=>[...main.walk()].find(n=>n.className?.split(" ").includes(cls));
assert(findClass("monogram"));
assert(!findClass("timeline"));
const area=findClass("field"),canvas=findClass("canvas");
let prevented=0;
const gestureEvent={clientX:90,clientY:100,preventDefault(){prevented++},cancelable:true,deltaY:-30};
area.events.wheel(gestureEvent);assert.equal(prevented,0);
const initial=zoom;
area.events.wheel({...gestureEvent,ctrlKey:true});assert(zoom>initial);
const pinched=zoom;
area.events.gesturestart(gestureEvent);
area.events.gesturechange({...gestureEvent,scale:.8});
assert.equal(zoom,pinched*.8);area.events.gestureend(gestureEvent);
assert.equal(prevented,4);
const before=[area.scrollLeft,area.scrollTop,zoom,...expanded];
const cardButtons=[...canvas.walk()].filter(n=>n.className==="nodeMain");
cardButtons[1].onclick();
assert.notEqual(selected,"P2");
assert.equal(findClass("canvas"),canvas);
assert.equal(findClass("field"),area);
assert.deepEqual([area.scrollLeft,area.scrollTop,zoom,...expanded],before);
assert.equal(cardButtons[1]["aria-pressed"],"true");
assert(findClass("profile").has(name(selected)));
cardButtons[0].onclick();assert.equal(selected,"P2");
assert.equal(anchor("record","https://example.org").target,undefined);
assert.deepEqual([...citations.get("S1").people],["P1","P2","P3","P4"]);
assert.equal(pathTo("P1","P4"),null);
assert.deepEqual(pathTo("P1","P3").map(x=>x.label),["child","adopted"]);
assert.equal(confirmed(pathTo("P1","P3")[0].r),false);
options.evidenceIndex=true;
area.scrollLeft=45;area.scrollTop=62;
const oldZoom=zoom;
assert(findClass("modeSwitch").has("Research"));
findClass("modeSwitch").onclick();
assert.equal(page,"research");
assert(main.has("Search checklist"));
assert(main.has("Checked name forms"));
assert(main.has("Kit"));
assert(main.has("Private trigger"));
assert([...main.walk()].some(n=>n.href==="evidence.html"));
assert.equal(findClass("modeSwitch").textContent,"Family tree");
findClass("modeSwitch").onclick();
assert.equal(page,"tree");
assert.equal(selected,"P2");
assert.equal(zoom,oldZoom);
assert.equal(findClass("field").scrollLeft,45);
assert.equal(findClass("field").scrollTop,62);
const closed=detail(data.claims[0],"Test",false);
assert.equal(closed.has("PrivateTranscription"),false);
closed.open=true;closed.events.toggle();closed.events.toggle();
assert.equal(closed.has("PrivateTranscription"),true);
assert.equal([...closed.walk()].filter(n=>n.className==="source").length,1);
const box=new Element();batches(box,Array(250).fill(1),()=>new Element("item"));
assert.equal(box.count("item"),36);
for(let n=0;n<120;n++)claims.get("P1").push({person:"P1",status:"documented",text:"entry"+n,date:"1870",sources:["S1"]});
const prof=profile(people.get("P1"));
assert([...prof.walk()].some(n=>n.className==="timeline"));
assert(!prof.has("Birth entry"));
[...prof.walk()].find(b=>b.tag==="button"&&b.textContent?.includes("[S1]")).onclick();
assert(prof.has("Birth entry")&&prof.has("PrivateTranscription"));
for(const [scope,count] of [["branch",2],["person",1],["full",4]]){
  options.scope=scope;window.events.beforeprint();
  assert.equal(paper.count("article"),count);
  const nodes=[...paper.walk()];
  assert.equal(nodes.filter(n=>n.textContent==="PrivateTranscription").length,1);
  assert(nodes.filter(n=>n.className==="citation").length>0);
  for(const c of nodes.filter(n=>n.className==="citation")){
    assert.equal(nodes.filter(n=>n.id===c.href.slice(1)).length,1)
  }
  window.events.afterprint();assert.equal(paper.children.length,0);
}
options.compact=true;lang="he";window.events.beforeprint();
assert(!paper.has("PrivateTranscription"));assert(paper.has("נספח מקורות"));
assert(paper.has("נדרשת בדיקה"));assert.equal(paper.count("img"),0);
lang="en";
assert.equal(lastVisit,2);
assert.equal(unseen,3);
assert.equal(unreadByPerson.get("P1"),3);
showNews();
assert(main.has("Since your last visit · 2"));
assert(main.has("Second witness"));
assert(main.has("New documents · 2"));
assert.equal(news[0].tick.seq,4);
findClass("markRead").onclick();
assert.equal(JSON.parse(localStorage.value).read,4);
assert.equal(unseen,0);
assert.equal(unreadByPerson.size,0);
assert(!main.has("Unread · 3"));
"""
        inputs = {"family-data": payload(html), "view-settings": {"focus": "P2", "scope": "branch"}}
        code = "const inputs=" + json.dumps(inputs) + ";\n" + stub + script.replace('\ngo("tree");\n})();', checks+'\n})();')
        self.assertIn(checks, code)
        proc = subprocess.run(["node", "-"], input=code.encode(), capture_output=True, timeout=12)
        self.assertEqual(proc.returncode, 0, proc.stderr[:1000])

    @unittest.skipUnless(os.environ.get("VIEWER_CHROME"), "set VIEWER_CHROME to a Chromium executable")
    def test_offline_browser(self):
        data = fixture()
        data["sources"][0]["url"] = "javascript:alert(1)"
        data["sources"][0]["path"] = "../bad.jpg"
        data["people"][0].pop("photo")
        data["claims"][0].update(boundary=[[0, 1], [3, 3], [5, 5]], modern_place="Town")
        data["claims"][2].update(date="1909", lat=52, lon=7, review_needed=False)
        html = render.build(data, maps=True)
        check = r"""
(() => {
  const all = s => [...document.querySelectorAll(s)], one = s => document.querySelector(s);
  function expect(cond, stage){if (!cond) throw Error(stage)}
  function tab(index){all('nav button')[index].click()}
  expect(all('.node').length===2, 'excluded');
  expect(one('.profile .text').textContent.includes('S1'), 'citation');
  expect(one('.profile small').textContent.includes('?'), 'date warning');
  expect(!one('a[href]')&&!one('img'), 'unsafe URLs');
  one('.profile .text').click();expect(one('details[open]'),'open citation');
  one('.node.maybe .branch').click();expect(all('.node').length===3,'branch');
  all('.nodeMain')[1].click();expect(one('.profile h2').textContent==='PrivateCanary','reroot');
  tab(1);one('.find').value='ידידה';one('.find').dispatchEvent(new Event('input'));
  expect(all('#results button').length===1,'alias');one('#results button').click();
  tab(2);expect(all('.source').length===2,'sources');
  tab(3);expect(all('.atlas button').length===2&&one('.atlas polygon'),'places');
  one('main select').value='P1';one('main select').dispatchEvent(new Event('change'));
  expect(one('.atlas polyline'),'chronology');
  tab(4);expect(one('main').textContent.includes('ChangeCanary'),'dashboard');
  one('select').value='he';one('select').dispatchEvent(new Event('change'));tab(0);
  expect(document.documentElement.dir==='rtl','rtl');
  window.dispatchEvent(new Event('beforeprint'));expect(all('#paper article').length===4,'print all');
  document.body.setAttribute('data-tested','ok');
})();
"""
        self.run_browser(html, check)

    @unittest.skipUnless(os.environ.get("VIEWER_CHROME"), "set VIEWER_CHROME to a Chromium executable")
    def test_attachments_and_review_in_browser(self):
        data = fixture()
        data["people"][0]["photo"] = "Research/ภาพ portrait.png"
        data["claims"][0]["review_needed"] = True
        data["relations"][0].update(status="established", review_needed=True)
        data["sources"][0]["path"] = "Research/a.txt"
        data["sources"][0].pop("url")
        data["sources"][1]["path"] = "Research/scan.png"
        check = r"""
(() => {
  const all=s=>[...document.querySelectorAll(s)], one=s=>document.querySelector(s);
  function expect(ok,msg){if(!ok)throw Error(msg)}
  function tab(n){all("nav button")[n].click()}
  for(const [code,label] of [["ru","Нужна проверка"],["he","נדרשת בדיקה"],["en","Needs review"]]){
    one("select").value=code;one("select").dispatchEvent(new Event("change"));tab(0);
    expect(all(".profile .badge.reviewing").length===3,"review flags");
    expect(one(".profile .badge.reviewing").textContent===label,"language");
    expect(one(".node.reviewing .relation").textContent.includes(label),"tree");
    expect(one(".path.reviewing title").textContent.includes(label),"connector");
    expect(!one(".profile>.row .text"),"stale birth");
    const first=one(".profile details");
    expect(!one(".profile .source"),"closed details use lazy evidence");
    first.open=true;first.dispatchEvent(new Event("toggle"));
    expect(one(".source a").getAttribute("href")==="Research/a.txt","document link");
    expect(decodeURIComponent(one("img.avatar").getAttribute("src"))==="Research/ภาพ portrait.png","photo");
    tab(1);expect(one("#results .reviewing"),"index");
    tab(2);expect(one(".tile .reviewing")&&one(".source img").getAttribute("src")==="Research/scan.png","scan link");
    tab(3);expect(one(".atlas .reviewing")&&one(".tile .reviewing"),"map");
    tab(4);expect(one(".listing .reviewing"),"dashboard");
    window.dispatchEvent(new Event("beforeprint"));
    expect(one("#paper .reviewing").textContent===label,"print");
    window.dispatchEvent(new Event("afterprint"));
  }
  tab(0);
  const img=one("img.avatar");
  img.loading="eager";
  const verify=()=>{if(img.naturalWidth===1)document.body.setAttribute("data-tested","ok")};
  if(img.complete)verify();else img.addEventListener("load",verify);
})();
"""
        self.run_browser(render.build(data, maps=True), check)

    def run_browser(self, html, check):
        script = html.split("<script>")[1].split("</script>")[0]
        augmented = script + check
        html = html.replace(script, augmented).replace(render._hash(script), render._hash(augmented))
        with tempfile.TemporaryDirectory() as temp:
            page = Path(temp) / "index.html"
            page.write_text(html, encoding="utf-8")
            research = page.parent / "Research"
            research.mkdir()
            (research/"a.txt").write_text("synthetic attachment", encoding="utf8")
            png = base64.b64decode("iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mNk+A8AAQUBAScY42YAAAAASUVORK5CYII=")
            for name in ("ภาพ portrait.png", "scan.png"):
                (research/name).write_bytes(png)
            proc = subprocess.run([os.environ["VIEWER_CHROME"], "--headless", "--no-first-run",
                                   "--disable-default-apps", "--disable-background-networking",
                                   "--disable-sync", "--disable-component-update", "--virtual-time-budget=2000", "--dump-dom",
                                   "--user-data-dir="+str(Path(temp)/"browser"), page.as_uri()],
                                  capture_output=True, timeout=45)
            self.assertEqual(proc.returncode, 0, proc.stderr[:300])
            self.assertTrue(b'data-tested="ok"' in proc.stdout, proc.stderr[-700:])


if __name__ == "__main__":
    unittest.main()
