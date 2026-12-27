import unittest, sys, itertools
from unittest.mock import patch
from tempfile import TemporaryDirectory
from pathlib import Path
from datetime import date
import card, publish

END=date(2026,12,26)

def fixture():
    rows=[]
    for i in [89,4,3,2,0]:
        rows.append(dict(day=str(END-i*card.DAY),sourcePath='/private/path',model='secret<model>',provider='key-never-print',
            totals=dict(uncachedInputTokens=20,cachedInputTokens=80,cacheCreationTokens=0,outputTokens=4,reasoningTokens=1)))
    return dict(buckets=rows,contractVersion=6,timeZone='UTC',sinceDay=str(END-89*card.DAY),untilDay=str(END),accessRequests=[],
        sources=[dict(status='ok',malformedRecords=0,skippedFiles=0)],totalTokens=520,totals={k:5*v for k,v in rows[0]['totals'].items()})

class TestCard(unittest.TestCase):
    def test_integrated_credit(self):
        summary=card.summarize(fixture(),END)
        for panels in (True,False):
            svg=card.render(summary,show_models=panels,show_providers=panels)
            publish.validate(svg)
            root=card.ET.fromstring(svg)
            height=int(root.get('height'))
            self.assertEqual(root.find('.//{*}rect').get('height'),str(height))
            credit=[t for t in root.findall('.//{*}text') if t.text==card.CREDIT]
            self.assertEqual(len(credit),1)
            self.assertEqual(''.join(credit[0].itertext()),'made with 💙 at t3-token-activity-card')
            self.assertEqual(credit[0].get('fill'),'#8798ad')
            self.assertEqual(credit[0].get('text-anchor'),'middle')
            link=credit[0].find('{*}tspan')
            self.assertEqual(link.text,'t3-token-activity-card')
            self.assertEqual(link.get('text-decoration'),'underline')
            self.assertEqual(link.get('fill'),'#80bfff')
            with self.assertRaises(ValueError):
                publish.validate(svg.replace(b'<tspan ',b'<tspan onclick="unexpected" '))
            self.assertEqual(int(credit[0].get('y')),height-15)
            with self.assertRaises(ValueError):
                publish.validate(svg.replace(b't3-token-activity-card',b'example.invalid'))

    def test_header(self):
        svg=card.render(card.summarize(fixture(),END))
        nodes=list(card.ET.fromstring(svg).iter())
        labels=[e for e in nodes if e.text in ('T3 Code','Token activity','Unofficial')]
        self.assertEqual([(e.get('y'),e.get('font-size')) for e in labels],[('39','20')]*2+[('39','13')])
        self.assertEqual(labels[-1].get('fill'),'#bbc5d1')
        self.assertIn(card.PROMPT[1].encode(),svg)
        with self.assertRaises(ValueError):
            publish.validate(svg.replace(b'M30 27',b'M30 28'))

    def test_window(self):
        s=card.summarize(fixture(),END)
        self.assertEqual((s['active'],s['current'],s['best'],s['cache']),(5,1,3,'80%'))
        self.assertEqual(len(s['levels']),90)
        self.assertEqual(s['providers'],[('Other','100%',100)])
        svg=card.render(s)
        publish.validate(svg)
        for value in (b'520',b'key-never-print',b'secret',b'private',b'http://localhost'):
            self.assertNotIn(value,svg)
    def test_no_leak(self):
        s=card.summarize(fixture(),END)
        s['models']=[('Private-1234','100%',100)]
        with self.assertRaises(ValueError):publish.validate(card.render(s))
    def test_fail_closed(self):
        for change in [dict(totalTokens=521),dict(accessRequests=['pending']),dict(timeZone='Local'),dict(contractVersion=7),dict(untilDay='2026-12-25'),dict(sources=[{'status':'error'}])]:
            with self.assertRaises(ValueError):card.summarize(fixture()|change,END)
    def test_no_data(self):
        a=fixture()
        for b in a['buckets']:b['totals']={k:0 for k in card.FIELDS}
        a.update(totalTokens=0,totals=a['buckets'][0]['totals'])
        with self.assertRaises(ValueError):card.summarize(a,END)
    def test_future_dates(self):
        s=card.summarize(fixture(),END)
        for i in range(366):
            s.update(start=END-(89+i)*card.DAY,end=END-i*card.DAY)
            publish.validate(card.render(s))
    def test_switches(self):
        s=card.summarize(fixture(),END)
        s.update(providers=[('Codex','100%',100)],models=[('Astra 6.3','100%',100)])
        for flags in itertools.product((False,True),repeat=4):
            opts=dict(zip(card.OPTIONS,flags))
            with self.subTest(**opts):
                svg=card.render(s,**opts)
                publish.validate(svg)
                for labels,enabled in zip([(b'Models',b'Astra 6.3'),(b'Providers',b'Codex'),
                                           (b'cached input',b'80%'),(b'#ffc83d',)],flags):
                    for token in labels:self.assertEqual(token in svg,enabled)
                self.assertIn(b'day streak',svg)
                self.assertIn(b'best streak',svg)
                zero=card.render(s|{'current':0},**opts)
                publish.validate(zero)
                self.assertNotIn(b'#ffc83d',zero)
                self.assertEqual(zero.count(b'<path'),1)  # Terminal only
                def streak_position(data):
                    labels=list(card.ET.fromstring(data).iter('{http://www.w3.org/2000/svg}text'))
                    number=labels[next(i for i,t in enumerate(labels) if t.text=='day streak')-1]
                    return number.get('x'),number.get('y')
                self.assertEqual(streak_position(zero),streak_position(svg))

    def test_hidden_values_have_no_effect(self):
        s=card.summarize(fixture(),END)
        hidden=dict(show_models=False,show_providers=False,show_cached_input=False)
        self.assertEqual(card.render(s,**hidden),card.render(s|{'providers':None,'models':None,'cache':'PRIVATE'},**hidden))

    def test_star_filter(self):
        s=card.summarize(fixture(),END)
        self.assertNotIn(b'#ffc83d',card.render(s))
        svg=card.render(s,show_streak_star=True)
        self.assertEqual(svg.count(b'<path'),2)  # Terminal and flat star
        for bad in [svg.replace(b'M12 3',b'M12 4'),svg.replace(b'translate(',b'rotate('),
                    svg.replace(b'<path ',b'<path onclick="private" ')]:
            with self.assertRaises(ValueError):publish.validate(bad)

    def test_year(self):
        data=fixture()
        data['sinceDay']=str(END-364*card.DAY)
        base=data['buckets'][0]
        data['buckets']=[dict(base,day=str(END-i*card.DAY)) for i in range(365)]
        data['totals']={k:v*365 for k,v in base['totals'].items()}
        data['totalTokens']=104*365
        s=card.summarize(data,END,365)
        self.assertEqual((s['active'],s['best'],s['current']),(365,365,365))
        for flags in itertools.product((False,True),repeat=4):
            opts=dict(zip(card.OPTIONS,flags))
            svg=card.render(s,window_days=365,**opts)
            publish.validate(svg)
            self.assertEqual(b'Providers' in svg,opts['show_providers'])
            self.assertEqual(b'Models' in svg,opts['show_models'])
            self.assertNotIn(b'key-never-print',svg)
            cells=[r for r in card.ET.fromstring(svg).findall('.//{*}rect')
                   if r.get('width')=='11' and 100<=int(r.get('y'))<196]
            self.assertEqual(len(cells),365)
            self.assertEqual(len({r.get('x') for r in cells}),53)
        with self.assertRaises(ValueError):card.summarize(data,END)
        with self.assertRaises(ValueError):publish.validate(svg.replace(b'365 active',b'366 active'))

    def test_year_empty_saturday_and_provider_groups(self):
        data=fixture()
        data['sinceDay']=str(END-364*card.DAY)
        s=card.summarize(data,END,365)
        s['providers']=[('Codex','96%',96),('Antigravity','4%',4),('OpenCode','<1%',0)]
        svg=card.render(s,window_days=365,show_models=False)
        publish.validate(svg)
        root=card.ET.fromstring(svg)
        rects=root.findall('.//{*}rect')
        self.assertFalse(any(r.get('x')=='65' and r.get('y')=='184' for r in rects))
        self.assertEqual(sum(r.get('height')=='32' for r in rects),3)
        self.assertIn(b'Providers',svg)
        self.assertNotIn(b'Models',svg)
        self.assertEqual(len(s['levels']),365)

    def test_year_fetch(self):
        data=fixture()
        data['sinceDay']=str(END-364*card.DAY)
        with patch.object(card.subprocess,'run') as run:
            run.return_value.stdout=card.json.dumps(data)
            s=card.fetch(END,365)
            self.assertEqual(run.call_args.args[0][-4:],['--since',data['sinceDay'],'--until',str(END)])
            self.assertEqual((len(s['levels']),s['active']),(365,5))

    def test_settings(self):
        with TemporaryDirectory() as d:
            p=Path(d)/'card.toml'
            valid=''.join(k+' = false\n' for k in card.OPTIONS)
            p.write_text(valid)
            self.assertFalse(any(card.settings(p).values()))
            p.write_text(valid+'window_days = 365')
            self.assertEqual(card.settings(p)['window_days'],365)
            for bad in [valid+'window_days = 366',valid+'window_days = true','',valid+'extra = true',valid.replace('false','"false"'),valid+valid]:
                p.write_text(bad)
                with self.assertRaises(ValueError):card.settings(p)

    def test_retry(self):
        s=card.summarize(fixture(),END)
        with TemporaryDirectory() as d,patch.object(publish,'ROOT',Path(d)), patch.object(sys,'argv',['publish','--daily']),patch.object(publish,'yesterday',return_value=END),patch.object(publish,'fetch',side_effect=[TimeoutError(),s]) as f,patch.object(publish,'deliver',return_value='published') as send:
            config=Path(d)/'card.toml'
            config.write_text(''.join(k+' = true\n' for k in card.OPTIONS))
            with self.assertRaises(SystemExit):publish.main()
            send.assert_not_called()
            publish.main()
            publish.main()
            self.assertEqual(f.call_count,2)
            send.assert_called_once()
            config.write_text(''.join(k+' = false\n' for k in card.OPTIONS))
            f.side_effect=[s]
            publish.main()
            self.assertEqual(send.call_count,2)
            self.assertNotIn(b'Models',send.call_args.args[0])
            config.write_text('show_providers = false')
            with self.assertRaises(ValueError):publish.main()
            self.assertEqual(send.call_count,2)
    def test_git(self):
        s=card.summarize(fixture(),END)
        with TemporaryDirectory() as d,patch.object(publish,'destination',return_value=d),patch.object(publish,'account',return_value=('demo-7ac913','123')),patch.object(publish,'GH','/bin/echo'):
            gr=publish.run
            publish.git(d,'init','--bare','-q')
            with patch.object(publish,'run',side_effect=lambda cwd,*a,**kw:b'{"login":"demo-7ac913","id":123}' if a[0]=='/bin/echo' else gr(cwd,*a,**kw)):
                with self.assertRaises(ValueError):publish.deliver(card.render(s))
                self.assertEqual(publish.deliver(card.render(s),True),'published')
                self.assertEqual(publish.deliver(card.render(s)),'unchanged')
                s['current']=0
                with self.assertRaises(ValueError):publish.deliver(card.render(s),True)
                with patch.object(publish,'account',return_value=('another-4ea962','123')):
                    with self.assertRaises(ValueError):publish.deliver(card.render(s))
                self.assertEqual(publish.deliver(card.render(s)),'published')
                self.assertEqual(publish.git(d,'ls-tree','--name-only','t3-activity').strip(),b'activity.svg')

    def test_scheduled_notifications(self):
        import daily
        from subprocess import CompletedProcess
        with patch.object(daily.subprocess,'run',return_value=CompletedProcess([],0)) as run:
            self.assertEqual(daily.daily(),0)
            self.assertEqual(run.call_count,1)
            run.reset_mock()
            run.return_value=CompletedProcess([],1,stderr=b'PRIVATE')
            with patch.object(sys,'stderr'):
                self.assertEqual(daily.daily(),1)
            self.assertEqual(run.call_count,2)
            self.assertNotIn('PRIVATE',str(run.call_args))
