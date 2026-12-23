from pathlib import Path
import csv, json, hashlib, datetime, sys, webbrowser
from decimal import Decimal as D
from html import escape
root=Path(__file__).resolve().parent
rules=json.loads((root/'rules.json').read_text())
names='Delivered sales|Refunds|Landed costs|Delivery|Payment fees|Warranty|Advertising|Payroll|Rent|Software|Other overhead'.split('|')
def money(x):
    return f"{'−' if x<0 else ''}${abs(x):,.2f}"
def read(p):
    with p.open(encoding='utf-8-sig') as f:
        rows=list(csv.reader(f))
    if not rows or rows[0]!=['id','date','category','usd']: raise ValueError('Invalid columns')
    seen=set()
    totals=dict.fromkeys(names,D(0))
    for key,date,label,amount in rows[1:]:
        key=key.strip().upper()
        label=label.strip()
        if not key or key in seen: raise ValueError(f'Duplicate or missing ID {key}')
        seen.add(key)
        if date!=p.parent.name[:10]: raise ValueError('Wrong trading date')
        x=D(amount.strip().removeprefix('$'))
        if not x.is_finite() or x<0 or x!=round(x,2): raise ValueError('Invalid USD value')
        totals[label]+=x
    if set(r[2].strip() for r in rows[1:])!=set(names): raise ValueError('Incomplete categories')
    return list(totals.values())
def run(folder):
    a=read(folder/'daily.csv')
    b=read(folder/'ledger.csv')
    control=json.loads((folder/'control.json').read_text())
    if a!=list(map(D,control['source'])): raise ValueError('Source totals differ from daily extract')
    net=a[0]-a[1]
    cm=net-sum(a[2:7])
    est=cm-sum(a[7:])
    gl=b[0]-sum(b[1:])
    if [cm,est,gl]!=list(map(D,control['manual'])): raise ValueError('Manual benchmark failed')
    rows=[]
    for i,n in enumerate(names):
        delta=(b[i]-a[i])*(1 if i==0 else -1)
        rows.append((n,a[i],b[i],delta))
    residual=gl-est-sum(r[3] for r in rows)
    if residual: raise ValueError('Bridge does not balance')
    flags=[r for r in rows if abs(r[3])>=250]
    state='HOLD · Controller review' if flags else 'Ready for review'
    margin=f'{gl/net:.2%}' if net and net==b[0]-b[1] else 'See ledger'
    narrative=f'Ledger EBITDA is {money(abs(gl-est))} {"below" if gl<est else "above"} the daily estimate.' if gl!=est else 'Ledger and estimated EBITDA agree.'
    actions={'Delivery':'Match carrier invoices to delivery IDs and check accrual reversals.','Advertising':'Compare platform spend with dated accruals and check cut-off.','Refunds':'Trace credit notes to the returns register.'}
    for n,x,y,d in sorted(rows,key=lambda r:-abs(r[3])):
        if d: narrative+=f' {n} moved EBITDA by {money(d)}. '+actions.get(n,'Trace the difference to posting detail.')
    if not flags: narrative+=' No individual category reached the $250 review threshold.'
    cards=''.join(f'<div>{k}<strong>{money(v)}</strong></div>' for k,v in [('Contribution',cm),('Daily estimate',est),('Ledger EBITDA',gl),('Change',gl-est)])
    table=''.join(f'<tr class="{"flag" if abs(d)>=250 else ""}"><td>{n}</td><td>{money(x)}</td><td>{money(y)}</td><td>{money(d)}</td></tr>' for n,x,y,d in rows)
    page=f"""<section><small>NORTHSTAR SLEEP &nbsp; / &nbsp; FICTIONAL DATA &nbsp; • &nbsp; USD &nbsp; / &nbsp; V2.1</small>
    <h1>Contribution to EBITDA</h1><b>{folder.name[:10]} &nbsp; · &nbsp; {state}</b>
    <article>{cards}</article>
    <p>{money(net)} net sales less {money(sum(a[2:7]))} variable costs including ads gives {money(cm)} contribution. Deduct {money(sum(a[7:]))} overhead to reach the daily estimate.</p>
    <aside><b>Controller brief &nbsp; / &nbsp; rules-based draft</b><br>{narrative}</aside>
    <table><tr><th>Source category</th><th>Daily</th><th>Ledger</th><th>EBITDA effect</th></tr>{table}</table>
    <p><b>Source totals and manual checks passed</b> &nbsp; · &nbsp; Bridge residual {money(residual)}</p>
    <footer>Costs shown positive. A negative effect reduces earnings. The residual checks arithmetic only. Investigate flagged items before release. No automatic postings.</footer></section>"""
    return locals()
style="""<meta charset=utf-8><title>Daily earnings review</title><style>
body{background:#edf2f3;color:#15354a;font:15px/1.5 Arial;margin:0}section{max-width:900px;padding:4%;margin:24px auto;background:white;break-after:page}small,b{color:#087467}small{letter-spacing:1.4px}h1{font-size:34px;margin:8px 0}article{display:grid;grid-template-columns:repeat(4,1fr);background:#14354b;color:#c4e8e5;margin:20px 0}div{padding:16px}strong{display:block;color:white;font-size:22px}aside{background:#edf8f5;padding:14px;border-left:4px solid #159682}table{width:100%;margin-top:16px;border-collapse:collapse;text-align:right;font-variant-numeric:tabular-nums}td,th{padding:6px;border-bottom:1px solid #dae3e6}td:first-child,th:first-child{text-align:left}.flag{background:#fff0d5;color:#8f4000}footer{color:#526878;font-size:13px}@media(max-width:680px){article{grid-template-columns:1fr 1fr}table{font-size:11px}td,th{padding:3px}}@media print{section{margin:0;padding:0}body{font-size:12px}*{print-color-adjust:exact}}</style>"""
