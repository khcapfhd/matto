import re,csv,json,collections as c
from pathlib import Path
def read(f):
 stack=[[]]
 for m in re.finditer(r'"(?:\\.|[^"\\])*"|[()]|[^\s()"]+',Path(f).read_text(encoding='utf-8-sig')):
  s=m.group()
  if s=='(':
   a=[];stack[-1].append(a);stack.append(a)
  elif s==')':stack.pop()
  else:stack[-1].append(s[1:-1] if s.startswith('"') else s)
 assert len(stack)==1
 return stack[0][0]
def allof(x,k):return [v for v in x if isinstance(v,list) and v[0]==k]
def first(x,k):return next(iter(allof(x,k)),[k,''])
def val(x,k):return first(x,k)[1]
def write(name,h,rows):
 with open('audit/'+name+'.csv','w',encoding='utf-8-sig',newline='') as f:
  w=csv.writer(f);w.writerow(h.split());w.writerows(rows)
net=read('checks/schematic.net');pcb=read('HiPOWER_V_EX.kicad_pcb')
co=allof(first(net,'components'),'comp');cs={val(a,'ref'):a for a in co}
fps=allof(pcb,'footprint')
def prop(x,k):return next((v[2] for v in allof(x,'property') if v[1]==k),'')
fs={prop(a,'Reference'):a for a in fps}
print(len(co),len(cs),len(fps),len(fs),set(cs)-set(fs),set(fs)-set(cs))
pins={};board={};fn={};rows=[];bom=[]
for n in allof(first(net,'nets'),'net'):
 for node in allof(n,'node'):
  key=(val(node,'ref'),val(node,'pin'));pins[key]=val(n,'name');fn[key]=val(node,'pinfunction')
for ref,f in fs.items():
 for p in allof(f,'pad'):
  if p[1]:board.setdefault((ref,p[1]),set()).add(val(p,'net'))
for ref,a in cs.items():
 f=fs.get(ref,['','']);v=val(a,'value');foot=val(a,'footprint')
 dnp=any(val(p,'name')=='dnp' for p in allof(a,'property'))
 bd='dnp' in first(f,'attr')
 flag=[]
 if not foot:flag.append('NO_SCH_FP')
 if foot!=f[1]:flag.append('FP_DIFF')
 if v!=prop(f,'Value'):flag.append('VALUE_DIFF')
 if dnp!=bd:flag.append('DNP_DIFF')
 if not any(k[0]==ref for k in board):flag.append('NO_PADS')
 bom.append([ref,v,foot,prop(f,'Value'),f[1],dnp,bd,','.join(flag)])
write('BOM','Ref Value Sch_FP PCB_Value PCB_FP Sch_DNP PCB_DNP Flags',bom)
print('issues',[(b[0],b[-1]) for b in bom if b[-1]][:25],'dnp',[(b[0],b[5],b[6]) for b in bom if b[5] or 'DNP' in b[1]])
for k in sorted(set(pins)|set(board)):
 v=pins.get(k,'');b=board.get(k,set());rows.append([*k,fn.get(k,''),v,'|'.join(sorted(b)),'OK' if b=={v} and k in pins else 'CHECK'])
write('Nets','Ref Pin Function Schematic Board Match',rows)
print('nets',len(rows),c.Counter(r[0] for r in rows if r[-1]!='OK').most_common(15))
def norm(s):return 'NC' if s.startswith(('unconnected-','NC /')) else s.split('/')[-1]
for name,source in [('MCU','PinMap'),('Connector','Connector_PinMap')]:
 out=[]
 for a in csv.DictReader(open('audit/'+source+'_R0.5.15.csv',encoding='utf-8-sig')):
  r=a.get('Connector','U9');p=a['Pin'];k=r,p;act=pins.get(k,'');old=a['Net']
  out.append([r,p,a.get('MCU',''),fn.get(k,''),old,act,'OK' if norm(act)==norm(old) and act else 'CHECK',a.get('Status','')])
 write(name,'Ref Pin OldFunction CADFunction OldNet NewNet Match OldNote',out)
 print(name,len(out),[(a[0],a[1],a[4],a[5]) for a in out if a[6]!='OK'][:10])
print('U9',len([k for k in pins if k[0]=='U9']), 'connector total',sum(k[0].startswith('J') for k in pins))

write('Connector_Current','Ref Pin Function Schematic Board Match',sorted([r for r in rows if r[0].startswith('J')],key=lambda r:(r[0],int(r[1]))))
print('NC',sum(k[0]=='U9' and v.startswith('unconnected-') for k,v in pins.items()))

