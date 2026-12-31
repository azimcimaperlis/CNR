# Builds questions/index.html: where CNR's report, calculations, drawings and price list do not agree.
# build() is also used by bq-page.py for the price list check.
# Styles and the locked report pane are taken from the Land issue page, so all pages stay alike.
import json,os,re,html,sys
L=open(sys.argv[1] if len(sys.argv)>1 else 'land.html',encoding='utf-8').read()
R=lambda p:[p,f'Report p. {p}'];C=lambda p:[p,f'Calculation p. {p}'];D=lambda n:[96+n,f'Drawing {n:02d}'];B=lambda p:[p,f'Price list p. {p}']
# topic, [first statement, pages], [second statement, pages], why it matters. * = measured or worked out for this page
G=[("a","Answer before approval","These decide whether the system works.",[
("Depth of the 600 mm drain",["The calculation uses 2.32 m.",[C(84)]],["The drawing allows at most 1.8 m. The price list has 0.6 m.",[D(14),B(180)]],"A drain built to the price list could overflow."),
("Size of pond 2",["10 m × 6 m, 90 m³.",[R(16),D(8)]],["The calculation uses 30 m × 8 m, 600 m³. The summary says 480 m³. The need is 229 m³ to hold the storm and 348 m³ to settle the dust.",[C(87),R(26),C(90)]],"90 m³ is not enough."),
("Depth of pond 1",["3.75 m on average, 2,428 m³.",[R(16)]],["The calculation uses 2.5 m, 1,619 m³. On the drawing it is 1.9 m from the floor to the weir.*",[C(78),D(13)]],"The real capacity is not clear."),
("Surface area of pond 1",["Needed: 1,204 m² and 215 m long.",[C(78)]],["Provided: 647.5 m² and 185 m long.",[C(78)]],"Fine dust may leave before it settles."),
("Water from the main store",["Arrows send it to pond 1.",[D(5),D(7)]],["The calculation counts only areas A and C.",[C(83),[50,"Area map p. 50"]]],"More water reaches the pond than it is sized for."),
("Capacity check at Gate A",["Water from pond 1 leaves through Gate A.",[D(5),D(8)]],["The check leaves out the coal areas A and C.",[C(68)]],"The real flow at Gate A is higher."),
("West box culvert",["The drain on the coal feeding side is at 15.73 m.",[D(7)]],["The cut-off drain it joins is at about 15.96 m.*",[D(7)]],"Water would have to run uphill."),
("East sump",["The drain from the main store is at 14.44 m.",[D(5)]],["The new sump is at 14.98 m.",[D(7)]],"Water would have to run uphill."),
("Drain at the coal mill",["The calculation uses a 600 mm drain, 250 m long.",[C(92),C(93)]],["The drawing shows only an existing 0.45 m drain, to be desludged.",[D(8)]],"It is not clear whether a new drain is needed."),
]),("b","Settle before building or paying","These change the price, or what the contractor builds.",[
("Length of the 600 mm drain",["2,141 m.",[B(180)]],["The drawings measure about 1,810 m.*",[D(5),D(9),D(10)]],"The difference is about RM83,000.*"),
("Location of pond 2",["At Gate A.",[R(16)]],["Beside the weighbridge.",[D(8)]],"The two places are about 85 to 125 m apart.*"),
("Size of the box culvert",["900 mm on the plans.",[D(7),D(9)]],["The detail lists 600 and 1200 mm. The price list has 1500 × 900 mm.",[D(14),B(180)]],"The price may not match what is built."),
("Coal feeding sump",["The outlet towards the workshop is closed.",[D(5),D(8)]],["The old route is still open.",[D(10)]],"The contractor needs to know which sheet is right."),
("Drain levels at pond 1",["West end 15.66 m, south-east end 14.52 m.",[D(7),D(9)]],["West end 15.00 m, south-east end 15.09 m.",[D(13),D(12)]],"The contractor needs one level to build to."),
("Slope of the cut-off drain",["1:500 to 1:800.",[R(17)]],["1:300.",[D(7),D(14)]],"A flatter drain silts up faster."),
("Bypass pipe of pond 1",["300 mm.",[D(9)]],["200 mm.",[D(13)]],"The pond would empty at a different rate."),
("Drain beside the lorry road",["750 mm.",[D(7)]],["600 mm and 300 mm.",[D(9)]],"The size is not clear."),
("Number of baffle walls",["Five units, but placed as two left and two right.",[R(17),R(18)]],["Seven walls in each of four channels.",[D(11),D(12)]],"Quantity and price follow this number."),
("Concrete road",["Grade G35 or G40. At least 150 mm thick.",[R(26),D(11)]],["Grade G30. 200 mm thick.",[R(27),B(183),D(14)]],"Strength and cost change."),
]),("c","Land figures and likely typing errors","Easy to correct, but they should match.",[
("Floor level of pond 1",["4.15 m.",[R(16)]],["14.50 m.",[D(9),D(13)]],"Probably a typing error. The ground there is 17 to 19 m."),
("Land areas E3 and E4",["5,520 m² each.",[R(29),D(17)]],["1,330 m² and 4,190 m², which add up to 5,520 m².",[D(17)]],"One area may be counted twice."),
("Number of encroachment places",["Three.",[R(3)]],["Four.",[R(29),D(17)]],"The report should give one number."),
("Septic tank",["5 PE (people served).",[R(18)]],["6 PE.",[D(15)]],"A small difference in size."),
("Highest point",["19.429 m.",[R(14)]],["19.469 m.",[D(3)]],"Probably a typing error."),
])]
e=lambda t:html.escape(t,quote=False)
def build(G,OUT,title,cls,c0,cols,short,right,note,summary=''):
 n=0;rows='';refs={}
 def cell(k,lab,c):
     b=''.join(f'<button type="button" class="pg" data-q="{k}" data-p="{p}" title="Open the CNR report at PDF page {p}">{e(l)}</button>' for p,l in c[1])
     return f'<td data-l="{lab}"><p>{e(c[0])}</p><div class="pgs">{b}</div></td>'
 cnt={}
 for g,t,s,Q in G:
     cnt[g]=len(Q);a=n+1
     rows+=f'<tbody data-g="{g}" class="g-{g}"><tr class="gh"><th colspan="5" scope="colgroup"><b>{t}</b><span>{s}</span></th></tr>'
     for topic,x,y,w in Q:
         n+=1;k=f'q{n}';pg=[]
         for p in x[1]+y[1]:
             if p not in pg: pg.append(p)
         refs[k]=pg
         rows+=f'<tr id="{k}"><td class="no">{n}</td><th scope="row">{e(topic)}</th>{cell(k,cols[0],x)}{cell(k,cols[1],y)}<td data-l="{cols[2]}"><p>{e(w)}</p></td></tr>'
     rows+='</tbody>'
 head=L[L.index('<link'):L.index('</style>')]
 nav=re.search(r'<nav class="nav1".*?</nav>',L,re.S).group(0).replace(' aria-current="page"','').replace(f'class="{cls}"',f'class="{cls}" aria-current="page"')
 rep=L[L.index('<!--REP-->'):L.index('<!--/REP-->')+11]
 rep=re.sub(r'\nREP\.current=.*',lambda m:f'\nObject.assign(REFS,{json.dumps(refs,ensure_ascii=False)});REP.current=()=>window.Qcur||null;',rep)
 rep=rep.replace('Click any item on the drawing to jump to its page.','Click any page button in the table to jump to it.').replace('beside the drawing"','beside the table"')
 css='''
.grid.q{grid-template-columns:minmax(0,1fr)!important}.stage.tb{cursor:auto;touch-action:auto;user-select:text;-webkit-user-select:text;background:var(--surface);display:flex;flex-direction:column}
.bar{display:flex;flex-wrap:wrap;gap:6px;align-items:center;padding:8px 10px;border-bottom:1px solid var(--line)}.bar .r{margin-left:auto;font-size:13px;color:var(--muted)}
.sc{flex:1;min-height:0;overflow:auto;position:relative}table{border-collapse:separate;border-spacing:0;width:100%;font-size:14px;line-height:1.4}
col.c0{width:46px}col.c1{width:17%}col.c2{width:26%}col.c3{width:33%}
thead th{position:sticky;top:0;z-index:2;background:var(--ink);color:var(--surface);text-align:left;font:600 13px/1.3 var(--fb);padding:8px 12px}
td,tbody th{padding:9px 12px;vertical-align:top;text-align:left;border-bottom:1px solid var(--line);font-weight:400}tbody th[scope=row]{font-weight:600}td p{margin:0}.no{font:500 14px/1.4 var(--fm);text-align:right;color:var(--muted)}
.gh th{background:var(--bg);padding:9px 12px;border-left:5px solid var(--gc)}.gh b{font:600 1.02rem/1.3 var(--fd);margin-right:10px}.gh span{color:var(--muted);font-size:13px}.g-a{--gc:#a3211b}.g-b{--gc:#c9510c}.g-c{--gc:#7d868a}.g-d{--gc:#2c6e49}.sum{margin:0;padding:9px 12px;border-bottom:1px solid var(--line);font-size:14.5px;line-height:1.45}
tr.on,tr.on td,tr.on th{background:color-mix(in srgb,#0b5563 13%,var(--surface))}.pgs{display:flex;flex-wrap:wrap;gap:5px;margin-top:6px}
.pg{font:500 12px/16px var(--fb);min-height:26px;padding:4px 8px;border-radius:4px;border:1px solid #0b5563;background:var(--surface);color:#0b5563;cursor:pointer;white-space:nowrap}.pg:hover,.pg[aria-pressed=true]{background:#0b5563;color:#fff}
.nt{margin:0;padding:10px 12px 14px;font-size:13px;color:var(--muted);max-width:90ch}
@media (prefers-color-scheme:dark){.pg{border-color:#5fb3c4;color:#8fd0de}}
@media (max-width:980px){.stage.tb{height:auto;min-height:0;overflow:visible}.sc{overflow:visible}.bar .r{margin-left:0}CARD}
CARDREP
.grid.rep .bar .r{display:none}
'''
 card='''P table,P tbody,P tr,P td,P tbody th{display:block}P colgroup,P thead{display:none}P tbody tr:not(.gh){display:grid;grid-template-columns:34px minmax(0,1fr);border-bottom:1px solid var(--line);padding:8px 0}P tbody tr:not(.gh)>*{border:0;padding:3px 10px;grid-column:2}P tbody tr:not(.gh)>.no{grid-column:1;grid-row:1;padding:3px 0}P td[data-l]::before{content:attr(data-l);display:block;font-size:12px;color:var(--muted)}P .gh span{display:block}'''
 card=card.replace('P tbody tr:not(.gh)>*','P tbody tr:not(.gh)>*')
 css=css.replace('CARDREP',card.replace('P ','.grid.rep ')).replace('CARD',card.replace('P ','.q '))
 fb=''.join(f'<button class="btn f" type="button" data-f="{g}" aria-pressed="false">{t} {cnt[g]}</button>' for g,t in short.items());top=f'<p class="sum">{summary}</p>' if summary else ''
 page=f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>{title}</title>
{head}{css}</style></head><body><div class="wrap">
<header class="top"><h1>{title}, CIMA Bukit Keteri plant</h1>{nav}</header>
<div class="grid q"><div class="stage tb"><div class="bar"><button class="btn" type="button" id="b-init" title="Put this page back to how it first opened">Initialize</button><button class="btn f" type="button" data-f="" aria-pressed="true">All {n}</button>{fb}<span class="r">{right}</span></div>{top}
<div class="sc" id="sc" tabindex="0" role="region" aria-label="{title}"><table><colgroup><col class="c0"><col class="c1"><col class="c2"><col class="c3"><col></colgroup><thead><tr><th scope="col">No</th><th scope="col">{c0}</th><th scope="col">{cols[0]}</th><th scope="col">{cols[1]}</th><th scope="col">{cols[2]}</th></tr></thead>{rows}</table>
<p class="nt">{note}</p></div></div></div></div>
<script>(()=>{{const $=s=>[...document.querySelectorAll(s)],sc=document.getElementById("sc");
const mark=(q,p)=>{{$("tr.on").forEach(r=>r.classList.remove("on"));$(".pg").forEach(b=>b.setAttribute("aria-pressed",!!q&&b.dataset.q===q&&b.dataset.p===p));if(q)document.getElementById(q).classList.add("on")}};
const filt=f=>{{$("tbody").forEach(t=>t.hidden=!!f&&t.dataset.g!==f);$(".f").forEach(b=>b.setAttribute("aria-pressed",b.dataset.f===f));sc.scrollTop=0}};
$(".f").forEach(b=>b.onclick=()=>filt(b.dataset.f));
$(".pg").forEach(b=>b.onclick=()=>{{const q=b.dataset.q,r=document.getElementById(q),t=`${{q.slice(1)}}. ${{r.querySelector("th").textContent}}`;window.Qcur=[q,t];mark(q,b.dataset.p);REP.show(q,t);const c=document.querySelector(`#rep-c button[data-p="${{b.dataset.p}}"]`);if(c)c.click();if(innerWidth>980)setTimeout(()=>{{sc.scrollTop+=r.getBoundingClientRect().top-sc.getBoundingClientRect().top-8}},60)}});
document.addEventListener("click",e=>{{const b=e.target.closest("#rep-c button[data-p]");if(b&&window.Qcur&&REP.on)mark(Qcur[0],b.dataset.p)}});
document.getElementById("b-init").onclick=()=>{{window.Qcur=null;mark(null);filt("");scrollTo(0,0)}}}})()</script>
{rep}
</body></html>
'''
 os.makedirs(os.path.dirname(OUT),exist_ok=True);open(OUT,'w',encoding='utf-8').write(page);print(n,cnt,len(page))
if __name__=='__main__':
 build(G,sys.argv[2] if len(sys.argv)>2 else 'site4/questions/index.html','Questions for CNR','qn','Topic',('One place says','Another place says','Why it matters'),
  dict(a='Before approval',b='Before building',c='Land and typing errors'),"Places where CNR's own documents do not agree",
  '* Measured or worked out for this page, not written by CNR. The order of importance is also this page\'s view. Page numbers are PDF pages of CNR final report CNR/NCSI/3392/2026/001, dated 09.12.2026. These are questions to clarify, not findings of fault. More questions are listed on the <a href="https://azimcimaperlis.github.io/CNR/">2D plan</a>.')
