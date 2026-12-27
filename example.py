"""Rebuild the example with deterministic synthetic data and no CLI calls."""
from datetime import date
from pathlib import Path
from card import DAY, render, summarize
from publish import validate

end=date(2026,6,30)
rows=[]
for i in range(90):
    if i>=18 and i%6 in (0,1):
        continue
    provider,model=[('codex','gpt-6-astra'),('codex','gpt-6-luna'),
                    ('claude','claude-sonnet-5-5'),('gemini','gemini-4-carbon')][i%4]
    n=1+(i*13+i*i)%71
    rows.append(dict(day=str(end-i*DAY),provider=provider,model=model,
                     totals=dict(uncachedInputTokens=n,cachedInputTokens=n*3,
                                 cacheCreationTokens=0,outputTokens=n)))
totals={key:sum(row['totals'][key] for row in rows) for key in rows[0]['totals']}
data=dict(sinceDay=str(end-89*DAY),untilDay=str(end),timeZone='UTC',contractVersion=6,
          sources=[dict(status='ok',malformedRecords=0,skippedFiles=0)],accessRequests=[],
          buckets=rows,totals=totals,totalTokens=sum(totals.values()))
summary=summarize(data,end)
for filename,extras in [('example.svg',True),('example-default.svg',False)]:
    svg=render(summary,show_models=extras,show_providers=extras,
               show_cached_input=extras,show_streak_star=extras)
    validate(svg)
    Path(__file__).with_name(filename).write_bytes(svg)
