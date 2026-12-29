"""Finora · interactive investigation of synthetic weekly movements."""
import os
import json
from finora_hypotheses import generate, QUESTIONS, AnalysisError
import streamlit as st
# The portfolio links directly to the sequence demo on this deployment.
if st.query_params.get("project") == "next-action":
    import sys
    from pathlib import Path
    folder = str(Path(__file__).resolve().parents[1] / "08_sequence_modeling")
    if folder not in sys.path:
        sys.path.insert(0, folder)
    from shortcut_demo import show as show_banking_shortcuts
    show_banking_shortcuts()
    st.stop()

from engine import DATES, METRICS, DIMS, DEFINITIONS, warehouse, series, explain, anomaly, fmt
from guide import route, TOPICS

st.set_page_config(page_title='Finora | Root Cause Investigator', page_icon='🔎', layout='wide')
st.markdown("""<style>
.block-container{max-width:1160px;padding-top:3rem;padding-bottom:3rem}
[data-testid="stHeader"]{background:transparent}
.brand{color:#08786b;font-weight:750;letter-spacing:2px;font-size:13px}
.brief{background:#123249;color:#fff;border-radius:14px;padding:22px 26px;margin:5px 0 14px;line-height:1.55}
.brief strong{display:block;font-size:23px;letter-spacing:-.4px;margin:6px 0 10px}
.brief small{color:#94ead7;font-weight:700;letter-spacing:1.2px}
[data-testid="stMetricValue"]{font-size:1.8rem}
</style>""",unsafe_allow_html=True)


@st.cache_data(show_spinner='Preparing the synthetic customer history…')
def load():
    return warehouse()


@st.cache_data(show_spinner=False,max_entries=200)
def detect(values,week,interval):
    return anomaly(values, week, interval)


def trend(y,w,m):
    start = w-15
    values = y[start:w+1]
    low,high = min(values),max(values)
    coords = [(45+36*i,135-103*(v-low)/max(high-low,1e-9)) for i,v in enumerate(values)]
    pts = ' '.join(f'{x},{v:.1f}' for x,v in coords)
    endx,endy = coords[-1]
    labels = ''.join(f'<text x="{x}" y="168" text-anchor="middle">{DATES[start+i]:%b %d}</text>'
                     for i,(x,_) in enumerate(coords) if i in (0,5,10,15))
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 690 182">
    <rect width="690" height="182" fill="#f5f9fa" rx="10"/>
    <path d="M45 32H585 M45 84H585 M45 135H585" stroke="#d8e4e7"/>
    <polygon points="45,144 {pts} 585,144" fill="#d5ede9" opacity=".65"/>
    <polyline points="{pts}" fill="none" stroke="#00796b" stroke-width="3" stroke-linejoin="round"/>
    <circle cx="{endx}" cy="{endy}" r="5" fill="#00796b"/>
    <g font-family="sans-serif" font-size="14" fill="#345267">{labels}
    <text x="596" y="{endy+5}" font-weight="bold">{fmt(values[-1],m)}</text>
    <text x="45" y="19">High {fmt(high,m)}   ·   Low {fmt(low,m)}</text></g></svg>"""


def breakdown(parts, metric):
    return [{'Group':r['name'],'Customers':f"{int(r['n'][1]):,}",
             'Prior share':f"{r['share'][0]:.1%}",'Now':f"{r['share'][1]:.1%}",
             'Prior result':fmt(r['rates'][0],metric),'Current result':fmt(r['rates'][1],metric),
             'Within-group impact':fmt(r['within'],metric,True)} for r in parts]


st.markdown('<div class="brand">FINORA &nbsp; / &nbsp; PRODUCT ANALYTICS</div>',unsafe_allow_html=True)
st.title('Root Cause Investigator')
st.caption('Simulated banking data  ·  113 weeks  ·  Anomaly detection and driver analysis')
rows = load()
a,b,c=st.columns([1.35,1,1])
m=METRICS.index(a.selectbox('Metric',METRICS))
w=b.selectbox('Week ending',list(range(len(DATES)-1,len(DATES)-21,-1)),format_func=lambda i:DATES[i].strftime('%b %d, %Y'))
lag=c.selectbox('Compare with',[1,4],format_func=lambda i:'Previous week' if i==1 else 'Four weeks earlier')
st.caption(DEFINITIONS[m])
cols=st.columns(3)
for i,name in enumerate(METRICS):
    y=series(rows,i)[0]
    flag,_,_=detect(y,w,lag)
    with cols[i].container(border=True):
        st.metric(name,fmt(y[w],i),fmt(y[w]-y[w-lag],i,True).replace('−','-'))
        st.caption('●  Unusual movement' if flag else 'Within historical pattern')
st.caption('pp means percentage points. Changes compare the two selected weekly snapshots.')
d=DIMS.index(st.radio('Break down the change by',DIMS,horizontal=True))
y,parts,total=explain(rows,m,d,w,lag)
flag,n,median=detect(y,w,lag)
mix=sum(r['mix'] for r in parts)
within=sum(r['within'] for r in parts)
delta=y[w]-y[w-lag]
lead=max(parts,key=lambda r:abs(r['within']))
effect='Customer mix' if abs(mix)>abs(within) else 'Within-group changes'
headline=f'{effect} had the larger effect on {METRICS[m].lower()}.'
detail=(f"The result moved from {fmt(y[w-lag],m)} to {fmt(y[w],m)}. "
        f"Changes in the share of each group contributed {fmt(mix,m,True)}. "
        f"Changes within those groups contributed {fmt(within,m,True)}.")
st.markdown(f'<div class="brief"><small>{"UNUSUAL MOVEMENT" if flag else "WEEKLY REVIEW"} &nbsp; / &nbsp; {DIMS[d].upper()}</small><strong>{headline}</strong>{detail}</div>',unsafe_allow_html=True)
left,right=st.columns([1.7,1])
with left:
    st.markdown(f'**{METRICS[m]} over 16 weeks**')
    st.image(trend(y,w,m),use_container_width=True)
with right:
    st.markdown('**What changed?**')
    st.table([{'Driver':label,'Impact':fmt(v,m,True)} for label,v in [('Customer mix',mix),('Within groups',within),('Total change',delta)]])
st.markdown('#### Which customers were affected?')
st.dataframe(breakdown(parts,m),hide_index=True,use_container_width=True)
st.caption('Within-group impact accounts for group size. Different breakdowns explain the same total change. Do not add them together.')
checks=['compare onboarding completion and first-purchase failures','review partner campaign dates and traffic quality',
        'check release dates and failed transactions by operating system','review plan changes, pricing and benefit eligibility']
next_step=f"{lead['name']} had the largest within-group impact ({fmt(lead['within'],m,True)}). First, {checks[d]} for this group."
st.info('**Next investigation**  \n'+next_step+' These patterns alone cannot establish cause.')
@st.cache_data(show_spinner=False, max_entries=1000)
def interpretation(evidence, question, _key):
    return generate(_key, evidence, question)


api_key = os.getenv("FINORA_OPENAI_API_KEY")
if api_key:
    st.markdown("#### AI analysis")
    st.caption("GPT-4.1 mini reviews simulated subgroup results. Check its interpretation against the tables.")
    prompt = st.selectbox("Business question", QUESTIONS)
    context = (m, w, lag, d, prompt)
    if st.button("Generate analysis"):
        st.session_state.pop("analysis", None)
        def spread(groups):
            changes = [r["rates"][1] - r["rates"][0] for r in groups]
            return max(changes) - min(changes)

        nested = {}
        contrasts = {}
        for i, dim in enumerate(DIMS):
            if i != d:
                _, groups, _ = explain(rows, m, i, w, lag, ((d, lead["name"]),))
                nested[dim] = [{"Group": r["name"], "Prior result": fmt(r["rates"][0], m),
                                "Current result": fmt(r["rates"][1], m)}
                               for r in sorted(groups, key=lambda r: abs(r["rates"][1]-r["rates"][0]), reverse=True)]
                contrasts[dim] = spread(groups)
        focus = max(contrasts, key=contrasts.get)
        evidence = json.dumps({
            "Highlighted comparison within " + lead["name"]: focus,
            "metric": METRICS[m], "definition": DEFINITIONS[m],
            "prior": str(DATES[w-lag]), "current": str(DATES[w]),
            "Scope": "Explain only the change WITHIN the first listed subgroup. The second is a comparison. Do not discuss customer mix, group sizes, or overall effects. Suggest a specific operational mechanism.",
            "Focus group": nested[focus][0]["Group"],
            "Breakdowns within " + lead["name"]: {focus: nested[focus]},
        }, ensure_ascii=False)
        with st.spinner("Comparing groups and reviewing possible explanations…"):
            try:
                answer = interpretation(evidence, prompt, api_key)
            except AnalysisError as issue:
                st.warning(str(issue))
            except (OSError, ValueError, KeyError, TypeError):
                st.warning("AI analysis unavailable. The calculated results above are still available.")
            else:
                st.session_state.analysis = (context, answer, evidence)
    saved = st.session_state.get("analysis")
    if saved and saved[0] == context:
        facts = json.loads(saved[2])
        focus = facts["Highlighted comparison within " + lead["name"]]
        st.markdown("**Calculated comparison**")
        st.write(f"For the “{lead['name']}” group, {focus.lower()} showed the widest gap in how groups changed. This is an exploratory comparison.")
        st.table([{"Group": r["Group"], "Prior": r["Prior result"], "Current": r["Current result"]}
                  for r in facts["Breakdowns within " + lead["name"]][focus]])
        st.markdown("**AI interpretation**")
        st.text(saved[1])
        with st.expander("Evidence sent to the model"):
            st.json(saved[2])

st.markdown('#### Explore a follow-up')
def question_view():
    chosen,mode=route(st.session_state['question'],os.getenv('FINORA_MODEL',''))
    st.session_state['view']=chosen
    st.session_state['match']=mode


def clear_match():
    st.session_state.pop('match',None)


if 'view' not in st.session_state:
    st.session_state['view']='mix'
topic=st.selectbox('Select a view',list(TOPICS),index=None,format_func=lambda k: TOPICS.get(k,'Choose a view'),
                   key='view',on_change=clear_match)
with st.form('follow'):
    st.text_input('Or ask about one topic',placeholder='What if the customer mix stayed constant?',max_chars=240,key='question')
    st.form_submit_button('Investigate',on_click=question_view)
if topic is None:
    st.warning('No single supported topic matched. Choose a view above or ask about one topic at a time.')
elif 'match' in st.session_state:
    st.caption(st.session_state['match']+' · '+TOPICS[topic])
if topic=='mix':
    fixed=sum(r['share'][0]*r['rates'][1] for r in parts)
    st.success(f"With the earlier {DIMS[d].lower()} mix and current group results, the estimate is **{fmt(fixed,m)}**. Actual result: **{fmt(y[w],m)}**.")
    st.caption('This scenario uses the earlier shares. The main breakdown averages both weeks’ shares to divide their joint effect evenly.')
elif topic=='quality':
    st.write(f"Prior audience: {int(total[0]):,} · Current audience: {int(total[1]):,}. The database enforces one record per customer per week. Group counts reconcile with the source and contributions sum to the selected change.")
    st.write('These checks cannot detect a missing upstream event. Compare purchase totals with the payment processor before acting.')
elif topic:
    sub=list(TOPICS).index(topic)
    filters=() if sub==d else ((d,lead['name']),)
    _,detail_rows,_=explain(rows,m,sub,w,lag,filters)
    st.markdown('**'+('All customers' if not filters else 'Within '+lead['name'])+' · '+DIMS[sub]+'**')
    st.dataframe(breakdown(detail_rows,m),hide_index=True,use_container_width=True)

with st.expander('How the model works and where it can be wrong'):
    st.write(f"An isolation forest learns which changes are unusual from {n} earlier comparisons. It considers the movement and how it differs from the same period 52 weeks earlier. A score in the most unusual 5% of training scores raises a flag. This is a screening rule, not a statistical significance test.")
    st.write('The mix effect measures what changed as groups grew or shrank. The within-group effect measures how each group’s average changed, weighted by its average audience share. Each weekly snapshot is simulated independently. Individual retention cannot be inferred.')
    st.write('SQL and Python calculate the results. The summary uses a fixed template. Follow-up questions use keyword matching unless a local model is configured.')
report=f"""Finora | {METRICS[m]} | {DATES[w]} vs {DATES[w-lag]}
Simulated data. Breakdown by {DIMS[d]}.
{headline}
{detail}
{next_step}
These are descriptive contributions. The cause remains unconfirmed."""
st.download_button('Download decision summary',report,file_name=f'Finora-{DATES[w]}.txt',mime='text/plain')
st.caption('Jordan Tasker  /  Product analytics and decision science')
