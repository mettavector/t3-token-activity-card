"""Reduce T3's local token report to public, bounded statistics. Never log the report."""
from collections import Counter
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
import json
import tomllib
import subprocess, shutil
import xml.etree.ElementTree as ET

DAY = timedelta(days=1)
PROVIDERS = dict(codex='Codex', antigravity='Antigravity', opencode='OpenCode',
                 claude='Claude Code', grok='Grok', pi='Pi', cursor='Cursor',
                 copilot='Copilot', muse='Muse', gemini='Gemini')
MODELS = {
    **{f'gpt-{v}-{name}':f'{name.title()} {v}' for v in ('6.1','6.2','6.3') for name in ('astra','sol')},
    'gpt-6-luna':'Luna', 'gpt-6-astra':'Astra', 'codex-auto-review':'Codex Review',
    'gemini-pro-orchestrator':'Gemini Pro', 'gemini-pro-orchestrator-neon':'Gemini Neon',
    **{'gemini-4-'+m+s:'Gemini '+m.title() for m in ('carbon','hydrogen','neon','argon') for s in ('','-high','-medium')},
    **{'claude-'+m+'-5-5'+s:m.title()+' 5.5' for m in ('opus','sonnet') for s in ('','-high','-medium')},
}
FIELDS = ('uncachedInputTokens','cachedInputTokens','cacheCreationTokens','outputTokens')
BLUES = ['#212c3d','#193f65','#23669d','#439bed','#87dcff']
ACCENTS = ['#6dbbff','#48d4b0','#b7a3ff','#63758d']

def require(condition):
    if not condition:
        raise ValueError('Unexpected or incomplete usage data')

def pct(n, total):
    if not n: return '0%'
    if n == total: return '100%'
    return {0:'<1%',100:'>99%'}.get(round(n*100/total), f'{round(n*100/total)}%')

def shares(counts):
    total=sum(counts.values())
    rows=sorted(((k,n) for k,n in counts.items() if k!='Other' and n),key=lambda x:(-x[1],x[0]))[:3]
    left=total-sum(n for _,n in rows)
    if left: rows.append(('Other',left))
    return [(k,pct(n,total),round(100*n/total)) for k,n in rows]

def summarize(data, end, window_days=90):
    require(window_days in (90,365))
    start=end-(window_days-1)*DAY
    require(data['timeZone']=='UTC' and data['contractVersion']==6 and
            data['sinceDay']==start.isoformat() and data['untilDay']==end.isoformat())
    require(not data['accessRequests'] and data['sources'] and any(s['status']=='ok' for s in data['sources']))
    require(all(s['status'] in ('ok','missing') and not s['malformedRecords'] and not s['skippedFiles'] for s in data['sources']))
    providers,models,daily,totals=Counter(),Counter(),Counter(),Counter()
    for row in data['buckets']:
        day=date.fromisoformat(row['day'])
        require(start<=day<=end)
        values={k:row['totals'][k] for k in FIELDS}
        require(all(type(v) is int and v>=0 for v in values.values()))
        totals.update(values)
        # Reasoning is already included in output.
        n=sum(values.values())
        daily[day]+=n
        providers[PROVIDERS.get(row['provider'],'Other')]+=n
        models[MODELS.get(row['model'],'Other')]+=n
    require(all(totals[k]==data['totals'][k] for k in FIELDS))
    require(sum(daily.values())==data['totalTokens']>0)
    days=[daily[start+i*DAY] for i in range(window_days)]
    positive=sorted(n for n in days if n)
    cuts=[positive[(len(positive)-1)*i//4] for i in [1,2,3]]
    levels=[1+sum(n>cut for cut in cuts) if n else 0 for n in days]
    best=current=0
    for n in days:
        current=current+1 if n else 0
        best=max(best,current)
    inputs=sum(totals[k] for k in FIELDS[:3])
    return dict(source_count=sum(r["status"]=="ok" for r in data["sources"]), start=start, end=end, levels=levels, active=len(positive),current=current,best=best,
                cache=pct(totals['cachedInputTokens'],inputs) if inputs else '—',
                providers=shares(providers),models=shares(models))

def fetch(end, window_days=90):
    local=Path.home()/'.t3/bin/t3'
    cli=shutil.which('t3') or str(local if local.is_file() else local.with_suffix('.exe'))
    command=[cli,'usage','tokens','--since',str(end-(window_days-1)*DAY),'--until',str(end)]
    return summarize(json.loads(subprocess.run(command,capture_output=True,check=True,timeout=100).stdout),end,window_days)

OPTIONS = ('show_models','show_providers','show_cached_input','show_streak_star')
# Fixed shapes keep custom SVG markup out of the configuration.
CREDIT = 'made with 💙 at '
PROMPT = ('#0d1521','M30 27L32 25L39 32L32 39L30 37L35 32Z M39 36H46V39H39Z')
STAR = (
    ('#ffc83d','M12 3L15 9L22 10L17 15L18 22L12 19L6 22L7 15L2 10L9 9Z'),
)
def settings(path):
    options = tomllib.loads(path.read_text(encoding='utf-8'))
    window=options.pop('window_days',90)
    require(type(window) is int and window in (90,365))
    if set(options)!=set(OPTIONS) or not all(type(v) is bool for v in options.values()):
        raise ValueError('card.toml must contain all four true/false switches')
    if window==365: options["window_days"]=window
    return options

def render(s, *, show_models=True, show_providers=True, show_cached_input=True, show_streak_star=False, window_days=90):
    require(window_days in (90,365) and len(s['levels'])==window_days)
    year=window_days==365
    panels=[]
    if show_providers: panels.append(('Providers',s['providers']))
    if show_models: panels.append(('Models',s['models']))
    step=(34,28,19)[len(panels)]
    height=363 if panels else 319
    if year:
        step=14
        height=332+48*len(panels)
    root=ET.Element('svg',xmlns='http://www.w3.org/2000/svg',width='840',height=str(height),viewBox=f'0 0 840 {height}',preserveAspectRatio='none',role='img')
    ET.SubElement(root,'title').text=f'T3 Code · {window_days} days of token activity'
    ET.SubElement(root,'desc').text=f"{s['active']} active days. Current streak {s['current']} days. Best streak {s['best']} days. Relative daily volume by quartile. UTC."
    g=ET.SubElement(root,'g',{'font-family':"system-ui, -apple-system, 'Segoe UI', sans-serif"})
    def rect(x,y,w,h,c,r=2):
        ET.SubElement(g,'rect',x=str(x),y=str(y),width=str(w),height=str(h),rx=str(r),fill=c)
    def label(x,y,t,size=14,c='#e6edf5',weight=500,align='start'):
        node=ET.SubElement(g,'text',{'x':str(x),'y':str(y),'font-size':str(size),'font-weight':str(weight),
            'text-anchor':align,'fill':c})
        node.text=str(t)
        return node
    muted='#a2b3c9'
    rect(0,0,840,height,'#0d1521',16)
    rect(25,19,26,26,'#69beff',7)
    ET.SubElement(g,'path',fill=PROMPT[0],d=PROMPT[1])
    label(62,39,'T3 Code',20,weight=700)
    label(163,39,'Token activity',20,muted)
    label(310,39,'Unofficial',13,'#bbc5d1',400)
    label(813,37,s['start'].strftime('%b %d, %Y')+'  –  '+s['end'].strftime('%b %d, %Y')+'   ·   UTC',14,muted,500,'end')
    rect(26,61,788,1,'#253245',0)
    offset=(s['start'].weekday()+1)%7
    pitch=14 if year else 19
    for i,d in enumerate(['Sun','Mon','Tue','Wed','Thu','Fri','Sat']):
        if i%2:label(26,(110 if year else 112)+i*pitch,d,12,muted)
    prev=-10
    for i,level in enumerate(s['levels']):
        # Suppress a lone empty Saturday before the first full week.
        if year and i==0 and offset==6 and level==0:
            continue
        col,row=divmod(offset+i,7)
        day=s['start']+i*DAY
        x=65+col*step
        if (day.day==1 or (i==0 and (day+14*DAY).month==day.month)) and col-prev>=2 and col<(52 if year else 13):
            label(x,88,day.strftime('%b'),12,muted);prev=col
        if year:
            rect(x,100+row*pitch,11,11,BLUES[level],2)
        else:
            rect(x,100+row*pitch,step-4,15,BLUES[level],3)
    legend=221 if year else 253
    if year:
        label(65,legend,'No record',12,muted)
        rect(133,legend-10,11,11,BLUES[0])
        label(656,legend,'Less',12,muted)
        for i,c in enumerate(BLUES[1:]):rect(692+16*i,legend-10,11,11,c)
        label(762,legend,'More',12,muted)
    else:
        label(65,legend,'Less',12,muted)
        for i,c in enumerate(BLUES):rect(101+16*i,243,12,12,c)
        label(186,legend,'More',12,muted)
    for index,(title,rows) in enumerate(panels):
        if year:
            y=310+48*index
            label(26,y,title,14,weight=650)
            for i,(k,p,w) in enumerate(rows):
                stride=708//len(rows)
                x=116+stride*i
                rect(x,y-20,stride-10,32,'#192536',8)
                center=x+(stride-10)//2
                split=center+(len(k)-len(p))*3
                label(split-6,y,k,12,weight=550,align='end')
                label(split+5,y,p,13,ACCENTS[i] if i<3 else muted,650)
            continue
        x=500 if len(panels)==1 else 362+index*241
        width=803-x if len(panels)==1 else 200
        label(x,92,title,16,weight=650)
        left=x
        scale=width/sum(r[2] for r in rows)
        for i,(k,p,w) in enumerate(rows):
            right=x+round(scale*sum(r[2] for r in rows[:i+1]))
            if right>left:rect(left,107,right-left,7,ACCENTS[i],0)
            left=right
            y=143+29*i
            rect(x,y-9,9,9,ACCENTS[i],3)
            label(x+19,y,k)
            label(x+width,y,p,14,muted,550,'end')
    stats=[(s['active'],'active days'),(s['current'],'day streak'),(s['best'],'best streak (days)')]
    if show_cached_input: stats.append((s['cache'],'cached input'))
    if year:
        rect(26,238,788,1,'#253245',0)
        positions=[(x,272) for x in ([26,220,412,631] if show_cached_input else [26,305,591])]
    elif panels:
        rect(26,271,788,1,'#253245',0)
        positions=[(x,305) for x in ([26,220,412,631] if show_cached_input else [26,305,591])]
    else:
        rect(555,88,1,180,'#253245',0)
        positions=[(591,y) for y in ([112,161,210,259] if show_cached_input else [128,183,238])]
    for (x,y),(n,t) in zip(positions,stats):
        if t=='day streak' and show_streak_star:
            if n:
                star=ET.SubElement(g,'g',transform=f'translate({x} {y-20})')
                for color,path in STAR:
                    ET.SubElement(star,'path',d=path,fill=color)
            x+=29
        label(x,y,n,21,'#87d2ff',700)
        gap=max(60,16*len(str(n))+5) if t=='cached input' else (50 if year else 38)
        label(x+gap,y-1,t,14,muted)
    rect(26,height-39,788,1,'#253245',0)
    credit=label(420,height-15,CREDIT,12,'#8798ad',400,'middle')
    ET.SubElement(credit,'tspan',{'fill':'#80bfff','text-decoration':'underline'}).text='t3-token-activity-card'
    return ET.tostring(root,encoding='utf-8')+b'\n'

def yesterday():
    return datetime.now(timezone.utc).date()-DAY

if __name__=='__main__':
    config=settings(Path(__file__).with_name('card.toml'))
    s=fetch(yesterday(),config.get('window_days',90))
    Path(__file__).with_name('preview.svg').write_bytes(render(s,**config))
