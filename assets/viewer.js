"use strict";
(() => {
const dict = {
  nicknames:["Nicknames","Домашние имена","כינויי חיבה"],
  retiredMethod:["Strategy set aside","Метод отложен","דרך חיפוש שהושהתה"],
  avenues:["Search checklist","Проверка направлений поиска","בדיקת אפיקי חיפוש"],
  reopenWhen:["Revisit when","Когда вернуться","מתי לחזור לחיפוש"],
  names:["Names and scripts","Имена и письменности","שמות וכתיבים"],
  geography:["Historical boundaries","Исторические границы","גבולות היסטוריים"],
  collections:["Independent collections","Независимые фонды","אוספים עצמאיים"],
  associates:["Relatives and witnesses","Родные и свидетели","קרובים ועדים"],
  checkCoverage:["Coverage and gaps","Охват и пробелы","כיסוי ופערים"],
  searched:["Searched","Проверено","נבדק"],unavailableRoute:["Unavailable","Недоступно","לא זמין"],
  inapplicable:["Inapplicable","Неприменимо","לא רלוונטי"],promising:["Promising","Перспективно","מבטיח"],
  news:["What’s new","Что нового","מה חדש"],allNews:["All updates","Все обновления","כל העדכונים"],
  newPeople:["New relatives","Новые родственники","קרובים חדשים"],discoveries:["Discoveries","Находки","תגליות"],
  newLinks:["New relationships","Новые связи","קשרים חדשים"],newDocs:["New documents","Новые документы","מסמכים חדשים"],
  revised:["Revisions","Изменения","שינויים"],changedFields:["Changed","Изменено","שינוי"],
  sinceVisit:["Since your last visit","С прошлого визита","מאז הביקור האחרון"],
  unreadNews:["Unread","Не прочитано","לא נקראו"],markRead:["Mark all as read","Отметить всё как прочитанное","סימון הכול כנקרא"],
  runLabel:["Session","Сеанс","מפגש"],recentSort:["Recently added","Сначала новые","נוספו לאחרונה"],
  docSort:["Default order","Обычный порядок","סדר רגיל"],
  firstVisit:["This first visit sets your starting point. New additions will be marked here.","Первое посещение станет точкой отсчёта для новых записей.","הביקור הראשון הוא נקודת ההתחלה לעדכונים חדשים."],
  sessionOnly:["This browser can’t save your reading progress.","Браузер не сохраняет историю просмотра.","הדפדפן אינו שומר את מצב הקריאה."],
  eventDate:["Date","Дата","תאריך"],locator:["Source reference","Ссылка на источник","הפניה למקור"],
  pdfPage:["PDF page","Страница PDF","עמוד PDF"],
  documents:["Documents & photos","Документы и фото","מסמכים ותמונות"],photo:["Photo","Фото","תמונה"],
  researchFiles:["Research files","Материалы поиска","קובצי מחקר"],viewAll:["View all","Все","הצגת הכול"],
  directDoc:["Direct citation","Прямая ссылка","אזכור ישיר"],familyDoc:["Related record","Связанная запись","רשומה קשורה"],
  reading:["Reading notes","Примечания","הערות קריאה"],citedFor:["Where this source is cited","С чем связана запись","טענות המבוססות על המקור"],
  docYear:["Year","Год","שנה"],placesFilter:["Place","Место","מקום"],repository:["Archive","Архив","ארכיון"],
  docType:["Document type","Тип документа","סוג המסמך"],docState:["Review status","Состояние","מצב בדיקה"],
  noTranslation:["No translation","Без перевода","ללא תרגום"],noReading:["No transcription","Нет расшифровки","ללא תמלול"],
  unchecked:["No recorded examination","Нет отметки о проверке","ללא בדיקה מתועדת"],resetFilters:["Reset filters","Сбросить","איפוס"],
  findDoc:["Search titles and text","Поиск по названию и тексту","חיפוש בכותרת ובטקסט"],pages:["pages","стр.","עמ׳"],
  unavailable:["File unavailable","Файл недоступен","הקובץ לא זמין"],openPdf:["Open original PDF","Открыть PDF","פתיחת PDF"],
  fitScan:["Fit","Вписать","התאמה"],rotate:["Rotate","Повернуть","סיבוב"],closeDoc:["Close","Закрыть","סגירה"],
  prevDoc:["Previous page","Назад","עמוד קודם"],nextDoc:["Next page","Далее","עמוד הבא"],

  sibling:["Sibling","Брат или сестра","אח או אחות"],relative:["Relative","Родственник","קרוב משפחה"],
  grandparent:["Grandparent","Бабушка или дедушка","סב או סבתא"],grandchild:["Grandchild","Внук или внучка","נכד או נכדה"],
  from:["Path from","Путь от","מסלול מאת"],noPath:["No known path","Связь не найдена","אין מסלול ידוע"],
  pin:["Start here","Начать здесь","התחלה כאן"],more:["Show more","Показать ещё","הצגת עוד"],
  printScope:["Print selection","Объём печати","בחירת הדפסה"],full:["All profiles","Все профили","כל הפרופילים"],
  person:["This person","Этот человек","אדם נבחר"],branch:["This person and descendants","Этот человек и потомки","אדם נבחר וצאצאים"],
  compact:["Skip scans and transcripts","Без сканов и расшифровок","ללא סריקות ותמלילים"],
  printNow:["Print","Печать","הדפסה"],reference:["Source appendix","Список источников","נספח מקורות"],
  evidenceIndex:["Evidence index","Указатель источников","מפתח ראיות"],
  archive:["Family archive","Семейный архив","ארכיון משפחתי"],
  tree:["Family tree","Дерево","עץ משפחה"],people:["People","Люди","אנשים"],
  sources:["Sources","Источники","מקורות"],research:["Research","Поиск","מחקר"],
  map:["Places","Места","מקומות"],theme:["Light / dark","Светлый / тёмный режим","בהיר / כהה"],
  print:["Print all profiles","Печать всех профилей","הדפסת כל הפרופילים"],
  treeCenter:["Tree center","Центр дерева","מרכז העץ"],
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
  summary:["Date still needs confirmation","Дата требует подтверждения","התאריך דורש אימות"],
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
  connections:["Select a name for details. Use + to expand.","Выберите имя для просмотра. Нажмите + для раскрытия.","בחרו שם לפרטים. לחצו על + להרחבה."],
};
const codes = ["en","ru","he"];
const doc=document, root=doc.documentElement, main=doc.querySelector("main"), header=doc.querySelector("header");
const data=JSON.parse(doc.getElementById("family-data").textContent);
const publicView=doc.body.dataset.public==="1", maps=doc.body.dataset.maps==="1";
const options=JSON.parse(doc.getElementById("view-settings").textContent);
let origin=options.focus??data.people[0]?.id;
let lang=root.lang, page="tree", selected=origin, zoom=1, expanded=new Set([selected]),treeRoot=selected,selectCard=null;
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
// A generic link can be named more precisely when both parent links are supported.
function sharedParent(a,b){
  const parents=new Set(links.get(a).filter(l=>l.label==="parent"&&confirmed(l.r)).map(l=>l.id));
  return links.get(b).some(l=>l.label==="parent"&&confirmed(l.r)&&parents.has(l.id));
}
for(const [id,list] of relatives)for(const edge of list){
  if(edge.label==="other"&&edge.r.status!=="excluded"&&sharedParent(id,edge.id))edge.label="sibling";
}
for (const list of relatives.values()) list.sort((a,b)=>Number(confirmed(b.r))-Number(confirmed(a.r)));
for (const list of links.values()) list.sort((a,b)=>Number(confirmed(b.r))-Number(confirmed(a.r)));
// Build once in record order. Keep first appearance of each person.
const citations=new Map();
for(const r of [...data.claims,...data.relations]){
  for(const id of new Set(r.sources||[])){
    if(!citations.has(id))citations.set(id,{people:new Set(),warnings:[]});
    const group=citations.get(id);
    for(const p of r.person?[r.person]:[r.a,r.b])group.people.add(p);
    if(r.review_needed)group.warnings.push(r);
  }
}
function pathTo(start,end){
  const via=new Map([[start,null]]);
  for(const id of via.keys()){
    if(id===end){
      const path=[];
      for(let at=end;at!==start;at=via.get(at).previous)path.push(via.get(at).edge);
      return path.reverse();
    }
    for(const edge of links.get(id)){
      if(!via.has(edge.id))via.set(edge.id,{previous:id,edge});
    }
  }
  return null;
}
function printPeople(){
  if(options.scope==="full")return [...people.values()];
  if(!selected)return [];
  const ids=new Set([selected]);
  if(options.scope==="branch"){
    for(const id of ids)for(const edge of links.get(id)){
      if(edge.r.a===id&&["parent","guardian","adoptive"].includes(edge.r.kind))ids.add(edge.id);
    }
  }
  return [...ids].map(id=>people.get(id)).filter(Boolean);
}
// Light by default. The header button switches to dark.
root.dataset.theme="light";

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
// Confirmed records carry their status as hidden text. Doubt is always visible.
function mark(r){
  return confirmed(r)?el("span","sr",assessment(r)):badge(r);
}
// Shorten complete ISO dates only. Ranges, estimates and invalid dates stay verbatim.
const dateFormats=new Map();
function shortDate(value){
  const raw=String(value??""),m=/^(\d{4})-(\d{2})(?:-(\d{2}))?$/.exec(raw);
  if(!m||m[1]==="0000")return raw;
  const day=new Date(0);day.setUTCFullYear(+m[1],+m[2]-1,+(m[3]||1));
  if(day.getUTCMonth()!==+m[2]-1||day.getUTCDate()!==+(m[3]||1))return raw;
  const key=lang+(m[3]?"d":"m");
  if(!dateFormats.has(key))dateFormats.set(key,new Intl.DateTimeFormat((lang==="en"?"en-GB":lang)+"-u-ca-gregory-nu-latn",
    {year:"numeric",month:"short",...(m[3]?{day:"numeric"}:{}),timeZone:"UTC"}));
  return dateFormats.get(key).format(day);
}
function dateLabel(value,cls="when"){
  const n=field(shortDate(value),cls,"span");n.title=String(value);return n;
}
const tones=new Map([["birth","birth"],["death","death"],["burial","death"],["residence","place"],["migration","place"],
  ["immigration","place"],["emigration","place"],["occupation","work"],["education","work"],["military","work"],
  ["marriage","union"],["partner","union"],["divorce","union"]]);
const kin=label=>["parent","adoptive","guardian"].includes(label)?" elder":["child","adopted","ward"].includes(label)?" younger":label==="partner"?" union":"";
function jump(id){
  if(page==="tree"&&selectCard?.(id))return;
  centerTree(id);
}
function centerTree(id){
  savedTree=null;
  treeRoot=selected=id;expanded=new Set([id]);zoom=1;go("tree");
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
  const a=el("a","",text);a.href=url;a.rel="noopener noreferrer";return a;
}
function image(path,alt,cls){
  const img=el("img",cls);img.alt=alt;img.loading="lazy";img.onerror=()=>img.remove();img.src=path;return img;
}
const media=new Map(),bySource=new Map(),uses=new Map();
for(const r of [...data.claims,...data.relations])for(const id of new Set(r.sources||[])){
  if(!uses.has(id))uses.set(id,[]);
  uses.get(id).push(r);
}
function addMedia(s,portrait=null){
  const sourcePages=s.pages?.length?s.pages:[{path:s.path,captions:[]}];
  let pages=sourcePages.map(p=>({...p,url:safeLink(p.path,true)})).filter(p=>p.url&&/\.(jpg|jpeg|png|webp|gif|avif|pdf)$/i.test(p.url));
  if(!pages.length)return;
  if(s.volume&&pages.some(p=>p.page))pages=pages.filter(p=>!p.url.toLowerCase().endsWith(".pdf"));
  const records=uses.get(s.id)||[],direct=new Set(s.subjects||[]),related=new Set(),years=new Set(),places=new Set();
  if(portrait)direct.add(portrait);
  const addYears=value=>{for(const y of String(value||"").match(/\b(?:1[0-9]{3}|20[0-9]{2})\b/g)||[])years.add(y)};
  addYears(s.date||s.title);
  if(s.place)places.add(s.place);
  for(const r of records){
    if(r.status==="excluded")continue;
    if(r.person&&!s.subjects?.length&&confirmed(r))direct.add(r.person);
    for(const id of r.person?[r.person]:[r.a,r.b])related.add(id);
    if(!s.date)addYears(r.date);
    if(!s.place&&r.place)places.add(r.place);
  }
  for(const id of direct)related.delete(id);
  const peopleIds=new Set([...direct,...related].filter(id=>people.has(id)));
  const family=s.gallery??(peopleIds.size>0&&!/^(administrative|inventory|guide|search|research)$/i.test(s.kind));
  const archive=s.archive||(s.locator?.includes(" · ")?s.locator.split(" · ")[0]:"");
  const item={s,pages,records,direct,related,peopleIds,years,places,archive,family,portrait,
    type:s.document_type||(portrait?"photo":pages[0].url.toLowerCase().endsWith(".pdf")?"PDF":s.kind)};
  const key=portrait?"photo:"+portrait:"doc:"+s.id;
  media.set(key,item);
  if(!portrait)bySource.set(s.id,item);
}
if(!publicView){
  for(const s of sources.values())addMedia(s);
  for(const p of people.values())if(p.photo)addMedia({title:name(p.id),path:p.photo},p.id);
}
const typeName=m=>m.s.document_type||t(m.type);
const mediaTitle=m=>m.portrait?name(m.portrait):get(m.s,"title");
function mediaItems(person,privateFiles=false){
  return [...media.values()].filter(m=>m.family!==privateFiles&&(!person||m.peopleIds.has(person)))
    .sort((a,b)=>Number(b.direct.has(person))-Number(a.direct.has(person))||Number(!!b.s.translation)-Number(!!a.s.translation));
}
function mediaCard(m,person){
  const b=button("",()=>openMedia(m),"mediaCard"),cover=el("span","cover");
  const page=m.pages[0];
  if(/\.pdf$/i.test(page.url))cover.append(el("strong","pdfLabel","PDF"));
  else{
    const img=image(page.url,mediaTitle(m),"");img.alt="";
    img.onerror=()=>cover.replaceChildren(field(t("unavailable")));
    cover.append(img);
  }
  if(m.pages.length>1)cover.append(el("span","pageCount",m.pages.length+" "+t("pages")));
  const info=el("span","mediaCaption");
  info.append(field(mediaTitle(m),"","strong"),field(join(typeName(m),m.s.date||""),"muted","small"));
  if(person)info.append(field(t(m.direct.has(person)?"directDoc":"familyDoc"),"docRole","small"));
  if(m.s.review_needed||m.records.some(r=>r.review_needed))info.append(badge({review_needed:true}));
  b.append(cover,info);return b;
}
function gallery(a,id){
  const items=mediaItems(id);
  if(!items.length)return;
  const box=el("section","personMedia"),grid=el("div","mediaGrid");
  const more=button(t("viewAll")+" ("+items.length+")",()=>{galleryPerson=id;go("documents")},"text");
  box.append(row(el("h3","grow",t("documents")),more),grid);
  for(const item of items.slice(0,3))grid.append(mediaCard(item,id));
  a.append(box);
}
// Keep one addition and the latest substantive edit, always showing current evidence.
const news=[],unreadByPerson=new Map();
const mediaHistory=m=>m.portrait?people.get(m.portrait).history:m.s.history;
const mediaAdded=m=>mediaHistory(m)?.media||mediaHistory(m)?.added;
function collect(r,kind,ids,h=r.history,m=null){
  if(!h)return;
  const added=m?mediaAdded(m):h.added;
  news.push({r,kind,ids,m,tick:added});
  if(!m?.portrait&&h.updated?.seq>added.seq)news.push({r,kind:"revised",ids,m,tick:h.updated});
}
if(!publicView&&data.historyKey){
  for(const p of people.values())collect(p,"newPeople",[p.id]);
  for(const r of data.claims)collect(r,"discoveries",[r.person]);
  for(const r of data.relations)collect(r,"newLinks",[r.a,r.b]);
  for(const m of media.values())if(m.family)collect(m.s,"newDocs",[...m.peopleIds],mediaHistory(m),m);
  news.sort((a,b)=>b.tick.seq-a.tick.seq);
}
const newest=news[0]?.tick.seq||0,visitKey="past-simple.visit."+data.historyKey;
let lastVisit=null,readThrough=newest,canSave=true,newsPerson="",newsFilter="allNews";
function saveVisit(){
  try{
    const prior=JSON.parse(localStorage.getItem(visitKey)||"{}");
    if(lastVisit===null&&Number.isSafeInteger(prior.visit)){
      lastVisit=prior.visit;readThrough=prior.read??lastVisit;
    }
    localStorage.setItem(visitKey,JSON.stringify({visit:Math.max(newest,prior.visit||0),read:Math.max(readThrough,prior.read||0)}));
  }catch{canSave=false}
}
if(newest)saveVisit();
function unread(){
  unreadByPerson.clear();
  let count=0;
  for(const e of news)if(e.tick.seq>readThrough){
    count++;
    for(const id of e.ids)unreadByPerson.set(id,(unreadByPerson.get(id)||0)+1);
  }
  return count;
}
let unseen=unread();
function showNews(id=""){
  newsPerson=id;newsFilter=id?"unreadNews":"allNews";go("news");
}
function newsEntry(e){
  const {r,m,tick,kind,ids}=e,box=el("article","newsItem "+kind);
  const top=row(el("span","newsKind",t(kind)));
  if(tick.seq>readThrough)top.append(el("span","unreadPill",t("unreadNews")));
  box.append(top);
  const names=row();
  for(const id of ids)names.append(personLink(id));
  if(ids.length)box.append(names);
  if(m)box.append(mediaCard(m,""));
  else if(r.status){
    const label=r.person?get(r,"text"):join(name(r.a),t(r.kind),name(r.b));
    const state=row();
    if(tick.before)state.append(field(t(tick.before),"muted","span"),root.dir==="rtl"?"←":"→");
    state.append(badge(r));
    box.append(state,detail(r,label,false));
  }else{
    if(lifespan(r))box.append(field(lifespan(r)));
    for(const edge of relatives.get(r.id).filter(l=>l.r.status!=="excluded").slice(0,3))
      box.append(detail(edge.r,name(edge.id),false,t(edge.label)));
  }
  if(tick.fields){
    const groups=new Set(tick.fields.map(k=>({
      status:"state",review_needed:"needsReview",a:"relationships",b:"relationships",person:"people",
      text:"text",name:"people",kind:"docType",date:"eventDate",place:"placesFilter",title:"documents",
      attachments:"documents",sha256:"documents",path:"documents",subjects:"people"
    })[k]||k));
    box.append(field(join(t("changedFields"),...[...groups].map(t)),"muted","small"));
    const reason=tick.why||get(r,"reasoning");
    if(reason)box.append(field(reason,"newsReason"));
  }
  return box;
}
function drawNews(){
  const area=el("section","newsFeed"),title=el("h2","grow",t("news"));
  const markAll=button(t("markRead"),()=>{
    readThrough=newest;saveVisit();unseen=unread();newsFilter="allNews";newsPerson="";go("news");
  },"markRead");
  markAll.disabled=!unseen;
  area.append(row(title,markAll));
  if(!canSave)area.append(field(t("sessionOnly")));
  else if(lastVisit===null)area.append(field(t("firstVisit")));
  const filters=el("div","newsFilters"),list=el("div","newsList");
  if(newsPerson)filters.append(button(name(newsPerson)+" ×",()=>{newsPerson="";go("news")}));
  const entries=newsPerson?news.filter(e=>e.ids.includes(newsPerson)):news;
  const tests={allNews:()=>true,sinceVisit:e=>lastVisit!==null&&e.tick.seq>lastVisit,
    unreadNews:e=>e.tick.seq>readThrough};
  for(const key of ["newPeople","discoveries","newLinks","newDocs","revised"])tests[key]=e=>e.kind===key;
  for(const [key,test] of Object.entries(tests)){
    const count=entries.filter(test).length;
    const b=button(join(t(key),count),()=>{newsFilter=key;go("news")});
    b.setAttribute("aria-pressed",String(newsFilter===key));b.disabled=!count&&key!==newsFilter;filters.append(b);
  }
  area.append(filters,list);main.append(area);
  const shown=entries.filter(tests[newsFilter]);
  if(!shown.length)list.append(field(t("no")));
  let previous="";
  batches(list,shown,e=>{
    const wrap=el("div"),day=e.tick.when.slice(0,10);
    const group=join(shortDate(day)+" UTC",e.tick.session?t("runLabel")+" "+e.tick.session:"");
    if(group!==previous)wrap.append(el("h3","newsDay",group));
    previous=group;
    wrap.append(newsEntry(e));return wrap;
  },20);
}

let galleryPerson="",researchFiles=false;
function drawDocuments(){
  if(publicView)return;
  const all=mediaItems("",researchFiles);
  const title=el("h2","grow",t(researchFiles?"researchFiles":"documents")),count=el("span","badge");
  main.append(row(title,count,button(t(researchFiles?"research":"tree"),()=>go(researchFiles?"research":"tree"))));
  const filters=el("div","filters"),grid=el("div","mediaGrid"),search=el("input");
  const input=(key,values,display=x=>x)=>{
    const select=el("select");select.setAttribute("aria-label",t(key));select.add(new Option(t(key),""));
    for(const v of [...new Set(values)].filter(Boolean).sort((a,b)=>display(a).localeCompare(display(b),lang)))
      select.add(new Option(display(v),v));
    select.onchange=draw;filters.append(select);return select;
  };
  search.type="search";search.placeholder=t("findDoc");search.setAttribute("aria-label",t("findDoc"));search.oninput=draw;filters.append(search);
  const person=input("people",all.flatMap(m=>[...m.peopleIds]),name);
  if(galleryPerson&&all.some(m=>m.peopleIds.has(galleryPerson)))person.value=galleryPerson;
  const year=input("docYear",all.flatMap(m=>[...m.years]));
  const place=input("placesFilter",all.flatMap(m=>[...m.places]));
  const archive=input("repository",all.map(m=>m.archive)),type=input("docType",all.map(typeName));
  const state=input("docState",["noTranslation","noReading","unchecked","needsReview"],t);
  const order=input("docSort",["recentSort"],t);
  filters.append(button(t("resetFilters"),()=>{for(const e of [person,year,place,archive,type,state,search,order])e.value="";draw()},"text"));
  main.append(filters,grid);
  function draw(){
    galleryPerson=person.value;
    const q=search.value.trim().normalize().toLowerCase();
    const results=all.filter(m=>{
      const s=m.s;
      if(person.value&&!m.peopleIds.has(person.value)||year.value&&!m.years.has(year.value)||
         place.value&&!m.places.has(place.value)||archive.value&&archive.value!==m.archive||
         type.value&&type.value!==typeName(m))return false;
      if(state.value==="noTranslation"&&s.translation||state.value==="noReading"&&s.transcription||
        state.value==="unchecked"&&(s.examined??!!(s.transcription||s.translation||m.records.length))||
        state.value==="needsReview"&&!s.review_needed&&!m.records.some(r=>r.review_needed))return false;
      return !q||[s.id,s.title,mediaTitle(m),s.transcription,s.translation,s.locator,s.place,m.archive,typeName(m),
        ...m.pages.flatMap(p=>p.captions),...[...m.peopleIds].map(name)].join(" ").normalize().toLowerCase().includes(q);
    });
    if(order.value==="recentSort")results.sort((a,b)=>(mediaAdded(b)?.seq||0)-(mediaAdded(a)?.seq||0));
    count.textContent=results.length+" / "+all.length;grid.replaceChildren();
    if(!results.length)grid.append(field(t("no")));
    else batches(grid,results,m=>mediaCard(m,person.value),24);
  }
  draw();
}
function openMedia(m){
  const {s,pages}=m,dialog=el("dialog","reader"),sheet=el("div","readerSheet"),notes=el("div","readerNotes");
  dialog.setAttribute("aria-label",mediaTitle(m));
  const close=()=>dialog.close(),title=el("strong","grow",mediaTitle(m));
  const top=row(title,button("×",close,"icon",t("closeDoc")));
  top.classList.add("readerTop");
  const stage=el("div","scanStage"),tools=el("div","scanTools"),caption=el("div","scanCaption");
  const prev=button("‹",()=>show(index-1),"icon",t("prevDoc")),next=button("›",()=>show(index+1),"icon",t("nextDoc"));
  const label=el("span","scanNumber"),link=anchor(t("document"),pages[0].url);
  let index=0,rotation=0,scale=1,x=0,y=0,img=null;
  const points=new Map();
  function paint(){
    if(!img)return;
    const factor=rotation%180?Math.min(stage.clientWidth/img.naturalHeight,stage.clientHeight/img.naturalWidth):
      Math.min(stage.clientWidth/img.naturalWidth,stage.clientHeight/img.naturalHeight);
    if(!Number.isFinite(factor)||!img.naturalWidth)return;
    img.style.width=img.naturalWidth*factor+"px";img.style.height=img.naturalHeight*factor+"px";
    img.style.transform="translate(-50%,-50%) translate("+x+"px,"+y+"px) rotate("+rotation+"deg) scale("+scale+")";
  }
  function reset(){x=y=0;scale=1;paint()}
  function magnify(n,cx=0,cy=0){
    const target=Math.max(1,Math.min(16,n));
    x=cx+(x-cx)*target/scale;y=cy+(y-cy)*target/scale;scale=target;
    if(scale===1)x=y=0;
    paint();
  }
  const controls=[button("−",()=>magnify(scale/1.35),"icon",t("zoom")+" −"),button(t("fitScan"),reset),
    button("+",()=>magnify(scale*1.35),"icon",t("zoom")+" +"),button("↻",()=>{rotation=(rotation+90)%360;reset()},"icon",t("rotate"))];
  tools.dir="ltr";tools.append(prev,label,next,...controls,link);
  stage.tabIndex=0;stage.setAttribute("aria-label",t("zoom"));
  stage.onpointerdown=e=>{stage.setPointerCapture(e.pointerId);points.set(e.pointerId,[e.clientX,e.clientY])};
  const span=()=>{const [a,b]=points.values();return Math.hypot(b[0]-a[0],b[1]-a[1])};
  stage.onpointermove=e=>{
    const old=points.get(e.pointerId);if(!old)return;
    const distance=points.size===2?span():0;
    points.set(e.pointerId,[e.clientX,e.clientY]);
    if(distance)magnify(scale*span()/distance);
    else if(points.size===1){x+=e.clientX-old[0];y+=e.clientY-old[1];paint()}
  };
  stage.onlostpointercapture=e=>points.delete(e.pointerId);
  let gesture=0;
  stage.addEventListener("wheel",e=>{
    if(!img)return;e.preventDefault();
    if(gesture)return;
    const r=stage.getBoundingClientRect();
    if(e.ctrlKey||scale===1)magnify(scale*Math.exp(-e.deltaY*.01),e.clientX-r.left-r.width/2,e.clientY-r.top-r.height/2);
    else{x-=e.deltaX;y-=e.deltaY;paint()}
  },{passive:false});
  for(const type of ["gesturestart","gesturechange","gestureend"])stage.addEventListener(type,e=>{
    e.preventDefault();if(type==="gesturestart")gesture=scale;
    if(type==="gesturechange"&&gesture)magnify(gesture*e.scale);
    if(type==="gestureend")gesture=0;
  },{passive:false});
  function show(i){
    if(i<0||i>=pages.length)return;
    index=i;rotation=0;points.clear();stage.replaceChildren();
    const p=pages[i],pdf=/\.pdf$/i.test(p.url);
    const volume=safeLink(s.volume,true);
    link.href=p.page&&volume?volume+"#page="+p.page:p.url;
    link.textContent=t(p.page&&volume?"openPdf":"document");
    caption.textContent=join(p.page?t("pdfPage")+" "+p.page:"",...p.captions);
    label.textContent=(index+1)+" / "+pages.length;
    prev.disabled=!index;next.disabled=index===pages.length-1;
    for(const b of controls)b.disabled=pdf;
    if(pdf){img=null;stage.append(anchor(t("openPdf"),p.url));return}
    const current=img=el("img");current.draggable=false;current.alt=caption.textContent||mediaTitle(m);
    current.onload=paint;current.onerror=()=>{if(current===img)stage.replaceChildren(field(t("unavailable")))};
    stage.append(current);reset();current.src=p.url;
  }
  dialog.onkeydown=e=>{
    if(e.key==="0")reset();
    if(e.key==="ArrowLeft")show(index-1);
    if(e.key==="ArrowRight")show(index+1);
    if(e.key==="+")magnify(scale*1.35);
    if(e.key==="-")magnify(scale/1.35);
  };
  sheet.append(tools,stage,caption);
  notes.append(field(join(typeName(m),s.date,s.place),"eyebrow"),field(mediaTitle(m),"","h2"));
  if(s.review_needed)notes.append(badge(s));
  const peopleRow=row();
  for(const id of m.peopleIds)peopleRow.append(button(name(id),()=>{close();jump(id)},"text"));
  if(m.peopleIds.size)notes.append(el("h3","",t("people")),peopleRow);
  for(const key of ["transcription","translation","reading"]){
    const value=get(s,key);
    if(value)notes.append(el("h3","",t(key)),field(value,"reading"));
  }
  if(m.records.length){
    notes.append(el("h3","",t("citedFor")));
    for(const r of m.records){
      const line=el("p");
      line.append(badge(r)," ",field(r.person?join(name(r.person),get(r,"text")):join(name(r.a),t(r.kind),name(r.b)),"","bdi"));
      notes.append(line);if(r.reasoning)textPair(notes,"reasoning",get(r,"reasoning"));
      if(r.conflicts)textPair(notes,"conflicts",get(r,"conflicts"));
    }
  }
  if(!m.portrait){
    notes.append(el("h3","",t("sources")),field(join(s.id,s.archive,get(s,"locator"))));
    for(const k of ["accessed","origin"])textPair(notes,k,s[k]);
    const url=safeLink(s.url,false);if(url)notes.append(anchor(t("website"),url));
  }
  const body=el("div","readerBody");body.append(sheet,notes);dialog.append(top,body);
  dialog.onclose=()=>{window.removeEventListener("resize",paint);dialog.remove()};
  doc.body.append(dialog);dialog.showModal();window.addEventListener("resize",paint);show(0);
}

function source(s,printing=false){
  const box=el("div","source");
  if(!s){box.append(el("strong","warn",t("missingCitation")));return box}
  const top=el("div","sourceTop");
  top.append(field(get(s,"title")||s.id,"","h4"),field(s.id,"sourceId","span"));box.append(top);
  const k=["index","tree"].includes(s.kind)?s.kind+"Source":s.kind;
  box.append(field(join(t(k),get(s,"locator"))));
  if(get(s,"title")!==s.title)textPair(box,"original",s.title);
  for(const key of ["accessed","origin"])textPair(box,key,s[key]);
  if(!printing||!options.compact){
    for(const key of ["transcription","translation"])textPair(box,key,s[key]);
  }
  if(!printing&&bySource.has(s.id))box.append(button(t("documents"),()=>openMedia(bySource.get(s.id)),"modeSwitch"));
  const path=safeLink(s.path,true),url=safeLink(s.url,false);
  if(path&&!(printing&&options.compact)){
    if(/\.(jpg|jpeg|png|webp|gif|avif)$/i.test(path))box.append(image(path,get(s,"title"),""));
    box.append(el("p"));
    box.lastChild.append(anchor(t("document"),path));
  }
  if(url)box.append(anchor(printing?url:t("website"),url));
  return box;
}
const references=new Map();
function evidence(r,printing=false){
  const box=el("div","evidence");
  if(!printing&&confirmed(r))textPair(box,"state",assessment(r));
  if(r.text&&r.text!==get(r,"text"))textPair(box,"original",r.text);
  for(const key of ["reasoning","conflicts"])textPair(box,key,get(r,key));
  if(!r.sources?.length)box.append(field(t("missingCitation"),"warn"));
  for(const id of new Set(r.sources||[])){
    if(!printing){box.append(source(sources.get(id)));continue}
    if(!references.has(id))references.set(id,"cite-"+(references.size+1));
    const ref=el("a","citation","["+id+"]");ref.href="#"+references.get(id);box.append(ref," ");
  }
  return box;
}
function lazyEvidence(d,r){
  let ready=false;
  function populate(){
    if(!ready&&d.open){d.append(evidence(r));ready=true}
  }
  d.addEventListener("toggle",populate);
  return populate;
}
function detail(r,title,print,lead=""){
  const d=el("details","record tone-"+(tones.get(r.kind)||"plain")+(confirmed(r)?"":" unsure")),s=el("summary");
  d.open=!!print;
  if(lead)s.append(field(lead,"when","span")," ");
  else if(r.date)s.append(dateLabel(r.date)," ");
  const body=el("span","what"),under=join(lead&&r.date?shortDate(r.date):"",get(r,"place"));
  body.append(field(title,"","bdi"));
  if(under)body.append(" ",field(under,"where","span"));
  body.append(" ",print?badge(r):mark(r));
  s.append(body);
  d.append(s);
  if(print)d.append(evidence(r,true));
  else d.populate=lazyEvidence(d,r);
  return d;
}
function dateMatches(date,summary){
  return String(date)===String(summary)||String(date).startsWith(String(summary)+"-");
}
function lifeDates(p){
  return [["birth",p.birth],["death",p.death]].filter(([,v])=>v).map(([k,v])=>{
    const matched=claims.get(p.id).some(c=>c.kind===k&&confirmed(c)&&c.date&&dateMatches(c.date,v));
    return {k,v,matched};
  });
}
function dates(p){
  return lifeDates(p).map(({k,v,matched})=>t(k)+" "+v+(matched?"":" ?")).join(" · ");
}
// Compact lifespan for cards. Each unmatched date keeps its own question mark.
function lifespan(p){
  const [b,d]=["birth","death"].map(k=>{
    if(!p[k])return "";
    return shortDate(p[k])+(claims.get(p.id).some(c=>c.kind===k&&confirmed(c)&&c.date&&dateMatches(c.date,p[k]))?"":" ?");
  });
  return b&&d?b+" – "+d:b?t("birth")+" "+b:d?t("death")+" "+d:"";
}
function profile(p,print=false){
  const a=el("article","profile panel"),title=el("div","grow");
  const personName=name(p.id),d=dates(p);
  title.append(field(personName,"","h2"));
  if(!print&&unreadByPerson.has(p.id))title.append(button(join(t("unreadNews"),unreadByPerson.get(p.id)),()=>showNews(p.id),"unreadPill"));
  if(get(p,"name")!==p.name)title.append(field(p.name));
  const photo=print&&options.compact?"":safeLink(p.photo,true),initials=monogram(p.id);
  const face=photo&&/\.(jpg|jpeg|png|gif|webp|avif)$/i.test(photo)?image(photo,personName,"avatar"):el("span","avatar",initials);
  const ident=el("div","identity");ident.append(face,title);a.append(ident);
  if(d){
    const r=row();r.classList.add("vitals");
    for(const k of ["birth","death"]){
      if(!p[k])continue;
      const cite=claims.get(p.id).find(c=>c.kind===k&&confirmed(c)&&c.date&&dateMatches(c.date,p[k]));
      if(cite&&!print){
        const b=button(t(k)+" "+shortDate(p[k])+" ["+cite.sources.join(", ")+"]",()=>{
          const target=claimDetails.get(cite)();target.open=true;target.populate();target.scrollIntoView({block:"center"});
        },"text");r.append(b);
      }else{
        const n=field(t(k)+" "+shortDate(p[k])+(cite?"":" ?"),cite?"muted":"warn","span");
        if(!cite)n.title=t("summary");r.append(n);
      }
    }
    a.append(r);
    if(d.includes(" ?"))a.append(field("? "+t("summary"),"muted","small"));
  }
  const aliases=get(p,"aliases");
  if(aliases?.length)a.append(field(t("aliases")+" · "+fmt(aliases),"aliases muted"));
  if(!print&&!publicView)gallery(a,p.id);
  function section(key,items,make){
    if(!items.length)return;
    const box=el("section",["facts","proposed","excluded","context"].includes(key)?"timeline":"");
    box.append(el("h3","",t(key)));a.append(box);
    if(key==="facts"&&!print)box.append(el("p","sectionNote",t("confirmed")));
    if(print){
      for(const item of items)box.append(make(item));
    }else return batches(box,items,make);
  }
  const claimDetails=new Map(),all=claims.get(p.id).slice().sort((a,b)=>String(a.date||"~").localeCompare(String(b.date||"~")));
  function facts(key,predicate){
    const records=all.filter(predicate),rendered=new Map();
    const reveal=section(key,records,c=>{
      const box=detail(c,get(c,"text"),print);rendered.set(c,box);return box;
    });
    if(!print)records.forEach((c,i)=>claimDetails.set(c,()=>{reveal(i);return rendered.get(c)}));
  }
  facts("facts",c=>c.kind!=="context"&&confirmed(c));
  section("relationships",relatives.get(p.id),({id,label,r})=>{
    const box=detail(r,name(id),print,t(label));
    if(!print)box.append(button(t("reroot")+" → "+name(id),()=>centerTree(id),"text"));
    return box;
  });
  facts("proposed",c=>c.kind!=="context"&&uncertain(c));
  facts("excluded",c=>c.kind!=="context"&&!c.review_needed&&c.status==="excluded");
  facts("context",c=>c.kind==="context");
  section("questions",(data.leads||[]).filter(l=>l.person===p.id&&l.state!=="resolved"),l=>field(get(l,"next")||get(l,"title"),""));
  return a;
}
function svg(tag,attrs={}){
  const node=doc.createElementNS("http://www.w3.org/2000/svg",tag);
  for(const [k,v] of Object.entries(attrs))node.setAttribute(k,v);
  return node;
}
let captureTree=null,savedTree=null;
function monogram(id){
  const parts=String(name(id)).trim().split(/\s+/u);
  return (parts.length>1?[parts[0],parts.at(-1)]:parts).map(word=>Array.from(word)[0]).join("").toLocaleUpperCase(lang);
}
function tone(id){
  let hash=0;
  for(const c of String(id))hash=(hash*31+c.codePointAt(0))>>>0;
  return "tone"+hash%6;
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
  const sidebar=el("div","sidebar"),cards=new Map();
  function showProfile(){
    const article=profile(people.get(selected));
    if(origin!==selected){
      const trail=row(el("span","eyebrow",t("from")),personLink(origin));
      trail.classList.add("trail");
      const path=pathTo(origin,selected);
      if(!path)trail.append(field(t("noPath")));
      for(const edge of path||[]){
        trail.append(row(el("span","muted",(root.dir==="rtl"?"← ":"→ ")+t(edge.label)),badge(edge.r),personLink(edge.id)));
      }
      trail.append(button(t("pin"),()=>{origin=selected;showProfile()}));
      article.prepend(trail);
    }
    if(selected!==treeRoot)article.prepend(button(t("reroot"),()=>centerTree(selected),"text"));
    sidebar.replaceChildren(article);
    sidebar.scrollTop=0;
  }
  selectCard=id=>{
    if(!cards.has(id))return false;
    if(id===selected)return true;
    const previous=cards.get(selected);
    previous?.card.classList.remove("focus");
    previous?.b.setAttribute("aria-pressed","false");
    selected=id;
    const current=cards.get(id);
    current.card.classList.add("focus");
    current.b.setAttribute("aria-pressed","true");
    showProfile();
    return true;
  };
  showProfile();
  workspace.append(panel,sidebar);main.append(workspace);
  function tool(key,path,action,showText=false){
    const control=button("",action,"treeTool",t(key));
    const icon=svg("svg",{viewBox:"0 0 24 24",fill:"none",stroke:"currentColor","stroke-width":1.8,"stroke-linecap":"round","stroke-linejoin":"round","aria-hidden":"true"});
    icon.append(svg("path",{d:path}));control.append(icon);
    if(showText)control.append(el("span","toolLabel",t(key)));
    return control;
  }
  const directory=tool("people","M15 20v-2a5 5 0 0 0-5-5H7a5 5 0 0 0-5 5v2 M12.5 7a4 4 0 1 1-8 0 4 4 0 1 1 8 0 M16 4a4 4 0 0 1 0 7 M18 14q4 1 4 6",()=>go("people"),true);
  directory.append(el("span","total",people.size));
  const controls=el("div","zoomControls");controls.dir="ltr";
  controls.append(button("−",()=>resize(zoom/1.2),"icon",t("zoom")+" −"),scale,
    button("+",()=>resize(zoom*1.2),"icon",t("zoom")+" +"));
  if(!publicView)bar.append(tool("research","M18 10a7 7 0 1 1-14 0 7 7 0 1 1 14 0 M16 15l6 6",()=>go("research"),true));
  if(!publicView)bar.lastChild.classList.add("modeSwitch");
  bar.append(directory,el("span","grow"),controls,
    tool("root","M20 12a8 8 0 1 1-16 0 8 8 0 1 1 16 0 M12 1v5m0 12v5M1 12h5m12 0h5 M11 12h2",()=>resize(zoom,true)),
    tool("fit","M3 9V4h5m8 0h5v5M3 15v5h5m8 0h5v-5",()=>resize(fit()),true));
  let width,height;
  const fit=()=>Math.min(1.4,fieldBox.clientHeight/height,fieldBox.clientWidth/width);
  function resize(amount,center=false,point=null){
    const w=fieldBox.clientWidth,h=fieldBox.clientHeight;
    const [px,py]=point||[w/2,h/2];
    const cx=center?cards.get(selected).x:(fieldBox.scrollLeft+px-canvas.offsetLeft)/zoom;
    const cy=center?cards.get(selected).y:(fieldBox.scrollTop+py-canvas.offsetTop)/zoom;
    zoom=Math.min(2.5,Math.max(Math.min(.2,fit()),amount));scale.textContent=Math.round(zoom*100)+"%";
    stage.style.width=Math.max(w,width*zoom)+"px";stage.style.height=Math.max(h,height*zoom)+"px";
    canvas.style.left=Math.max(0,(w-width*zoom)/2)+"px";canvas.style.top=Math.max(0,(h-height*zoom)/2)+"px";
    canvas.style.transform="scale("+zoom+")";
    fieldBox.scrollLeft=cx*zoom+canvas.offsetLeft-px;
    fieldBox.scrollTop=cy*zoom+canvas.offsetTop-py;
  }
  function renderGraph(initial=false){
    cards.clear();
    const layers=new Map(),nodes=new Map([[treeRoot,{id:treeRoot,level:0,label:"treeCenter"}]]);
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
    if(!nodes.has(selected)){selected=treeRoot;showProfile()}
    const cardWidth=234,pitch=cardWidth+32;
    width=Math.max(...[...layers.values()].map(l=>l.length))*pitch+24;
    canvas.style.width=width+"px";
    const lines=svg("svg",{width,"aria-hidden":"true"});canvas.replaceChildren(lines);
    for(const n of nodes.values()){
      const focused=n.id===selected,maybe=n.r&&!confirmed(n.r);
      const card=el("div","node"+(focused?" focus":"")+(maybe?" maybe":"")+(n.r?.review_needed?" reviewing":""));card.dir=root.dir;
      card.classList.add(tone(n.id));card.style.width=cardWidth+"px";
      const person=people.get(n.id),via=nodes.get(n.via);
      let role=n.label==="other"?"relative":n.label;
      let through=via&&via.id!==treeRoot?name(via.id):"";
      if(through&&via.via===treeRoot&&confirmed(via.r)){
        if(role==="child"&&via.label==="parent"&&confirmed(n.r)){role="sibling";through=""}
        if(role==="parent"&&via.label==="parent"){role="grandparent";through=""}
        if(role==="child"&&via.label==="child"){role="grandchild";through=""}
      }
      const label=join(t(role),through,maybe?assessment(n.r):"");
      const full=join(name(n.id),label,dates(person));
      const b=button("",()=>jump(n.id),"nodeMain",full);
      const mark=el("span","monogram",monogram(n.id));mark.setAttribute("aria-hidden","true");mark.dir="auto";
      const info=el("span","nodeInfo");
      info.append(field(label,"relation","span"),field(name(n.id),"nodeName","span"));
      b.append(mark,info);
      const lifespan=el("span","lifeDates");
      for(const {k,v,matched} of lifeDates(person)){
        const part=el("span","lifeDate");
        part.title=t(k)+(matched?"":" · "+t("summary"));
        const value=field(shortDate(v),"dateValue","bdi");
        if(!matched)value.append(el("strong","warn"," ?"));
        part.append(el("span","dateLabel",t(k)),value);
        lifespan.append(part);
      }
      if(lifespan.childElementCount)b.append(lifespan);
      Object.assign(n,{card,b});cards.set(n.id,n);
      b.setAttribute("aria-pressed",String(focused));
      card.append(b);
      if(links.get(n.id).some(l=>l.id!==n.via)){
        const open=expanded.has(n.id),toggle=button(open?"−":"+",()=>{
          if(open)expanded.delete(n.id);else expanded.add(n.id);
          const x=canvas.offsetLeft+n.x*zoom-fieldBox.scrollLeft,y=canvas.offsetTop+n.y*zoom-fieldBox.scrollTop;
          renderGraph();
          const target=cards.get(n.id);
          if(target){
            fieldBox.scrollLeft=canvas.offsetLeft+target.x*zoom-x;
            fieldBox.scrollTop=canvas.offsetTop+target.y*zoom-y;
          }
          fieldBox.focus({preventScroll:true});
        },"branch",t(open?"collapse":"expand")+" · "+name(n.id));
        toggle.setAttribute("aria-expanded",String(open));card.append(toggle);
      }
      canvas.append(card);
    }
    // Measure natural sizes as a batch so translations and full dates can wrap freely.
    for(const n of nodes.values())n.h=n.card.offsetHeight||106;
    height=38;
    for(const level of [...layers.keys()].sort((a,b)=>a-b)){
      const layer=layers.get(level),tallest=Math.max(...layer.map(n=>n.h));
      if(level===0&&layer.length>2){
        const center=layer.shift(),partners=layer.filter(n=>n.via===treeRoot&&n.label==="partner");
        const rest=layer.filter(n=>!partners.includes(n));
        rest.splice(Math.ceil(rest.length/2),0,center,...partners);
        layer.splice(0,layer.length,...rest);
      }
      layer.forEach((n,i)=>{
        n.x=width/2+pitch*(i-(layer.length-1)/2)*(root.dir==="rtl"?-1:1);
        n.y=height+tallest/2;n.rail=height-20;
        n.card.style.left=(n.x-cardWidth/2)+"px";
        n.card.style.top=(n.y-n.h/2)+"px";
      });
      height+=tallest+62;
    }
    height-=30;canvas.style.height=height+"px";lines.setAttribute("height",height);
    // Use one rail for each distinct set of visible, confirmed parents.
    const families=new Map();
    for(const n of nodes.values()){
      const ids=links.get(n.id).filter(l=>l.label==="parent"&&confirmed(l.r)&&nodes.get(l.id)?.level===n.level-1).map(l=>l.id).sort();
      if(ids.length){
        const key=JSON.stringify(ids);
        if(!families.has(key))families.set(key,[]);
        families.get(key).push(n);
      }
    }
    const groupsPerLevel=new Map();
    for(const [n] of families.values())groupsPerLevel.set(n.level,(groupsPerLevel.get(n.level)||0)+1);
    for(const family of families.values()){
      if(family.length>1&&groupsPerLevel.get(family[0].level)===1)
        for(const n of family)n.bus=n.rail-8;
    }
    for(const r of data.relations){
      const a=nodes.get(r.a),b=nodes.get(r.b);
      if(!a||!b||r.status==="excluded"||a===b)continue;
      if(r.kind==="other"&&confirmed(r)&&links.get(a.id).some(edge=>
        edge.label==="parent"&&confirmed(edge.r)&&nodes.has(edge.id)&&
        links.get(b.id).some(l=>l.id===edge.id&&l.label==="parent"&&confirmed(l.r))))continue;
      let d;
      if(a.level===b.level){
        if(Math.abs(a.x-b.x)===pitch)d="M"+a.x+" "+a.y+" H"+b.x;
        else{
          const rail=a.rail;
          const bend=Math.sign(b.x-a.x)*10;
          d=`M${a.x} ${a.y} V${rail+10} q0 -10 ${bend} -10 H${b.x-bend} q${bend} 0 ${bend} 10 V${b.y}`;
        }
      }else{
        const [upper,lower]=a.y<b.y?[a,b]:[b,a];
        const start=upper.y+upper.h/2,end=lower.y-lower.h/2,mid=(start+end)/2;
        if(confirmed(r)&&r.kind==="parent"&&lower.bus&&a===upper){
          const bend=Math.sign(lower.x-upper.x)*9;
          d=bend?`M${upper.x} ${start} V${lower.bus-9} q0 9 ${bend} 9 H${lower.x-bend} q${bend} 0 ${bend} 9 V${end}`:`M${upper.x} ${start} V${end}`;
        }else d=`M${upper.x} ${start} C${upper.x} ${mid+12} ${lower.x} ${mid-12} ${lower.x} ${end}`;
      }
      const p=svg("path",{d,"class":"path"+(confirmed(r)?"":" uncertain")+(r.review_needed?" reviewing":"")});
      const relation=r.kind==="other"&&sharedParent(a.id,b.id)?"sibling":r.kind;
      const desc=svg("title");desc.textContent=join(name(a.id),t(relation),name(b.id),assessment(r));p.append(desc);lines.append(p);
    }
    resize(initial?Math.max(fieldBox.clientWidth<480 ? .69 : .91,fit()):zoom,true);
  }
  // Trackpad pinch arrives as a ctrl-wheel in Chromium and as a gesture in Safari.
  function pointer(e){
    const rect=fieldBox.getBoundingClientRect();
    return Number.isFinite(e.clientX)&&Number.isFinite(e.clientY)?[e.clientX-rect.left,e.clientY-rect.top]:null;
  }
  let gesture=null;
  fieldBox.addEventListener("wheel",e=>{
    if(!e.ctrlKey||!e.cancelable)return;
    e.preventDefault();
    if(gesture)return;
    const delta=e.deltaY*(e.deltaMode===1?16:e.deltaMode===2?fieldBox.clientHeight:1);
    resize(zoom*Math.exp(-delta*.01),false,pointer(e));
  },{passive:false});
  fieldBox.addEventListener("gesturestart",e=>{
    e.preventDefault();gesture={zoom,point:pointer(e)};
  },{passive:false});
  fieldBox.addEventListener("gesturechange",e=>{
    if(!gesture||!Number.isFinite(e.scale))return;
    e.preventDefault();resize(gesture.zoom*e.scale,false,gesture.point);
  },{passive:false});
  fieldBox.addEventListener("gestureend",e=>{e.preventDefault();gesture=null},{passive:false});
  let drag;
  fieldBox.onpointerdown=e=>{
    if(e.pointerType!=="mouse"||e.button!==0||e.target.closest("button"))return;
    drag=[e.clientX+fieldBox.scrollLeft,e.clientY+fieldBox.scrollTop];
    fieldBox.setPointerCapture(e.pointerId);fieldBox.classList.add("drag");
  };
  fieldBox.onpointermove=e=>{if(drag){fieldBox.scrollLeft=drag[0]-e.clientX;fieldBox.scrollTop=drag[1]-e.clientY}};
  fieldBox.onlostpointercapture=()=>{drag=null;fieldBox.classList.remove("drag")};
  const saved=savedTree;
  savedTree=null;
  renderGraph(!saved);
  if(saved){
    resize(saved.zoom,true);
    fieldBox.scrollLeft=saved.x;fieldBox.scrollTop=saved.y;
    sidebar.scrollTop=saved.profile;
  }
  captureTree=()=>({x:fieldBox.scrollLeft,y:fieldBox.scrollTop,zoom,profile:sidebar.scrollTop});
  if(window.ResizeObserver){
    const observer=new ResizeObserver(()=>{if(fieldBox.isConnected)resize(zoom);else observer.disconnect()});
    observer.observe(fieldBox);
  }
}
function heading(label,n){
  const r=row(el("h2","grow",t(label)),el("span","badge",n));r.classList.add("tagline");main.append(r);
}
function batches(container,items,make,limit=36){
  let cursor=0;
  const more=button("",()=>{more.remove();append(true)},"more");
  function append(focus){
    const start=cursor,stop=Math.min(items.length,cursor+limit);
    for(;cursor<stop;cursor++){
      const n=make(items[cursor]);
      container.append(n);
      if(focus&&cursor===start){if(n.tabIndex<0)n.tabIndex=-1;n.focus()}
    }
    if(cursor<items.length){
      more.textContent=t("more")+" · "+cursor+" / "+items.length;
      container.append(more);
    }
  }
  append(false);
  return index=>{
    while(cursor<items.length&&cursor<=index){more.remove();append(false)}
  };
}
function drawPeople(){
  heading("people",people.size);
  const input=el("input","find");input.type="search";input.placeholder=t("index");input.setAttribute("aria-label",t("index"));
  const results=el("div","grid");results.id="results";main.append(input,results);
  const ordered=[...data.people].sort((a,b)=>name(a.id).localeCompare(name(b.id),lang));
  input.oninput=()=>{
    results.replaceChildren();
    const term=input.value.trim().normalize().toLowerCase();
    const found=ordered.filter(p=>[name(p.id),p.name,fmt(get(p,"aliases")),fmt(p.aliases)].join(" ").normalize().toLowerCase().includes(term));
    batches(results,found,p=>{
      const b=button("",()=>jump(p.id),"tile");b.append(field(name(p.id),"","strong"));
      if(unreadByPerson.has(p.id))b.append(el("span","unreadPill",join(t("unreadNews"),unreadByPerson.get(p.id))));
      const subtitle=join(lifespan(p),fmt(get(p,"aliases")));if(subtitle)b.append(field(subtitle,"","small"));
      if(claims.get(p.id).some(c=>c.review_needed)||relatives.get(p.id).some(x=>x.r.review_needed))b.append(badge({review_needed:true}));
      return b;
    });
    if(!results.childElementCount)results.append(field(t("no")));
  };input.oninput();input.focus({preventScroll:true});
}
function drawSources(){
  heading("sources",sources.size);const grid=el("div","grid");
  batches(grid,[...sources.values()],s=>{
    const tile=el("article","tile");tile.append(source(s));
    const used=citations.get(s.id);
    if(used){
      batches(tile,[...used.people],id=>row(personLink(id)));
      for(const r of used.warnings)tile.append(row(badge(r),field(get(r,"text")||join(name(r.a),t(r.kind),name(r.b)))));
    }
    return tile;
  });
  main.append(grid);
}
function dashboard(){
  if(publicView)return;
  const actions=row(button(t("tree"),()=>go("tree"),"modeSwitch"));
  if(mediaItems("",true).length)actions.append(button(t("researchFiles"),()=>{researchFiles=true;galleryPerson="";go("documents")}));
  if(options.evidenceIndex)actions.append(anchor(t("evidenceIndex"),"evidence.html"));
  main.append(actions);
  heading("research",data.leads.length);
  const grid=el("div","grid");main.append(grid);
  function checklist(plan){
    const d=el("details","listing");
    d.append(el("summary","",t(plan.scope==="strategy"?"retiredMethod":"avenues")));
    if(plan.strategy)d.append(field(plan.strategy));
    for(const [key,route] of Object.entries(plan.avenues||{})){
      const label=t(key==="coverage"?"checkCoverage":key);
      d.append(el("strong","",join(label,t(route.status==="unavailable"?"unavailableRoute":route.status))),
        field(route.reason));
      textPair(d,"nicknames",route.nicknames);
      for(const id of route.events||[]){
        const event=eventById.get(id);
        if(event)d.append(field(join(t(event.outcome),get(event,"result")),"muted","small"));
      }
    }
    textPair(d,"gaps",plan.gaps);
    textPair(d,"reopenWhen",plan.reopen_when);
    return d;
  }
  const eventById=byId(data.events);
  function column(k,items,title,keys=[]){
    if(!items.length)return;
    const box=el("section","tile");box.append(el("h3","",join(t(k),items.length)));
    batches(box,items,r=>{
      const part=el("div","listing");
      if(r.review_needed)part.append(badge(r)," ");
      if(people.has(r.person))part.append(personLink(r.person));
      part.append(field(title(r),"","strong"));
      for(const key of keys){
        const v=get(r,key);if(v!=="")textPair(part,key,key==="state"?t(v):v);
      }
      if(k==="leads"&&r.assessment)part.append(checklist(r.assessment));
      if(r.sources?.length){
        const d=el("details");d.append(el("summary","",t("sources")));lazyEvidence(d,r);part.append(d);
      }
      return part;
    },15);
    grid.append(box);
  }
  const ranked=data.leads;
  const timeline=data.events.slice().reverse();
  column("leads",ranked,r=>get(r,"title"),["priority","state","reason","next","dependency"]);
  column("changes",data.changes,r=>join(shortDate(r.date),get(r,"text")));
  column("events",timeline,r=>join(get(leads.get(r.lead),"title"),t(r.outcome)),["result"]);
  column("needsReview",[...data.leads,...data.claims,...data.relations].filter(r=>r.review_needed),
    r=>get(r,"title")||get(r,"text")||join(name(r.a),t(r.kind),name(r.b)));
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
      const border=svg("polygon",{points:c.boundary.map(project).join(" "),stroke:"var(--accent)",fill:"var(--tint)","fill-opacity":.3,"stroke-width":.55});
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
function emblem(){
  const mark=svg("svg",{viewBox:"0 0 44 44","aria-hidden":"true"});
  for(const [d,color] of [
    ["M22 23C10 14 20 4 22 2C25 5 34 14 22 23Z","#f39651"],
    ["M18 27Q2 28 3 12Q19 13 18 27Z","#de6352"],
    ["M26 27Q42 28 41 12Q25 13 26 27Z","#799ecb"],
    ["M21 38Q7 40 5 30Q19 27 21 38Z","#669887"],
    ["M23 38Q37 40 39 30Q25 27 23 38Z","#9177b5"]
  ])mark.append(svg("path",{d,fill:color}));
  mark.append(svg("path",{d:"M22 41V22M22 33L13 22M22 33L31 22",fill:"none",stroke:"currentColor","stroke-width":2.4,"stroke-linecap":"round"}));
  return mark;
}
const symbols={
 news:"M12 3a9 9 0 1 0 0 18 9 9 0 1 0 0-18 M12 7v5l4 2",
 documents:"M3 4h18v16H3z M3 17l6-6 4 4 3-3 5 5 M17 8a1.4 1.4 0 11-2.8 0 1.4 1.4 0 012.8 0",
 tree:"M9 3h6v5H9z M12 8v5 M5 17v-4h14v4 M2 17h6v5H2z M16 17h6v5h-6z",
 people:"M15 21v-2a6 6 0 00-12 0v2 M13 7a4 4 0 11-8 0 4 4 0 018 0 M17 4a4 4 0 010 7 M18 14q4 1 4 7",
 sources:"M12 6Q7 3 2 5v14q5-2 10 1 5-3 10-1V5Q17 3 12 6v14",
 map:"M20 10q0 5-8 12Q4 15 4 10a8 8 0 1116 0 M15 10a3 3 0 11-6 0 3 3 0 016 0",
 research:"M17 10a7 7 0 11-14 0 7 7 0 0114 0M15 15l6 6",
 print:"M6 8V3h12v5 M6 17H3V9h18v8h-3 M6 14h12v7H6z M17 11.5h1",
 theme:"M20 15A9 9 0 019 4a9 9 0 1011 11Z"
};
function symbol(key){
  const icon=svg("svg",{viewBox:"0 0 24 24",width:18,height:18,fill:"none",stroke:"currentColor","stroke-width":1.8,"stroke-linecap":"round","stroke-linejoin":"round","aria-hidden":"true"});
  icon.append(svg("path",{d:symbols[key]}));return icon;
}
function go(to){
  if(page==="tree"&&captureTree&&to!=="tree"){
    savedTree=captureTree();
  }
  captureTree=null;
  selectCard=null;page=to;main.replaceChildren();header.replaceChildren();doc.title=t("archive");
  const brand=el("div","brand"),logo=emblem();
  const wordmark=el("div");wordmark.append(el("h1","",doc.title),el("div","eyebrow",t(publicView?"public":"private")));
  brand.append(logo,wordmark);
  const nav=el("nav"),tools=el("div","tools"),select=el("select");
  const views={tree:drawTree,people:drawPeople};
  if(sources.size)views.sources=drawSources;
  if(maps)views.map=atlas;
  if(!publicView)views.research=dashboard;
  if(!publicView&&media.size)views.documents=drawDocuments;
  if(news.length)views.news=drawNews;
  for(const key of Object.keys(views)){
    const b=button(t(key),()=>{
      if(key==="news")return showNews();
      if(key==="documents"){galleryPerson="";researchFiles=false}
      go(key);
    });b.prepend(symbol(key));
    if(key==="news")b.className="newsNav";
    if(key==="news"&&unseen)b.append(el("span","unreadPill",unseen));
    if(key===page)b.setAttribute("aria-current","true");nav.append(b);
  }
  select.setAttribute("aria-label",t("language"));
  codes.forEach((code,i)=>select.add(new Option(["English","Русский","עברית"][i],code,false,lang===code)));
  select.onchange=()=>{lang=select.value;root.lang=lang;root.dir=lang==="he"?"rtl":"ltr";go(page)};
  const theme=button("",()=>root.dataset.theme=root.dataset.theme==="dark"?"light":"dark","icon",t("theme"));
  const print=button("",choosePrint,"icon",t("printScope"));
  theme.append(symbol("theme"));print.append(symbol("print"));tools.append(select,theme,print);
  header.append(brand,nav,tools);views[page]();window.scrollTo(0,0);
}
function choosePrint(){
  const dialog=el("dialog","panel"),scope=el("select"),compact=el("input"),label=el("label");
  scope.setAttribute("aria-label",t("printScope"));
  for(const key of ["full","person","branch"]){
    scope.add(new Option(t(key),key,false,key===options.scope));
  }
  compact.type="checkbox";compact.checked=options.compact;
  label.append(compact," "+t("compact"));
  dialog.append(row(el("h3","grow",t("printScope")),button("×",()=>dialog.close(),"icon")),
    field(name(selected)||""),scope,label,button(t("printNow"),()=>{
      options.scope=scope.value;options.compact=compact.checked;
      dialog.close();window.print();
    }));
  dialog.addEventListener("close",()=>dialog.remove(),{once:true});
  doc.body.append(dialog);dialog.showModal();
}
const paper=doc.getElementById("paper");
window.addEventListener("beforeprint",()=>{
  paper.replaceChildren();
  references.clear();
  for(const p of printPeople())paper.append(profile(p,true));
  if(options.scope==="full")for(const id of sources.keys()){
    if(!references.has(id))references.set(id,"cite-"+(references.size+1));
  }
  if(references.size){
    const appendix=el("section","appendix");appendix.append(el("h2","",t("reference")));
    for(const [id,key] of references){
      const item=source(sources.get(id),true);item.id=key;appendix.append(item);
    }
    paper.append(appendix);
  }
  if(!people.size)paper.append(el("p","",doc.title));
});
window.addEventListener("afterprint",()=>paper.replaceChildren());
go("tree");
})();
