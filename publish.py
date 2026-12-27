"""Publish one generated SVG to an isolated branch. No local files staged."""
from pathlib import Path
from tempfile import TemporaryDirectory
import datetime as dt
import os, re, json, subprocess, sys, shutil
import xml.etree.ElementTree as ET
from card import yesterday, fetch, render, require, MODELS, PROVIDERS, settings, STAR, PROMPT, CREDIT

ROOT=Path(__file__).resolve().parent
BRANCH='t3-activity'
FILE='activity.svg'
GH=shutil.which('gh') or 'gh'
SUBJECT='Refresh T3 token activity card'
ENV={k:os.environ[k] for k in ('PATH','HOME','USERPROFILE','APPDATA','LOCALAPPDATA','SYSTEMROOT',
                              'SystemRoot','TEMP','TMP','XDG_CONFIG_HOME','XDG_RUNTIME_DIR',
                              'DBUS_SESSION_BUS_ADDRESS','GH_CONFIG_DIR') if k in os.environ}
ENV.update(GIT_CONFIG_GLOBAL=os.devnull,GIT_CONFIG_NOSYSTEM='1',GIT_TERMINAL_PROMPT='0',
           GH_PROMPT_DISABLED='1',TZ='UTC')

def account():
    login,number=(ROOT/'account.txt').read_text().split()
    require(re.fullmatch('[A-Za-z0-9][A-Za-z0-9-]{0,38}',login) and re.fullmatch('[0-9]+',number))
    return login,number

def destination(login):
    return f'https://github.com/{login}/{login}.git'

def validate(svg):
    require(len(svg)<48000)
    xml=ET.fromstring(svg)
    labels={CREDIT,'No record','T3 Code · 365 days of token activity','T3 Code','Token activity','Unofficial','T3 Code · 90 days of token activity','Less','More',
            'Mon','Wed','Fri','Providers','Models','Other','active days','day streak',
            'best streak (days)','cached input','—',*MODELS.values(),*PROVIDERS.values()}
    month='(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)'
    date=month+r' [0-3][0-9], 20[0-9]{2}'
    ns='{http://www.w3.org/2000/svg}'
    count=r'(?:[0-9]{1,2}|[12][0-9]{2}|3[0-5][0-9]|36[0-5])'
    for el in xml.iter():
        if el.tag==ns+'tspan':
            require(el.attrib=={'fill':'#80bfff','text-decoration':'underline'})
            require(el.text=='t3-token-activity-card' and not el.tail and not len(el))
            continue
        if el.tag==ns+'path':
            require(set(el.attrib)=={'d','fill'} and (el.get('fill'),el.get('d')) in (*STAR,PROMPT))
            require(not el.text and not el.tail and not len(el))
            continue
        require(el.tag in {ns+t for t in ['svg','g','title','desc','text','rect']})
        for k,v in el.attrib.items():
            if k in {'x','y','width','height','rx','font-size','font-weight'}:
                require(re.fullmatch(r'\d{1,3}',v))
            elif k=='transform':
                require(el.tag==ns+'g' and v in ('translate(220 252)','translate(305 252)','translate(220 285)','translate(305 285)',
                                                  'translate(591 141)','translate(591 163)'))
            elif k=='fill': require(re.fullmatch('#[a-f0-9]{6}',v))
            else: require(v in {'viewBox':['0 0 840 332','0 0 840 380','0 0 840 428','0 0 840 363','0 0 840 319'],'preserveAspectRatio':['none'],'role':['img'],'text-anchor':['start','end','middle'],
                               'font-family':["system-ui, -apple-system, 'Segoe UI', sans-serif"]}.get(k,[]))
        t=el.text
        if t and t not in labels:
            require(re.fullmatch(month,t) or re.fullmatch(date+'  –  '+date+'   ·   UTC',t)
                    or re.fullmatch(count+r'|[<>]?\d{1,2}%|100%',t)
                    or re.fullmatch(rf'{count} active days\. Current streak {count} days\. Best streak {count} days\. Relative daily volume by quartile\. UTC\.',t))
        require(not el.tail)
    require(b'<!--' not in svg and b'<?' not in svg and b'<!' not in svg)

def run(cwd,*args,data=None):
    return subprocess.run(args,input=data,env=ENV,cwd=cwd,capture_output=True,check=True,timeout=50).stdout

def git(directory,*args,data=None):
    return run(directory,'git','-c','credential.helper=!gh auth git-credential',
               '-c','core.hooksPath=/dev/null',*args,data=data)

def deliver(svg,initial=False):
    validate(svg)
    with TemporaryDirectory() as tmp:
        user,number=account()
        identity=json.loads(run(tmp,GH,'api','--hostname','github.com','user','--jq','{login,id}'))
        require(identity==dict(login=user,id=int(number)))
        remote=destination(user)
        mail=f'{number}+{user}@users.noreply.github.com'
        ENV.update(GIT_AUTHOR_NAME=user,GIT_AUTHOR_EMAIL=mail,GIT_COMMITTER_NAME=user,GIT_COMMITTER_EMAIL=mail)
        git(tmp,'init','-q','--bare')
        ref='refs/heads/'+BRANCH
        refs=git(tmp,'ls-remote','--heads',remote,ref).splitlines()
        if not refs:
            require(initial)
            parent=[]
        else:
            require(len(refs)==1)
            git(tmp,'fetch','--no-tags','--depth=1',remote,ref)
            parent=['-p',git(tmp,'rev-parse','FETCH_HEAD').decode().strip()]
            require(git(tmp,'ls-tree','--name-only','FETCH_HEAD').strip()==FILE.encode())
            if git(tmp,'show','FETCH_HEAD:'+FILE)==svg:return 'unchanged'
            require(not initial)  # Never overwrite an existing branch on installation.
        blob=git(tmp,'hash-object','-w','--stdin',data=svg).decode().strip()
        tree=git(tmp,'mktree',data=f'100644 blob {blob}\t{FILE}\n'.encode()).decode().strip()
        oid=git(tmp,'commit-tree',tree,*parent,'-m',SUBJECT).decode().strip()
        require(git(tmp,'show',oid+':'+FILE)==svg)
        require(git(tmp,'show','-s','--format=%an%n%ae%n%cn%n%ce%n%B',oid).decode().strip().splitlines()==[user,mail,user,mail,SUBJECT])
        git(tmp,'push',remote,oid+':'+ref)
        require(git(tmp,'ls-remote','--heads',remote,ref).split()[0]==oid.encode())
        return 'published'

def main():
    os.umask(0o077)
    with (ROOT/'run.lock').open('a') as lock:
        if os.name=='nt':
            import msvcrt
            lock.seek(0)
            msvcrt.locking(lock.fileno(),msvcrt.LK_NBLCK,1)
        else:
            import fcntl
            fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        update()

def update():
    status=ROOT/'status.json'
    state=json.loads(status.read_text()) if status.exists() else {}
    options=settings(ROOT/'card.toml')
    end=yesterday()
    if sys.argv[1:]==['--initial']:
        s=fetch(end,options.get('window_days',90))
        svg=render(s,**options)
        require(svg==(ROOT/'preview.svg').read_bytes())
        result=deliver(svg,initial=True)
    elif sys.argv[1:]==['--daily']:
        if (state.get('day')==str(end) and state.get('options')==options
                and state.get('result') in ['published','unchanged']):
            return
        try:
            s=fetch(end,options.get('window_days',90))
            require(s['source_count'] >= state.get('source_count',0))
            result=deliver(render(s,**options))
        except Exception as err:
            state.update(result='retry',error=type(err).__name__,attempt=dt.datetime.now(dt.timezone.utc).isoformat())
            (ROOT/'status.tmp').write_text(json.dumps(state))
            (ROOT/'status.tmp').replace(status)
            sys.exit('Refresh failed. Check local status.json and retry.')
    else:sys.exit('use --initial or --daily')
    state=dict(day=str(end),result=result,source_count=s['source_count'],options=options)
    (ROOT/'status.tmp').write_text(json.dumps(state))
    (ROOT/'status.tmp').replace(status)
    print(result)

if __name__=='__main__':
    try:
        main()
    except Exception as error:
        sys.exit('Update stopped. Check account, settings and CLI access ('+type(error).__name__+')')
