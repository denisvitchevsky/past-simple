"use strict";
(() => {
const dict = {
  archive:["Family archive","Семейный архив","ארכיון משפחתי"],
  tree:["Family tree","Дерево","עץ משפחה"],people:["People","Люди","אנשים"],
  sources:["Sources","Источники","מקורות"],research:["Research","Поиск","מחקר"],
  map:["Places","Места","מקומות"],theme:["Light / dark","Светлый / тёмный режим","בהיר / כהה"],
  print:["Print all profiles","Печать всех профилей","הדפסת כל הפרופילים"],
  root:["Focus","В центре","במרכז"],reroot:["Center tree here","В центр дерева","מרכז העץ"],
  expand:["Expand","Развернуть","הרחבה"],collapse:["Collapse","Свернуть","צמצום"],
  fit:["Fit tree","Вместить","התאמה למסך"],zoom:["Zoom","Масштаб","תקריב"],
  index:["Search names and aliases","Имя или вариант имени","חיפוש שמות וכינויים"],
  no:["No results","Ничего не найдено","אין תוצאות"],
  empty:["Your first family tree","Ваше первое дерево","העץ המשפחתי הראשון שלך"],
  start:["Add a person in your research project, then refresh this reference.","Добавьте человека в проект и обновите справочник.","הוסיפו אדם לפרויקט המחקר ועדכנו את הארכיון."],
  approved:["No approved profiles to display","Нет разрешённых профилей","אין פרופילים שאושרו להצגה"],
  aliases:["Also recorded as","Другие варианты имени","שמות נוספים"],
  parent:["Parent","Родитель","הורה"],child:["Child","Ребёнок","ילד או ילדה"],
  partner:["Partner","Партнёр","בן או בת זוג"],guardian:["Guardian","Опекун","אפוטרופוס"],
  ward:["Ward","Под опекой","בחסות"],adoptive:["Adoptive parent","Приёмный родитель","הורה מאמץ"],
  adopted:["Adopted child","Приёмный ребёнок","ילד מאומץ"],other:["Other","Другое","אחר"],
  documented:["Documented","По документам","מתועד"],established:["Established","Установлено","מבוסס"],
  probable:["Probable","Вероятно","סביר"],possible:["Possible","Возможно","אפשרי"],
  testimony:["Family testimony","По словам семьи","עדות משפחתית"],disputed:["Disputed","Спорно","במחלוקת"],
  excluded:["Excluded","Исключено","נשלל"],confirmed:["Documented or established","Документировано или установлено","מתועד או מבוסס"],
  uncertain:["Testimony or uncertain","Воспоминания или гипотезы","עדות או קשר לא ודאי"],
  relationships:["Relationships","Связи","קשרים"],facts:["Life events","События жизни","אירועי חיים"],
  proposed:["Open questions & memories","Гипотезы и воспоминания","שאלות פתוחות וזיכרונות"],
  context:["Historical context","Исторический контекст","הקשר היסטורי"],
  birth:["Birth","Рождение","לידה"],death:["Death","Смерть","פטירה"],
  summary:["Profile dates without matching claims","Даты без подтверждающей записи","תאריכים ללא טענה תומכת"],
  reasoning:["Reasoning","Обоснование","נימוקים"],conflicts:["Conflicts","Противоречия","סתירות"],
  original:["Original","Оригинал","מקור"],indexSource:["Index","Указатель","מפתח"],
  treeSource:["Family tree","Родословная","עץ משפחה"],
  origin:["Underlying source","Первоисточник","מקור הבסיס"],
  transcription:["Transcription","Расшифровка","תמלול"],translation:["Translation","Перевод","תרגום"],
  accessed:["Accessed","Дата обращения","תאריך עיון"],document:["Open document","Открыть документ","פתיחת מסמך"],
  website:["Open source site ↗","Сайт источника ↗","מעבר לאתר המקור ↗"],
  result:["Result","Результат","תוצאה"],text:["Text","Текст","טקסט"],
  open:["Open","Открыто","פתוח"],closed:["Closed","Закрыто","סגור"],
  missing:["Missing page","Нет страницы","עמוד חסר"],
  missingCitation:["Missing citation","Нет ссылки на источник","אסמכתא חסרה"],
  leads:["Research priorities","Приоритеты поиска","סדרי עדיפויות"],next:["Next","Следующий шаг","השלב הבא"],
  dependency:["Waiting for","Ожидается","בהמתנה"],reason:["Why","Причина","סיבה"],
  state:["Status","Состояние","מצב"],priority:["Priority","Приоритет","עדיפות"],
  questions:["Questions for research","Вопросы для поиска","שאלות למחקר"],
  hypotheses:["Hypotheses","Гипотезы","השערות"],evidence:["Evidence","Свидетельства","ראיות"],
  contrary:["Counterevidence","Опровергающие данные","ראיות סותרות"],
  archives:["Record collections","Архивы","אוספים"],coverage:["Image checks","Проверка снимков","בדיקת תמונות"],
  years:["Years","Годы","שנים"],gaps:["Gaps","Пробелы","פערים"],languages:["Languages","Языки","שפות"],
  jurisdiction:["Jurisdiction","Юрисдикция","תחום שיפוט"],access:["Access","Доступ","גישה"],
  events:["Recent findings","Последние находки","ממצאים אחרונים"],notes:["Research notes","Заметки","הערות מחקר"],
  changes:["Latest changes","Последние изменения","עדכונים אחרונים"],
  tasks:["Work queue","Задачи","תור עבודה"],cursor:["Cursor","Позиция","מיקום"],
  coordinates:["Latitude / longitude","Широта / долгота","קו רוחב / קו אורך"],
  precision:["Dashed pins indicate approximate or unspecified precision.","Пунктир означает приблизительное место или неизвестную точность.","סימון מקווקו מציין מיקום משוער או דיוק לא ידוע."],
  modern_place:["Today","Современное название","כיום"],
  sequence:["Lines follow dated records for one person. They do not establish a travel route.","Линии соединяют записи об одном человеке по датам. Маршрут неизвестен.","הקווים מחברים רשומות של אדם אחד לפי תאריך ואינם מעידים על מסלול הנסיעה."],
  west:["West","Запад","מערב"],east:["East","Восток","מזרח"],north:["North","Север","צפון"],
  south:["South","Юг","דרום"],private:["Private","Личный архив","פרטי"],
  public:["Review copy","Копия для проверки","עותק לבדיקה"],language:["Language","Язык","שפה"],
  active:["Active","В работе","פעיל"],ready:["Ready","Готово","מוכן"],blocked:["Blocked","Заблокировано","חסום"],
  needsReview:["Needs review","Нужна проверка","נדרשת בדיקה"],
  review:["Review","Проверка","בדיקה"],resolved:["Resolved","Решено","נפתר"],exhausted:["Exhausted","Исчерпано","מוצה"],
  candidate:["Candidate","Кандидат","מועמד"],"no-match":["No match","Нет совпадений","ללא התאמה"],
  inaccessible:["Inaccessible","Недоступно","לא נגיש"],unreadable:["Unreadable","Неразборчиво","לא קריא"],
  cancelled:["Cancelled","Отменено","בוטל"],step:["Step","Шаг","מרווח"],
  page:["Page","Страница","עמוד"],front:["Front","Лицевая сторона","צד קדמי"],back:["Back","Оборот","צד אחורי"],
  connections:["Follow a name to show its direct links.","Нажмите на имя, чтобы открыть его связи.","בחרו שם כדי להציג את הקשרים הישירים."],
};
const codes = ["en","ru","he"];
const doc=document, root=doc.documentElement, main=doc.querySelector("main"), header=doc.querySelector("header");
const data=JSON.parse(doc.getElementById("family-data").textContent);
const publicView=doc.body.dataset.public==="1", maps=doc.body.dataset.maps==="1";
let lang=root.lang, page="tree", selected=data.people[0]?.id, zoom=1, expanded=new Set([selected]);
const t=k=>Object.hasOwn(dict,k)?dict[k][codes.indexOf(lang)]:String(k??"");
const get=(r,key)=>r?.translations?.[lang]?.[key]??r?.[key]??"";
const fmt=x=>Array.isArray(x)?x.join(" · "):String(x??"");
const join=(...parts)=>parts.filter(x=>x!=null&&x!=="").join(" · ");
const byId=rows=>new Map(rows.map(r=>[r.id,r]));
const people=byId(data.people), sources=byId(data.sources), leads=byId(data.leads||[]);
const confirmed=r=>!r.review_needed&&["established","documented"].includes(r.status);
const uncertain=r=>r.review_needed||(!confirmed(r)&&r.status!=="excluded");
const name=id=>get(people.get(id),"name")||id;
const relatives=new Map(), claims=new Map(), links=new Map();
for (const id of people.keys()) {relatives.set(id,[]);claims.set(id,[]);links.set(id,[])}
for (const c of data.claims) claims.get(c.person).push(c);
for (const r of data.relations) {
  for (const [a,b,label] of [[r.a,r.b,new Map([["parent","child"],["guardian","ward"],["adoptive","adopted"]]).get(r.kind)||r.kind],[r.b,r.a,r.kind]]) {
    const link={id:b,label,r};
    relatives.get(a).push(link);
    if (r.status!=="excluded") links.get(a).push(link);
  }
}
for (const list of relatives.values()) list.sort((a,b)=>Number(confirmed(b.r))-Number(confirmed(a.r)));
for (const list of links.values()) list.sort((a,b)=>Number(confirmed(b.r))-Number(confirmed(a.r)));
root.dataset.theme=matchMedia("(prefers-color-scheme:dark)").matches?"dark":"light";

function el(tag,cls="",text=null){
  const n=doc.createElement(tag);
  if(cls)n.className=cls;
  if(text!=null)n.textContent=fmt(text);
  return n;
}
function field(value,cls="muted",tag="p"){
  const n=el(tag,cls,value);n.dir="auto";return n;
}
function button(label,fn,cls="",title=""){
  const b=el("button",cls,label);b.type="button";b.onclick=fn;
  if(title){b.title=title;b.setAttribute("aria-label",title)}
  return b;
}
function row(...children){const r=el("div","row");r.append(...children);return r}
function textPair(box,key,value){
  if(value==null||value==="")return;
  const line=el("p");line.append(el("strong","",t(key)+"  "),field(value,"","bdi"));box.append(line);
}
const assessment=c=>t(c.review_needed?"needsReview":c.status);
function badge(c){
  if(c.review_needed)return el("span","badge reviewing",assessment(c));
  return el("span","badge"+(confirmed(c)?"":" maybe"),assessment(c));
}
function jump(id){
  selected=id;expanded=new Set([id]);zoom=1;go("tree");
}
function personLink(id){
  const b=button(name(id),()=>jump(id),"text");b.dir="auto";return b;
}
function safeLink(raw,local){
  if(typeof raw!=="string"||!raw||/[\x00-\x1f\x7f]/.test(raw))return "";
  if(local){
    const parts=raw.split("/");
    if(parts.some(p=>!p||p==="."||p===".."||/[\\:]/.test(p)))return "";
    return parts[0]==="Research"&&parts.length>1?parts.map(encodeURIComponent).join("/"):"";
  }
  try{const url=new URL(raw);if(["https:","http:"].includes(url.protocol)&&!url.password&&!url.username)return url.href}catch{}
  return "";
}
function anchor(text,url){
  const a=el("a","",text);a.href=url;a.target="_blank";a.rel="noopener noreferrer";return a;
}
function image(path,alt,cls){
  const img=el("img",cls);img.alt=alt;img.loading="lazy";img.onerror=()=>img.remove();img.src=path;return img;
}
function source(s){
  const box=el("div","source");
  if(!s){box.append(el("strong","warn",t("missingCitation")));return box}
  box.append(field(join(s.id,get(s,"title")),"","h4"));
  const k=["index","tree"].includes(s.kind)?s.kind+"Source":s.kind;
  box.append(field(join(t(k),get(s,"locator"))));
  if(get(s,"title")!==s.title)textPair(box,"original",s.title);
  for(const key of ["accessed","origin","transcription","translation"])textPair(box,key,s[key]);
  const path=safeLink(s.path,true),url=safeLink(s.url,false);
  if(path){
    if(/\.(jpg|jpeg|png|webp|gif|avif)$/i.test(path))box.append(image(path,get(s,"title"),""));
    box.append(el("p"));
    box.lastChild.append(anchor(t("document"),path));
  }
  if(url)box.append(anchor(t("website"),url));
  return box;
}
function evidence(r){
  const box=el("div","evidence");
  if(r.text&&r.text!==get(r,"text"))textPair(box,"original",r.text);
  for(const key of ["reasoning","conflicts"])textPair(box,key,get(r,key));
  if(!r.sources?.length)box.append(field(t("missingCitation"),"warn"));
  for(const id of r.sources||[])box.append(source(sources.get(id)));
  return box;
}
function detail(r,title,print){
  const d=el("details"),s=el("summary");
  d.open=!!print;
  s.append(badge(r)," ",field(title,"","bdi"));
  if(r.date||r.place)s.append(field(join(r.date,get(r,"place")),"muted","div"));
  d.append(s,evidence(r));return d;
}
function dateMatches(date,summary){
  return String(date)===String(summary)||String(date).startsWith(String(summary)+"-");
}
function dates(p){
  return [["birth",p.birth],["death",p.death]].filter(([,v])=>v).map(([k,v])=>{
    const matched=claims.get(p.id).some(c=>c.kind===k&&confirmed(c)&&c.date&&dateMatches(c.date,v));
    return t(k)+" "+v+(matched?"":" ?");
  }).join(" · ");
}
function profile(p,print=false){
  const a=el("article","profile panel"),title=el("div","grow");
  const personName=name(p.id),d=dates(p);
  title.append(el("div","eyebrow",t("root")),field(personName,"","h2"));
  if(get(p,"name")!==p.name)title.append(field(p.name));
  const photo=safeLink(p.photo,true),initials=[...String(personName).trim()][0]||"";
  const face=photo&&/\.(jpg|jpeg|png|gif|webp|avif)$/i.test(photo)?image(photo,personName,"avatar"):el("span","avatar",initials);
  const ident=el("div","identity");ident.append(face,title);a.append(ident);
  if(d){
    const r=row();
    for(const k of ["birth","death"]){
      if(!p[k])continue;
      const cite=claims.get(p.id).find(c=>c.kind===k&&confirmed(c)&&c.date&&dateMatches(c.date,p[k]));
      if(cite&&!print){
        const b=button(t(k)+" "+p[k]+" ["+cite.sources.join(", ")+"]",()=>{
          const target=claimDetails.get(cite);target.open=true;target.scrollIntoView({block:"center"});
        },"text");r.append(b);
      }else{
        const n=field(t(k)+" "+p[k]+(cite?"":" ?"),cite?"muted":"warn","span");
        if(!cite)n.title=t("summary");r.append(n);
      }
    }
    a.append(r);
    if(d.includes(" ?"))a.append(field("? "+t("summary"),"muted","small"));
  }
  const aliases=get(p,"aliases");
  if(aliases?.length)a.append(field(t("aliases")+" · "+fmt(aliases),"aliases muted"));
  function section(key,elements){
    if(!elements.length)return;
    const box=el("section");box.append(el("h3","",t(key)),...elements);a.append(box);
  }
  const ties=relatives.get(p.id).map(({id,label,r})=>{
    const box=detail(r,t(label)+" · "+name(id),print);
    if(!print)box.insertBefore(button(t("reroot")+" → "+name(id),()=>jump(id),"text"),box.lastChild);
    return box;
  });
  const claimDetails=new Map(),all=claims.get(p.id).slice().sort((a,b)=>String(a.date||"~").localeCompare(String(b.date||"~")));
  const facts=predicate=>all.filter(predicate).map(c=>{
    const box=detail(c,get(c,"text"),print);claimDetails.set(c,box);return box;
  });
  section("facts",facts(c=>c.kind!=="context"&&confirmed(c)));
  section("relationships",ties);
  section("proposed",facts(c=>c.kind!=="context"&&uncertain(c)));
  section("excluded",facts(c=>c.kind!=="context"&&!c.review_needed&&c.status==="excluded"));
  section("context",facts(c=>c.kind==="context"));
  section("questions",(data.leads||[]).filter(l=>l.person===p.id&&l.state!=="resolved").map(l=>field(get(l,"next")||get(l,"title"),"")));
  return a;
}
function svg(tag,attrs={}){
  const node=doc.createElementNS("http://www.w3.org/2000/svg",tag);
  for(const [k,v] of Object.entries(attrs))node.setAttribute(k,v);
  return node;
}
function drawTree(){
  if(!selected){
    const msg=el("section","panel empty");msg.append(el("h2","",t(publicView?"approved":"empty")));
    if(!publicView)msg.append(field(t("start")));main.append(msg);return;
  }
  const workspace=el("div","workspace"),panel=el("section","panel sticky"),fieldBox=el("div","field");
  const bar=el("div","actions"),stage=el("div","stage"),canvas=el("div","canvas"),scale=el("span","count");
  const legend=el("div","legend");
  legend.append(el("span","key",t("confirmed")),el("span","key uncertain",t("uncertain")),el("span","",t("connections")));
  fieldBox.tabIndex=0;fieldBox.setAttribute("role","region");fieldBox.setAttribute("aria-label",t("tree"));
  stage.append(canvas);fieldBox.append(stage);panel.append(bar,fieldBox,legend);
  workspace.append(panel,profile(people.get(selected)));main.append(workspace);
  bar.append(button(t("people")+" · "+people.size,()=>go("people")),el("span","grow"),
    button("−",()=>resize(zoom/1.2),"icon",t("zoom")+" −"),scale,
    button("+",()=>resize(zoom*1.2),"icon",t("zoom")+" +"),
    button(t("fit"),()=>resize(fit())));
  let width,height,fx,fy;
  const fit=()=>Math.min(1,fieldBox.clientHeight/height,fieldBox.clientWidth/width);
  function resize(amount,center=false){
    const w=fieldBox.clientWidth,h=fieldBox.clientHeight;
    const cx=center?fx:(fieldBox.scrollLeft+w/2-canvas.offsetLeft)/zoom;
    const cy=center?fy:(fieldBox.scrollTop+h/2-canvas.offsetTop)/zoom;
    zoom=Math.min(2.5,Math.max(Math.min(.2,fit()),amount));scale.textContent=Math.round(zoom*100)+"%";
    stage.style.width=Math.max(w,width*zoom)+"px";stage.style.height=Math.max(h,height*zoom)+"px";
    canvas.style.left=Math.max(0,(w-width*zoom)/2)+"px";canvas.style.top=Math.max(0,(h-height*zoom)/2)+"px";
    canvas.style.transform="scale("+zoom+")";
    fieldBox.scrollLeft=cx*zoom+canvas.offsetLeft-w/2;
    fieldBox.scrollTop=cy*zoom+canvas.offsetTop-h/2;
  }
  function renderGraph(initial=false){
    const layers=new Map(),nodes=new Map([[selected,{id:selected,level:0,label:"root"}]]);
    // Scope expansion to this focus. Deduplicate ancestors and stop at cycles.
    for(const n of nodes.values()){
      if(!layers.has(n.level))layers.set(n.level,[]);
      layers.get(n.level).push(n);
      if(!expanded.has(n.id))continue;
      for(const link of links.get(n.id)){
        if(nodes.has(link.id))continue;
        const delta=["parent","adoptive","guardian"].includes(link.label)?-1:["child","adopted","ward"].includes(link.label)?1:0;
        nodes.set(link.id,{...link,level:n.level+delta,via:n.id});
      }
    }
    const top=Math.min(...layers.keys()),bottom=Math.max(...layers.keys());
    width=Math.max(...[...layers.values()].map(l=>l.length))*206+24;
    height=(bottom-top+1)*188+20;
    canvas.style.width=width+"px";canvas.style.height=height+"px";
    const lines=svg("svg",{width,height,"aria-hidden":"true"});canvas.replaceChildren(lines);
    for(const [level,layer] of layers)layer.forEach((n,i)=>{
      n.x=width/2+206*(i-(layer.length-1)/2);n.y=98+(level-top)*188;
      if(n.id===selected){fx=n.x;fy=n.y}
    });
    for(const n of nodes.values()){
      const focused=n.id===selected,maybe=n.r&&!confirmed(n.r);
      const card=el("div","node"+(focused?" focus":maybe?" maybe":"")+(n.r?.review_needed?" reviewing":""));card.dir=root.dir;
      card.style.left=(n.x-90)+"px";card.style.top=(n.y-55)+"px";
      const label=join(maybe?assessment(n.r):"",t(n.label),n.via&&n.via!==selected?name(n.via):"");
      const full=join(name(n.id),label,dates(people.get(n.id)));
      const b=button("",()=>jump(n.id),"nodeMain",full);
      b.append(el("small","relation",label),field(name(n.id),"nodeName","span"),el("small","",dates(people.get(n.id))));
      card.append(b);
      if(links.get(n.id).some(l=>l.id!==n.via)){
        const open=expanded.has(n.id),toggle=button(open?"−":"+",()=>{
          if(open)expanded.delete(n.id);else expanded.add(n.id);
          renderGraph();
          const target=nodes.get(n.id);
          if(target&&fieldBox.clientWidth<width*zoom)fieldBox.scrollLeft=target.x*zoom-fieldBox.clientWidth/2;
          fieldBox.focus({preventScroll:true});
        },"branch",t(open?"collapse":"expand")+" · "+name(n.id));
        toggle.setAttribute("aria-expanded",String(open));card.append(toggle);
      }
      canvas.append(card);
    }
    for(const r of data.relations){
      const a=nodes.get(r.a),b=nodes.get(r.b);
      if(!a||!b||r.status==="excluded"||a===b)continue;
      let d;
      if(a.level===b.level){
        if(Math.abs(a.x-b.x)===206)d="M"+a.x+" "+a.y+" H"+b.x;
        else d="M"+a.x+" "+(a.y-55)+" v-20 H"+b.x+" v20";
      }else{
        const mid=(a.y+b.y)/2;
        d="M"+a.x+" "+a.y+" V"+mid+" H"+b.x+" V"+b.y;
      }
      const p=svg("path",{d,"class":"path"+(confirmed(r)?"":" uncertain")+(r.review_needed?" reviewing":"")});
      const desc=svg("title");desc.textContent=join(name(a.id),t(r.kind),name(b.id),assessment(r));p.append(desc);lines.append(p);
    }
    resize(initial?Math.max(.72,fit()):zoom,true);
  }
  let drag;
  fieldBox.onpointerdown=e=>{
    if(e.pointerType!=="mouse"||e.button!==0||e.target.closest("button"))return;
    drag=[e.clientX+fieldBox.scrollLeft,e.clientY+fieldBox.scrollTop];
    fieldBox.setPointerCapture(e.pointerId);fieldBox.classList.add("drag");
  };
  fieldBox.onpointermove=e=>{if(drag){fieldBox.scrollLeft=drag[0]-e.clientX;fieldBox.scrollTop=drag[1]-e.clientY}};
  fieldBox.onlostpointercapture=()=>{drag=null;fieldBox.classList.remove("drag")};
  renderGraph(true);
  if(window.ResizeObserver){
    const observer=new ResizeObserver(()=>{if(fieldBox.isConnected)resize(zoom);else observer.disconnect()});
    observer.observe(fieldBox);
  }
}
function heading(label,n){
  const r=row(el("h2","grow",t(label)),el("span","badge",n));r.classList.add("tagline");main.append(r);
}
function drawPeople(){
  heading("people",people.size);
  const input=el("input","find");input.type="search";input.placeholder=t("index");input.setAttribute("aria-label",t("index"));
  const results=el("div","grid");results.id="results";main.append(input,results);
  const ordered=[...data.people].sort((a,b)=>name(a.id).localeCompare(name(b.id),lang));
  input.oninput=()=>{
    results.replaceChildren();
    const term=input.value.trim().normalize().toLowerCase();
    for(const p of ordered){
      if(![name(p.id),p.name,fmt(get(p,"aliases")),fmt(p.aliases)].join(" ").normalize().toLowerCase().includes(term))continue;
      const b=button("",()=>jump(p.id),"tile");b.append(field(name(p.id),"","strong"));
      const subtitle=join(dates(p),fmt(get(p,"aliases")));if(subtitle)b.append(field(subtitle,"","small"));
      if(claims.get(p.id).some(c=>c.review_needed)||relatives.get(p.id).some(x=>x.r.review_needed))b.append(badge({review_needed:true}));
      results.append(b);
    }
    if(!results.childElementCount)results.append(field(t("no")));
  };input.oninput();input.focus({preventScroll:true});
}
function drawSources(){
  heading("sources",sources.size);const grid=el("div","grid");
  for(const s of sources.values()){
    const tile=el("article","tile");tile.append(source(s));
    const ids=new Set();
    for(const c of data.claims)if(c.sources?.includes(s.id))ids.add(c.person);
    for(const r of data.relations)if(r.sources?.includes(s.id)){ids.add(r.a);ids.add(r.b)}
    for(const id of ids)tile.append(row(personLink(id)));
    for(const r of [...data.claims,...data.relations]){
      if(r.review_needed&&r.sources?.includes(s.id))tile.append(row(badge(r),field(get(r,"text")||join(name(r.a),t(r.kind),name(r.b)))));
    }
    grid.append(tile);
  }
  main.append(grid);
}
function dashboard(){
  heading("research",data.leads.length);
  const grid=el("div","grid");main.append(grid);
  function column(k,items,title,keys=[]){
    if(!items.length)return;
    const box=el("section","tile");box.append(el("h3","",join(t(k),items.length)));
    for(const r of items){
      const part=el("div","listing");
      if(r.review_needed)part.append(badge(r)," ");
      if(people.has(r.person))part.append(personLink(r.person));
      part.append(field(title(r),"","strong"));
      for(const key of keys){
        const v=get(r,key);if(v!=="")textPair(part,key,key==="state"?t(v):v);
      }
      if(r.sources?.length){
        const d=el("details");d.append(el("summary","",t("sources")),evidence(r));part.append(d);
      }
      box.append(part);
    }
    grid.append(box);
  }
  const ranked=data.leads.slice().sort((a,b)=>(b.priority||0)-(a.priority||0));
  const timeline=data.events.slice().reverse();
  column("leads",ranked,r=>get(r,"title"),["priority","state","reason","next","dependency"]);
  column("changes",data.changes,r=>join(r.date,get(r,"text")));
  column("events",timeline.slice(0,15),r=>join(get(leads.get(r.lead),"title"),t(r.outcome)),["result"]);
  column("needsReview",[...data.claims,...data.relations].filter(r=>r.review_needed),
    r=>get(r,"text")||join(name(r.a),t(r.kind),name(r.b)));
  column("conflicts",[...data.claims,...data.relations].filter(c=>c.conflicts||c.status==="disputed"),
    r=>get(r,"text")||join(name(r.a),t(r.kind),name(r.b)),["conflicts"]);
  column("hypotheses",data.hypotheses,r=>get(r,"title"),["evidence","contrary","next"]);
  column("archives",data.archives,r=>get(r,"title"),["years","gaps","languages","jurisdiction","access"]);
  column("coverage",timeline.filter(r=>r.source&&r.start!=null),r=>join(r.lead,r.source,t(r.side),r.start+"–"+r.end,t(r.outcome)),["step"]);
  column("tasks",data.tasks,r=>join(r.lead,r.source,t(r.side)),["state","cursor"]);
  column("notes",data.notes,r=>get(r,"title"),["text"]);
  if(!grid.childElementCount)grid.append(field(t("no")));
}
function atlas(){
  const entries=data.claims.filter(c=>c.place||c.lat!=null);
  heading("map",entries.length);
  const fieldMap=el("div","atlas");fieldMap.dir="ltr";
  const gridLayer=svg("svg",{viewBox:"0 0 360 180",preserveAspectRatio:"none","aria-hidden":"true"});
  const project=([lat,lon])=>(lon+180)+","+(90-lat);
  const valid=pair=>Array.isArray(pair)&&pair.length===2&&pair.every(Number.isFinite)&&Math.abs(pair[0])<=90&&Math.abs(pair[1])<=180;
  const select=el("select"),available=new Set(entries.map(c=>c.person));
  select.setAttribute("aria-label",t("people"));
  select.add(new Option(t("people")+" · "+available.size,""));
  for(const id of available)select.add(new Option(name(id),id));
  fieldMap.append(gridLayer);
  main.append(row(select,field(t("coordinates"))),field(join(t("precision"),t("sequence"))),fieldMap);
  const grid=el("div","grid");main.append(grid);
  function plot(){
  grid.replaceChildren();gridLayer.replaceChildren();fieldMap.replaceChildren(gridLayer);
  const rows=entries.filter(c=>!select.value||c.person===select.value).sort((a,b)=>String(a.date||"~").localeCompare(String(b.date||"~")));
  if(select.value){
    const points=rows.filter(c=>!c.review_needed&&c.date&&c.kind!=="context"&&c.status!=="excluded"&&valid([c.lat,c.lon])).map(c=>project([c.lat,c.lon]));
    if(points.length>1)gridLayer.append(svg("polyline",{points:points.join(" "),fill:"none",stroke:"var(--line)","stroke-width":1,"stroke-dasharray":"3 2"}));
  }
  rows.forEach((c,i)=>{
    const tile=el("article","tile");tile.tabIndex=-1;
    tile.append(el("h3","",join(i+1,get(c,"place"))),personLink(c.person));
    for(const key of ["modern_place","jurisdiction"])textPair(tile,key,get(c,key));
    if(!c.review_needed&&Array.isArray(c.boundary)&&c.boundary.length>=3&&c.boundary.length<=4000&&c.boundary.every(valid)){
      const border=svg("polygon",{points:c.boundary.map(project).join(" "),stroke:"var(--pine)",fill:"var(--tint)","fill-opacity":.3,"stroke-width":.55});
      const desc=svg("title");desc.textContent=join(i+1,get(c,"place"),c.date);border.append(desc);
      gridLayer.append(border);
    }
    if(valid([c.lat,c.lon])){
      const lat=c.lat,lon=c.lon,pin=button(i+1,()=>tile.focus(),c.review_needed?"reviewing approx":c.approximate===false?"":"approx",join(get(c,"place"),name(c.person),assessment(c)));
      pin.style.left=(lon+180)/3.6+"%";pin.style.top=(90-lat)/1.8+"%";
      fieldMap.append(pin);tile.append(field(join(Math.abs(lat)+"° "+t(lat>=0?"north":"south"),Math.abs(lon)+"° "+t(lon>=0?"east":"west"))));
    }
    tile.append(detail(c,get(c,"text")));grid.append(tile);
  });
  }
  select.onchange=plot;plot();
}
function go(to){
  page=to;main.replaceChildren();header.replaceChildren();doc.title=t("archive");
  const brand=el("div","brand"),logo=svg("svg",{viewBox:"0 0 36 42","aria-hidden":"true"});
  logo.append(svg("path",{d:"M3 39V18a15 15 0 1 1 30 0v21z M18 39V10 M18 25 9 16 M18 30l9-9 M11 34h14",fill:"none",stroke:"currentColor","stroke-width":"1.8"}));
  const wordmark=el("div");wordmark.append(el("h1","",doc.title),el("div","eyebrow",t(publicView?"public":"private")));
  brand.append(logo,wordmark);
  const nav=el("nav"),tools=el("div","tools"),select=el("select");
  const views={tree:drawTree,people:drawPeople};
  if(sources.size)views.sources=drawSources;
  if(maps)views.map=atlas;
  if(!publicView)views.research=dashboard;
  for(const key of Object.keys(views)){
    const b=button(t(key),()=>go(key));if(key===page)b.setAttribute("aria-current","true");nav.append(b);
  }
  select.setAttribute("aria-label",t("language"));
  codes.forEach((code,i)=>select.add(new Option(["English","Русский","עברית"][i],code,false,lang===code)));
  select.onchange=()=>{lang=select.value;root.lang=lang;root.dir=lang==="he"?"rtl":"ltr";go(page)};
  tools.append(select,button("◐",()=>root.dataset.theme=root.dataset.theme==="dark"?"light":"dark","icon",t("theme")),
    button("⎙",()=>window.print(),"icon",t("print")));
  header.append(brand,nav,tools);views[page]();window.scrollTo(0,0);
}
const paper=doc.getElementById("paper");
window.addEventListener("beforeprint",()=>{
  paper.replaceChildren();
  for(const p of people.values())paper.append(profile(p,true));
  if(!people.size)paper.append(el("p","",doc.title));
});
window.addEventListener("afterprint",()=>paper.replaceChildren());
go("tree");
})();
