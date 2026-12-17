from wse.commerce import library,engine,examples
for lane in ('advance','reserve','inventory','po','factor'):
 p=library.case(lane)
 p['terms']['claims']=[dict(id='file-1',asset=p['proposal']['invoice'],creditor='other-bank',facility='LINE-2',amountMinor=1_000_000,state='filed',source='registry',recordedOn='2026-12-13',effective='2026-12-12',verified=True)]
 examples.document(p,issue=p['asOf'])
 r=engine.evaluate(p)
 edge=next(s for s in r['model']['edges'] if s['relation']=='claims-against')
 print(lane,r['handoff'],r['blocking'],edge['to'],edge['checkedBy'],edge['states'],edge['conflicts'])
for lane in ('credit','guarantee'):
 p=library.case(lane); p['terms']['bankRole']='adviser'
 examples.document(p,issue=p['asOf']);r=engine.evaluate(p)
 edge=next(s for s in r['model']['edges'] if s['relation']=='undertaking-in-favour-of')
 print(lane,r['handoff'],r['blocking'],edge['to'],edge['checkedBy'],edge['states'],edge['conflicts'])
