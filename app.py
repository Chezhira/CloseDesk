import streamlit as st
from engine import *
import tempfile
st.set_page_config(page_title="CloseDesk | Daily finance",layout="wide")
st.markdown("""<style>.block-container{max-width:1220px;padding-top:3rem} [data-testid=stMetric]{background:#123447;color:white;border-radius:12px;padding:18px} [data-testid=stMetric] *{color:white!important}h1{letter-spacing:-1.5px} [data-testid=stSidebar] h2{color:#087668}</style>""",unsafe_allow_html=True)
S=st.session_state
S.setdefault('audit',[])
files=['daily.csv','ledger.csv','control.json']
with st.sidebar:
    st.header("◈  CloseDesk")
    st.caption("CONTROLLER WORKSPACE  /  2.1")
    mode=st.radio("Select a batch",["21 Nov · Benchmark","22 Nov · Fresh data","22 Nov · Duplicate ID","21 Nov · Offsetting costs","Upload files"])
    if mode=='Upload files':
        day=st.date_input("Trading date",datetime.date(2026,11,22)).isoformat()
        uploads=[st.file_uploader(n,type=n.split('.')[-1]) for n in files]
        data=[u.getvalue() if u else b'' for u in uploads]
    else:
        day='2026-11-'+mode[:2]
        data=[(root/'inputs'/day/n).read_bytes() for n in files]
        if 'Duplicate' in mode: data[0]+=data[0].splitlines(True)[1]
        if "Offsetting" in mode: data[1]=data[1].replace(b"$1500",b"$1750").replace(b"$2500",b"$2250")
    go=st.button('Run reconciliation',type='primary',use_container_width=True)
    st.divider()
    st.caption("Review policy · USD 250 per category, before offsets. All results require sign-off.")
    st.caption("Northstar Sleep • Fictional demonstration")
st.caption("FINANCE    /    DAILY CLOSE     •     "+day+"    •    USD")
st.title("Contribution to EBITDA")
key=hashlib.sha256(day.encode()+b''.join(hashlib.sha256(x).digest() for x in data)).hexdigest()
if go or ('active' not in S and mode.startswith('21')):
    S.active=key
    S.draft=''
    S.result=None
    try:
        if not all(data): raise ValueError("Supply all three input files.")
        with tempfile.TemporaryDirectory() as temp:
            folder=Path(temp)/day
            folder.mkdir()
            for n,x in zip(files,data): (folder/n).write_bytes(x)
            S.result=run(folder)
        status=S.result['state']
    except Exception as e:
        status='Blocked · '+(str(e) or 'Check data format')
    S.status=status
    S.audit.insert(0,dict(time=datetime.datetime.now().isoformat(timespec='seconds'),date=day,batch=mode,status=status,version='2.1',fingerprint=key))
if S.get('active')!=key: st.info("Select Run reconciliation to process this batch.")
elif not S.result: st.error(S.status)
else:
    r=S.result
    if r['flags']: st.warning("HOLD   /   Controller review required   •   "+', '.join(i[0] for i in r['flags']))
    else: st.success('Ready for review   •   Source totals and all three manual benchmarks agree.')
    for col,label,v in zip(st.columns(4),['Contribution','Estimated EBITDA','Ledger EBITDA','Ledger less estimate'],[r['cm'],r['est'],r['gl'],r['gl']-r['est']]):
        col.metric(label,money(v).replace('.00',''))
    bridge,controls,brief=st.tabs(['Earnings bridge','Source checks','Management report'])
    with bridge:
        left,right=st.columns([1.4,1])
        with left:
            st.subheader('From contribution to ledger')
            lines=[('Contribution after advertising',r['cm'])]+[(n,-x) for n,x,y,d in r['rows'][7:]]+[('Estimated EBITDA',r['est'])]+[(n+' variance',d) for n,x,y,d in r['rows'] if d]+[('Ledger EBITDA',r['gl'])]
            st.markdown('| Component | USD |\n|:---|---:|\n'+'\n'.join(f'| {n} | {money(x)} |' for n,x in lines))
        with right:
            st.subheader('Variance review')
            st.write(r['narrative'])
            st.caption("Unexplained bridge residual  ·  "+money(r['residual'])+"  •  Arithmetic check only")
            if r['flags']:
                note=st.text_area('Controller investigation note',key='note'+key)
                if st.button('Record note') and note.strip():
                    S.audit.insert(0,dict(time=datetime.datetime.now().isoformat(timespec='seconds'),date=day,batch=mode,status='Hold retained',note=note,fingerprint=key,version='2.1'))
                    st.success("Recorded in session history.")
    with controls:
        st.subheader('Financial rules · v2.1')
        st.caption('Management controls • Approval pending • Automated checks only')
        for code,(label,basis) in rules.items(): st.write(code+' · '+label+' · '+('Hold' if code=='CD05' and r['flags'] else 'Pass')+' — '+basis)
        st.download_button('Export control evidence',json.dumps(dict(version='2.1',batch=key,rules=rules,status=r['state'],rows=r['rows'],residual=r['residual'],approval='Pending'),default=str,indent=2),'controls.json')
        st.write('Daily amounts match the supplied source totals. Both extracts passed date, category and unique ID checks.')
        st.dataframe([{'Category':n,'Source USD':float(c),'Daily USD':float(x),'Ledger USD':float(y),'Impact USD':float(d)} for (n,x,y,d),c in zip(r['rows'],r['control']['source'])],hide_index=True,use_container_width=True)
        st.write('Manual benchmark vs calculated')
        st.table([dict(Measure=n,Manual=money(D(c)),Calculated=money(v)) for n,c,v in zip(['Contribution','Estimate','Ledger'],r['control']['manual'],[r['cm'],r['est'],r['gl']])])
    with brief:
        st.subheader('Controller brief')
        st.caption('Rules-based summary')
        st.write(r['narrative'])
        prompt=(root/'AI-review.txt').read_text()+'\n'+day+' '+r['state']+'\n'+str({k:str(r[k]) for k in ('cm','est','gl','rows')})
        with st.expander('Optional AI prompt · Check data before sharing'): st.code(prompt,language=None)
        st.download_button('Download management report',style+r['page']+('<section>Unverified AI draft<pre style="white-space:pre-wrap">'+escape(S.draft)+'</pre></section>' if S.draft else ''),day+'-report.html','text/html')
with st.expander('Audit history   /   current session'):
    st.dataframe(S.audit,use_container_width=True)
    st.download_button('Export audit history',json.dumps(S.audit,indent=2),'history.json','application/json')
