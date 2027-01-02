'use strict'
const $=id=>document.getElementById(id)
const esc=s=>String(s).replace(/[&<>"']/g,k=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[k]))
let lang=0, choice='all', current='sea', tab=0
const t=(...args)=>args[lang], L=x=>x[lang]
const kinds={
 seed:['#ffd58b','跨区干旱','Regional drought','Sequía regional'],
 river:['#86c9ff','长江洪水','Yangtze floods','Crecidas del Yangtsé'],
 dry:['#ffbd72','偏干','Drier','Más seco'],
 wet:['#89ddfa','偏湿','Wetter','Más húmedo'],
 hot:['#ff9684','偏热','Warmer','Más cálido'],
 ocean:['#c1aff5','海温','Ocean heat','Calor oceánico']}
const label=k=>kinds[k][lang+1], color=c=>kinds[c.kind][0], num=c=>String(book.cards.indexOf(c)+1).padStart(2,'0')
const unit=c=>['hot','ocean'].includes(c.kind)?'°C':'mm'
const zones=()=>[t('泰南','S. Thailand','Sur de Tailandia'),t('马来西亚','Malaysia','Malasia'),t('苏门答腊','Sumatra','Sumatra'),t('湄公河三角洲','Mekong Delta','Delta del Mekong')]
const ext=(url,title)=>'<a href="'+esc(url)+'" target="_blank" rel="noreferrer noopener">'+esc(title)+'</a>'
const future=u=>u.replace(/start=\d{4}&end=\d{4}/,'start=2027&end=2027')
const refs=c=>c.refs.map(k=>{const [n,d,u]=book.sources[k];return ext(u,n+' '+d)}).join(' · ')
const cards=()=>book.cards.filter(c=>choice==='all'||choice===c.kind)
const card=()=>book.cards.find(c=>c.id===current)
const period=c=>c.start.slice(5)+' – '+c.end.slice(5)
const when=c=>c.next.slice(5)
const log=[],stories=[],drafts={}
let noticeTimer
function toast(s){$('notice').textContent=s;$('notice').style.display='block';clearTimeout(noticeTimer);noticeTimer=setTimeout(()=>$('notice').style.display='none',4600)}
function download(file,data){
 const url=URL.createObjectURL(new Blob([JSON.stringify(data,null,2)],{type:'application/json'}))
 const a=document.createElement('a');a.download=file;a.href=url;a.click();setTimeout(()=>URL.revokeObjectURL(url),4000)
}
function rule(c){
 if(c.kind==='seed')return t('至少两片产区新增同步干旱 · 40%–60%','New drought across ≥2 zones · 40–60%','Nueva sequía en ≥2 zonas · 40–60 %')
 if(c.kind==='river')return t('至少一次长江干流编号洪水 · 60%–80%','≥1 numbered main-stem flood · 60–80%','≥1 crecida numerada del cauce principal · 60–80 %')
 if(c.kind==='ocean')return t('1–3 月传统 ONI','Jan–Mar standard ONI','ONI clásico de enero a marzo')+' ≥ +2.00 °C'
 return (c.kind==='hot'?t('季均温','Seasonal mean','Media térmica'):t('季雨量','Seasonal rain','Lluvia trimestral'))+(c.kind==='dry'?' ≤ ':' ≥ ')+c.limit.toFixed(2)+' '+unit(c)
}
function how(c){
 if(c.kind==='seed')return t('前季未达标。本季同时满足雨量≤常年70%及≤同期第20百分位。各区三点平均累计雨量上限','Previous quarter below event count. Caps on mean three-point precipitation totals','Sin evento el trimestre previo. Límites del promedio de tres puntos por zona')+' · '+zones().map((x,i)=>x+' ≤ '+c.limits[i].toFixed(2)).join(' / ')+' mm '+t('（约值）','(rounded)','(redondeado)')
 if(c.kind==='river')return t('另看流域性大洪水 10%–25%。按水利部或长江委认定。支流单独编号不计，单站超警不足以认定大洪水。','Basin-wide major flood 10–25%, assessed separately by MWR or CWRC. Tributary numbers and a single gauge crossing are insufficient.','Gran crecida de la cuenca 10–25 %, por separado según el MWR o la CWRC. No bastan afluentes numerados ni una estación en alerta.')
 if(c.kind==='ocean')return t('项目检验 NOAA 传统 ONI。WMO 预计 Niño 3.4 季均距平约 +3.3°C，基准不同。','Project test using traditional NOAA ONI. WMO projects about +3.3°C for Niño 3.4 with a different baseline.','Prueba del ONI tradicional de NOAA. La OMM prevé unos +3,3 °C en Niño 3.4 con otra referencia.')
 return '1991–2020 · '+t('均值','Mean','Media')+' '+c.avg.toFixed(2)+' '+unit(c)+' · '+(c.kind==='dry'?t('下三分位','Lower tercile','Tercil inferior'):t('上三分位','Upper tercile','Tercil superior'))+' · '+Math.abs(c.xy[0])+'°'+(c.xy[0]<0?'W':'E')+' '+Math.abs(c.xy[1])+'°'+(c.xy[1]<0?'S':'N')
}
const next=()=>t('下一检查日','Next check','Próxima revisión')
const caption=()=>t('季节信号用于筛查。只有当地水文、农业或应急证据才能确认实际灾情。','Seasonal signals guide screening. Check local water, agriculture and emergency reports for impacts.','Las señales estacionales orientan el seguimiento. El impacto se contrasta con informes locales.')
const overview=()=>t('1–3 月优先关注亚马孙、南部非洲和东南亚的少雨，以及美国东南部和南美东部的强降水风险。4–6 月复查东澳，夏季核验长江洪水。','Jan–Mar priorities include rainfall deficits in the Amazon, southern Africa and Southeast Asia, and heavy rain potential in the southeastern US and eastern South America. Revisit eastern Australia in Apr–Jun and the Yangtze in Jun–Aug.','De enero a marzo destacan el déficit de lluvia en la Amazonía, África austral y el Sudeste Asiático, y las lluvias en el sureste de EE. UU. y el este de Sudamérica. Revisar el este de Australia en abril–junio y el Yangtsé en junio–agosto.')
const dataNote=()=>t('月雨量用 PRECTOTCORR 乘各月天数后相加。T2M 按天数加权。14 个陆地样点以 1991–2020 同季第 1 或第 2 三分位数为界，线性插值，按显示的两位小数判定。每个点只代表该格点。','Multiply NASA PRECTOTCORR by days per month and sum. Weight T2M by days. The 14 land tests use 1991–2020 seasonal terciles, linearly interpolated and rounded to two decimals. Each point represents only its grid cell.','Sumar PRECTOTCORR multiplicado por días de cada mes. Ponderar T2M por días. Las 14 pruebas terrestres usan terciles estacionales de 1991–2020 interpolados y redondeados a dos decimales. Cada punto representa solo su celda.')
const issue=()=>t('2027 年全球气候风险','Global climate risks · 2027','Riesgos climáticos globales · 2027')
function head(){
 document.documentElement.lang=['zh-CN','en','es'][lang];document.title='ENSO Action Commons · '+issue()
 $('top').innerHTML='<div class="tools"><div><span class="label">'+t('区域预测试点','Regional forecast pilot','Piloto de previsiones')+'　 /　2027-01-02</span><h1>'+issue()+'</h1></div><div class="row"><button id="pdf">'+t('打印全表','Print outlook','Imprimir')+'</button><button id="load">'+t('导入记录','Import checks','Importar revisiones')+'</button><input type="file" accept=".json" id="records" hidden><button id="export">'+t('导出复核记录','Export checks','Exportar revisiones')+' · '+log.length+'</button></div></div><p class="intro">'+overview()+'</p>'
 $('load').onclick=()=>$('records').click()
 $('records').onchange=async e=>{
  const file=e.target.files[0];if(!file)return
  try{
   if(file.size>4000000)throw Error()
   const data=JSON.parse(await file.text())
   if(data.version!==book.version||!Array.isArray(data.checks))throw Error()
   const pending=[]
   for(const a of data.checks){
    const c=book.cards.find(c=>c.id===a.id)
    const u=new URL(a.url)
    if(!c||a.version!==book.version||!['check','final'].includes(a.stage)||!['https:','http:'].includes(u.protocol)||u.username||u.password||typeof a.note!=='string'||!a.note.trim()||![a.to,a.published].every(x=>typeof x==='string'&&/^\d{4}-\d{2}-\d{2}$/.test(x)&&new Date(x).toISOString().slice(0,10)===x)||a.to<'2026-12-01'||a.published>now()||a.to>a.published||judge(c,a)!==a.result)throw Error()
    if(![...log,...pending].some(x=>JSON.stringify(x)===JSON.stringify(a)))pending.push(a)
   }
   keep();log.push(...pending);head();detail();toast(t('新增记录 ','New checks ','Nuevos registros ')+pending.length)
  }catch{toast(t('导入失败，请使用同版本导出的有效记录。','Use a valid review file from this edition.','Usar un archivo válido de esta edición.'))}
 }
 $('pdf').onclick=()=>{printView();window.print()}
 $('export').onclick=()=>download('Outlook-'+book.version+'.json',{version:book.version,forecasts:book.cards,checks:log,sources:book.sources})
 $('terms').innerHTML='<details><summary>'+t('验证方法、范围和来源','Verification, coverage and sources','Verificación, alcance y fuentes')+'</summary><p>'+caption()+' '+dataNote()+'</p><p>'+t('两个种子题沿用首版项目判断区间，未经长期校准。其余均为依据机构季报提出的项目方向预测。未覆盖地区风险未知。天气预警以当地部门为准。','The two seed cases retain uncalibrated project ranges. Other tests are directional project forecasts derived from seasonal outlooks. Unlisted areas are unassessed. Follow local warnings.','Los dos casos iniciales mantienen rangos del proyecto sin calibración. Los demás son previsiones de dirección basadas en boletines estacionales. Las zonas ausentes no se han evaluado. Consultar las alertas locales.')+'</p><p>'+Object.values(book.sources).map(([n,d,u])=>ext(u,n+' '+d)).join(' ')+'</p>'+t('NASA POWER 和 NOAA 资料查阅于 2027-01-02。动态页面可能更新，IRI 仅标月份。','NASA POWER and NOAA accessed 2027-01-02. Live pages may change. IRI gives the month only.','NASA POWER y NOAA consultados el 02-01-2027. Las páginas pueden cambiar. IRI indica solo el mes.')+'</details>'
 $('foot').innerHTML=t('离线试点 · 仅当前页面内存，关闭或刷新后清空。复核记录与经验分别导出，不会自动上传。','Offline pilot · Entries live in this page until refresh or close. Export reviews and stories separately. No automatic upload.','Piloto sin conexión · Los datos se borran al cerrar o recargar. Exportar revisiones y relatos por separado. Sin envío automático.')+'<br>ENSO Action Commons　/　'+ext('https://www.naturalearthdata.com/downloads/110m-physical-vectors/110m-land/','Natural Earth · 1:110m')+'　/　'+book.version
}
function atlas(){
 $('filters').innerHTML=['all',...Object.keys(kinds)].map(k=>'<button data-kind="'+k+'" aria-pressed="'+(k===choice)+'" class="'+(k===choice?'on':'')+'">'+(k==='all'?t('全部','All','Todo'):label(k))+' '+book.cards.filter(c=>c.kind===k||k==='all').length+'</button>').join('')
 $('maptitle').innerHTML='<b>'+t('全球观察点','Watch points','Puntos de observación')+'　'+cards().length+' / '+book.cards.length+'</b><small>'+t('选择编号查看鉴别点','Select a number to inspect','Selecciona un número')+'</small>'
 $('pins').innerHTML=cards().map(c=>{
  const [x,y]=c.xy,active=c.id===current
  return '<g data-id="'+c.id+'" tabindex="0" role="button" aria-label="'+esc(L(c.name))+'" transform="translate('+((x+180)*3)+' '+((84-y)*3)+')"><title>'+esc(L(c.name))+'</title><circle class="ring" fill="'+color(c)+'" fill-opacity=".2" r="23" stroke="'+(active?'white':'transparent')+'" stroke-width="3"/><circle r="16" fill="'+color(c)+'"/><text y="6">'+num(c)+'</text></g>'
 }).join('')
 $('legend').innerHTML=Object.keys(kinds).map(k=>'<span><i class="dot" style="background:'+kinds[k][0]+'"></i>'+label(k)+'</span>').join('')
 $('list').innerHTML=cards().map(c=>'<button data-id="'+c.id+'" class="item '+(c.id===current?'selected':'')+'"><span class="num" style="background:'+color(c)+'">'+num(c)+'</span><span>'+esc(L(c.name))+'<br><small>'+label(c.kind)+'　·　'+next()+' '+when(c)+'</small></span></button>').join('')
}
function forecast(c){
 const blocks=[t('成因假设','Mechanism','Mecanismo'),c.next+'　'+next(),t('什么会改变判断','What would change the assessment','Qué cambiaría el diagnóstico')]
 return [c.why,c.check,c.reverse].map((line,i)=>'<div class="block '+['','check','back'][i]+'"><h3>'+blocks[i]+'</h3><p>'+esc(L(line))+'</p></div>').join('')+'<p class="note">'+caption()+'</p><button class="primary" data-tab="1">'+t('提供数据与复核 →','Add evidence →','Aportar datos →')+'</button>'
}
const langName=()=>['中文','English','Español','Português','Bahasa Indonesia','ไทย','Tiếng Việt','日本語','Français','Kiswahili','हिन्दी','العربية',t('其他','Other','Otro')]
function field(name,title,kind='text',extra=''){
 return '<label>'+title+(kind==='area'?'<textarea name="'+name+'" maxlength="1500" '+extra+'></textarea>':'<input name="'+name+'" type="'+kind+'" '+extra+'>')+'</label>'
}
function select(name,title,opts){
 return '<label>'+title+'<select name="'+name+'" required>'+opts.map(([val,n])=>'<option value="'+esc(val)+'">'+esc(n)+'</option>').join('')+'</select></label>'
}
function detail(){
 const c=card(),items=log.filter(l=>l.id===current)
 $('detail').innerHTML='<div class="row"><span class="type" style="background:'+color(c)+'">'+num(c)+'　'+label(c.kind)+'</span><small>2027　'+period(c)+'</small></div><h2>'+esc(L(c.name))+'</h2><div class="rulebox"><span class="label">'+t('提前写下的判据','Predefined test','Criterio previo')+'</span><b>'+rule(c)+'</b><div class="muted">'+how(c)+'</div></div><div class="tabs">'+[t('预测依据','Forecast','Previsión'),t('数据验证','Verify','Verificar')+' '+items.length,t('亲历分享','Experiences','Relatos')].map((txt,i)=>'<button class="'+(tab===i?'active':'')+'" data-tab="'+i+'">'+txt+'</button>').join('')+'</div><div id="work"></div><details open><summary>'+t('预报与验证数据','Sources and data','Fuentes y datos')+'</summary><div class="links">'+refs(c)+'<br>'+c.urls.map((u,i)=>ext(u,c.kind==='seed'?zones()[Math.floor(i/3)]+' '+(i%3+1):c.kind==='river'?['MWR','CWRC'][i]:c.kind==='ocean'?'NOAA ONI':'NASA POWER · 1991–2026')+(u.includes('power.larc.nasa.gov')?' '+ext(future(u),'2027'):'')).join(' · ')+'</div><p class="note">'+t('采集于 2027-01-02，动态资料可更新。','Accessed 2027-01-02. Rolling sources may update.','Consulta del 02-01-2027. Fuentes dinámicas.')+'</p></details>'
 if(tab===0)$('work').innerHTML=forecast(c)
 if(tab===1)review(c,items)
 if(tab===2)story(c)
 restore()
}
const now=()=>{const d=new Date();return [d.getFullYear(),String(d.getMonth()+1).padStart(2,'0'),String(d.getDate()).padStart(2,'0')].join('-')}
function judge(c,a){
 if(a.stage==='check')return 'checkpoint'
 if(a.to!==c.end || a.published<c.end || a.published>now() || now()<=c.end)throw Error(t('需等观测期结束，数据覆盖至最后一天。','Wait for full coverage through the end date.','Esperar hasta tener datos del periodo completo.'))
 if(c.kind==='river'){
  if(!['yes','no','unknown'].includes(a.numbered)||!['yes','no','unknown'].includes(a.major))throw Error('MWR / CWRC')
  return 'hydro'
 }
 const vals=(c.kind==='seed'?[a.v0,a.v1,a.v2,a.v3]:[a.v0]).map(x=>x==null||!String(x).trim()?NaN:Number(x))
 if(vals.some(v=>!Number.isFinite(v)||(unit(c)==='mm'?v<0:v< -90||v>65)))throw Error(t('数据不完整或超范围','Missing or invalid data','Datos incompletos o inválidos'))
 const hit=c.kind==='seed'?vals.filter((v,i)=>v<=c.limits[i]).length>=2:c.kind==='dry'?vals[0]<=c.limit:vals[0]>=c.limit
 return hit?'hit':'miss'
}
function review(c,items){
 const stamp=t('过程检查','Checkpoint','Revisión parcial')
 $('work').innerHTML='<p class="note">'+t('补充公开数据与原始链接。过程观察不会改写首版。期末检验只比较目标变量，来源仍需人工复核。','Add public observations and a source. Checks preserve the initial forecast. Final tests compare the target only. Sources require manual review.','Añadir datos públicos y la fuente. Se conserva el pronóstico original. La prueba final solo compara la variable elegida. Revisar la fuente manualmente.')+'</p><form id="verify">'+select('stage',t('记录类型','Type','Tipo'),[['check',stamp],['final',t('期末核验','End-of-period check','Verificación final')]])+
 field('to',t('观测截至','Observation through','Datos hasta'),'date','required min="2026-12-01" max="'+now()+'"')+field('published',t('数据发布日期','Data published','Publicación de los datos'),'date','required max="'+now()+'"')+field('url',t('公开来源链接','Public source URL','Enlace público'),'url','required placeholder="https://" maxlength="500"')+'<div id="inputs"></div>'+field('note',t('实况、单位和局限','Observation, units and caveats','Observación, unidad y límites'),'area','required')+
 '<button class="primary">'+t('添加复核记录','Add check','Añadir revisión')+'</button><span class="alert" role="alert"></span></form><div id="log"></div>'
 const f=$('verify')
 function stage(){
  const yn=[['unknown',t('待核','Unknown','Pendiente')],['yes',t('官方确认','Confirmed','Confirmado')],['no',t('官方明确未发生','Confirmed absent','Ausencia confirmada')]]
  $('inputs').innerHTML=f.elements.stage.value==='check'?'':c.kind==='river'?select('numbered',t('有干流编号','Numbered flood','Crecida numerada'),yn)+select('major',t('流域性大洪水','Basin-wide major flood','Gran crecida de cuenca'),yn):
   (c.kind==='seed'?zones().map((n,i)=>n+' ≤ '+c.limits[i]):[rule(c)]).map((s,i)=>field('v'+i,s+' · '+unit(c),'number','required step="any"')).join('')+'<p class="note">'+(c.kind==='ocean'?'NOAA ONI · JFM 2027':dataNote())+'</p>'
 }
 f.elements.stage.onchange=stage;stage()
 f.onsubmit=e=>{
  e.preventDefault()
  const a=Object.fromEntries(new FormData(f))
  try{
   const u=new URL(a.url)
   if(!['https:','http:'].includes(u.protocol)||u.username||u.password||a.published<a.to||a.published>now()||!a.note.trim())throw Error(t('检查来源、日期和实况','Check source, dates and observation','Revisar fuente, fechas y datos'))
   const result=judge(c,a)
   log.push({...a,id:c.id,version:book.version,saved:new Date().toISOString(),result})
   delete drafts[current+':1'];head();detail()
   toast(t('记录已添加。关闭前请导出。','Check added. Export before closing.','Revisión añadida. Exportar antes de cerrar.'))
  }catch(err){f.querySelector('.alert').textContent=err.message}
 }
 const status={checkpoint:stamp,hit:t('达到判据','Met','Se cumple'),miss:t('未达到判据','Not met','No se cumple'),hydro:t('水文记录','Hydrology','Hidrología')}
 $('log').innerHTML=[...items].reverse().map(a=>'<div class="entry">'+ext(a.url,a.to)+' · <b>'+status[a.result]+'</b><br>'+esc(a.result==='hydro'?t('编号 / 大洪水','Numbered / major','Numerada / gran crecida')+' · '+a.numbered+' / '+a.major:a.result==='checkpoint'?'':[a.v0,a.v1,a.v2,a.v3].filter(v=>v!=null).join(' / ')+' '+unit(c))+'<br>'+esc(a.note)+'</div>').join('')
}
const storyFields=()=>[['when',t('大致时间和地区','Approximate time and region','Fecha aproximada y región')],['signals',t('最先注意到的信号','First signal you noticed','Primera señal observada')],['actions',t('做了什么，提前多久','What you did and how early','Qué hiciste y con qué anticipación')],['worked',t('哪些有用，哪些没用','What worked and what failed','Qué funcionó y qué falló')],['limits',t('适用条件和局限','Where it applies and limits','Condiciones y límites')]]
const warn=()=>t('只写本人经历，隐去姓名、联系方式与精确位置。文件需自行保管，分享后的副本无法远程收回。','Firsthand accounts only. Omit names, contact details and exact locations. Keep files safe. Shared copies cannot be recalled.','Solo experiencias propias. Omitir nombres, contactos y ubicaciones exactas. Proteger los archivos. Las copias compartidas no pueden retirarse a distancia.')
function story(c){
 const l=langName().map((x,i)=>[String(i),x])
 $('work').innerHTML='<b>'+t('遇到过类似情况吗？','Experienced something similar?','¿Viviste algo parecido?')+'</b><p class="note">'+warn()+'</p><form id="story">'+
 select('language',t('原文语言','Original language','Idioma original'),l)+storyFields().map(([k,s],i)=>field(k,s,i?'area':'text','required')).join('')+field('translation',t('可选 · 译文及语言','Optional · Translation and language','Opcional · Traducción e idioma'),'area')+
 '<label><input type="checkbox" name="own" required> '+t('本人撰写并已去标识，确认导出匿名副本。','I wrote and anonymized this account and agree to export it.','Soy autor del relato, lo he anonimizado y acepto exportarlo.')+'</label><label><input type="checkbox" name="allow"> '+t('我同意导出所填译文。','Include my translation in the export.','Incluir mi traducción al exportar.')+'</label><button class="primary">'+t('导出匿名经验文件','Export anonymous story','Exportar relato anónimo')+'</button><span class="alert" role="alert"></span></form><hr style="border:0;border-top:1px solid #dce5df;margin:20px 0">'+
 '<label>'+t('打开此事件的经验文件','Open a story for this event','Abrir un relato para este evento')+'<input id="storyFile" type="file" accept=".json" style="display:block;width:100%;margin-top:6px"></label><p class="note">'+t('仅供本地阅读，不自动发布，不参与预测计分。','For local reading only. No publication or forecast scoring.','Solo lectura local. Sin publicación ni puntuación.')+'</p><div id="stories"></div>'
 const f=$('story');f.elements.language.value=String(lang)
 f.onsubmit=e=>{
  e.preventDefault()
  const a=Object.fromEntries(new FormData(f))
  if(storyFields().some(([key])=>!a[key].trim())||(a.translation.trim()&&!a.allow)){f.querySelector('.alert').textContent=t('请补齐原文，勾选译文导出许可或清空译文。','Complete the original and allow or remove the translation.','Completar el original y autorizar o retirar la traducción.');return}
  const record={format:'enso-experience-1',id:c.id,edition:book.version,language:l[Number(a.language)][1],original:Object.fromEntries(storyFields().map(([key])=>[key,a[key]])),translation:a.allow?a.translation:'',rights:{anonymous:true,includeTranslation:!!a.allow,public:false,agent:false,redistribution:false}}
  download('experience-'+c.id+'.json',record);f.querySelector('.alert').textContent=''
 }
 const paint=()=>{$('stories').innerHTML=stories.filter(o=>o.id===current).map(o=>'<div class="entry"><b>'+esc(o.language)+'</b><br>'+storyFields().map(([key,n])=>'<br><b>'+n+'</b><br>'+esc(o.original[key])).join('')+(o.translation?'<br><br>'+esc(o.translation):'')+'</div>').join('')}
 paint()
 $('storyFile').onchange=async e=>{
  const file=e.target.files[0];if(!file)return
  try{
   if(file.size>70000)throw Error()
   const o=JSON.parse(await file.text())
   if(o.format!=='enso-experience-1'||o.id!==c.id||o.rights?.anonymous!==true||typeof o.language!=='string'||typeof o.translation!=='string'||(o.translation&&o.rights.includeTranslation!==true)||storyFields().some(([k])=>typeof o.original?.[k]!=='string'||!o.original[k].trim()))throw Error()
   stories.push(o);if(current===c.id&&tab===2)paint()
  }catch{toast(t('文件不匹配此事件或格式有误。','Wrong event or invalid file.','Evento o archivo no válido.'))}
 }
}
function keep(){
 const f=$('verify')||$('story')
 if(f)drafts[current+':'+tab]=Object.fromEntries(new FormData(f))
}
function restore(){
 const f=$('verify')||$('story'),data=drafts[current+':'+tab]
 if(!f||!data)return
 if(f.id==='verify'){f.elements.stage.value=data.stage;f.elements.stage.onchange()}
 for(const [k,v] of Object.entries(data)){
  const el=f.elements[k];if(el&&el.type!=='checkbox')el.value=v
 }
}
function act(e){
 const el=e.target.closest('[data-kind],[data-id],[data-tab]');if(!el)return
 keep()
 if(el.dataset.kind){choice=el.dataset.kind;current=cards()[0].id;tab=0}
 if(el.dataset.id){current=el.dataset.id;tab=0}
 if(el.dataset.tab!==undefined)tab=Number(el.dataset.tab)
 atlas();detail()
 if(el.dataset.id){$('detail').focus({preventScroll:true});if(innerWidth<=940||$('detail').getBoundingClientRect().top<0)$('detail').scrollIntoView({block:'start'})}
}
document.querySelector('.frame').addEventListener('click',act)
$('pins').addEventListener('keydown',e=>{if(['Enter',' '].includes(e.key)){e.preventDefault();act(e)}})
$('lang').onchange=e=>{keep();lang=Number(e.target.value);head();atlas();detail()}
function printView(){
 const old=choice, selected=current;choice='all';current='';atlas()
 const map=$('geo').outerHTML.replaceAll(/ id="[^"]+"/g,'').replaceAll(/ data-id="[^"]+"/g,'')
 choice=old;current=selected;atlas()
 const blocks=[book.cards.slice(0,2),book.cards.slice(2,8),book.cards.slice(8,13),book.cards.slice(13)]
 const titles=[issue(),t('偏干 · 从水分到供给','Dry outlook · Water and supply','Déficit de lluvia y suministro'),t('偏湿 · 从降水到洪涝','Wet outlook · Rain and flooding','Lluvia e inundación'),t('偏热、海温与跨季观察','Heat, oceans and seasonal shifts','Calor, océanos y cambio estacional')]
 const idx=t('检查','Check','Revisar'),undo=t('反证','Reversal','Señal contraria')
 $('print').innerHTML=blocks.map((group,i)=>'<section class="paper"><div class="row stamp"><b>ENSO Action Commons　/　'+t('全球预测试点','Global pilot','Piloto global')+'</b><span>'+book.issued+'</span></div><h1>'+titles[i]+'</h1>'+(i===0?'<p>'+overview()+'</p>'+map+'<p class="notes">'+caption()+' '+t('编号对应下列各项。概率来自首版项目判断，未做长期校准。','Numbers match the entries below. The project ranges are uncalibrated.','Los números corresponden a las fichas. Rangos del proyecto sin calibración.')+'</p>':'')+
 group.map(c=>'<div class="case"><div class="num" style="background:'+color(c)+'">'+num(c)+'</div><div style="flex:1"><div class="row"><span class="cname">'+esc(L(c.name))+'</span><span class="tag">'+period(c)+'　·　'+rule(c)+'</span></div><p class="notes">'+how(c)+'</p><p>'+esc(L(c.why))+'</p><p><b>'+idx+' '+when(c)+'</b>　'+esc(L(c.check))+'　<b>'+undo+'</b>　'+esc(L(c.reverse))+'</p><div class="notes">'+refs(c)+'　'+ext(c.urls[0],c.kind==='ocean'?'NOAA ONI':c.kind==='river'?'MWR':'NASA POWER')+'</div></div></div>').join('')+(i===0&&lang===0?'<div class="brief"><h3>怎么看这张图</h3><p>两道种子题保留项目判断区间。其余 15 项预测只判断气候信号的方向，分别核验干湿、温度和海温。未标注地区尚未评估。每一项都列出了可能推翻判断的证据。</p><p>1 月 14 日先查太平洋状态，1 月底查产区水分和河流水位。网页中可按同一编号提供公开数据，或导出本人撰写的匿名经验和授权译文。</p></div>':'')+(i===3?'<div class="brief"><h3>'+t('怎样验证','Verification','Verificación')+'</h3><p>'+dataNote()+'</p><p>'+t('两道种子题按各自独立规则验证，保留原始时间窗。到期无官方材料先记待核。原语言经验与译文由投稿人本人确认，不计入机构观测。','The seed cases have distinct criteria. Preserve time windows and leave missing results pending. Authors control originals and translations. Accounts do not count as measurements.','Los casos iniciales tienen criterios propios. Conservar los periodos y dejar pendientes los resultados sin datos. Los autores controlan relatos y traducciones. No equivalen a mediciones.')+'</p><p class="notes">'+t('NASA POWER、NOAA 及其他动态资料查阅于 2027-01-02。IRI 仅标月份。底图采用 Natural Earth。','NASA POWER, NOAA and rolling sources accessed 2027-01-02. IRI gives the month only. Natural Earth map.','NASA POWER, NOAA y fuentes dinámicas consultadas el 02-01-2027. IRI solo indica el mes. Mapa de Natural Earth.')+'</p></div>':'')+
 '<div class="end row"><span>'+t('仅作风险观察，预警以当地主管部门为准','Risk monitoring only. Follow official local alerts.','Solo seguimiento. Consultar las alertas oficiales locales.')+'</span><b>0'+(i+1)+' / 04</b></div></section>').join('')
}
window.addEventListener('beforeprint',printView)
head();atlas();detail()
