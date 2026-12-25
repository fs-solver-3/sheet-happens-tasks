# desk_compare.py <part>... : compare Desk parts with the local task folder (read-only). Env: DESK_ITEM, TASK_DIR. Needs a fresh token (python3 fetch_job.py).
import json,csv,io,subprocess,urllib.parse,sys,os
D=os.environ['TASK_DIR'].rstrip('/')+'/'
def get(p):
    i=urllib.parse.quote(json.dumps({"0":{"json":{"itemId":os.environ["DESK_ITEM"],"path":p}}}))
    r=subprocess.run(['node','/home/desktopuser/Work/cipher-kit/browser/cipher_api.js','GET','studio-trpc/dataStudio.sheet-happens.files.get?batch=1&input='+i],capture_output=True,text=True,env={**os.environ,'CIPHER_KIT':'/home/desktopuser/Work/sheet'},timeout=90).stdout
    return json.loads(r)['data'][0]['result']['data']['json']
L=lambda t:list(csv.reader(io.StringIO(t)))
for p in sys.argv[1:]:
    f=get(p)
    if p.endswith('.csv'):
        a,b=L(f['text']),L(open(D+p).read());print(p,'v',f['version'],'rows',len(a),len(b),'SAME' if a==b else 'DIFF')
        for i in range(max(len(a),len(b))):
            x=a[i] if i<len(a) else [];y=b[i] if i<len(b) else []
            if x!=y:print(' row',i,[(j,x[j:j+1],y[j:j+1]) for j in range(max(len(x),len(y))) if x[j:j+1]!=y[j:j+1]])
    elif p=='rubric.json':
        r=json.loads(f['text'])['criteria'];s=json.load(open(D+'rubric_spec.json'));bad=[]
        for i,(x,y) in enumerate(zip(r,s),1):
            if (x['text'],str(x.get('trap_ref') or ''),float(x['tolerance']),x['source'])!=(y['text'],str(y.get('trap') or ''),float(y['tol']),'trap' if y['type']=='trap' else 'golden'):bad.append((i,x,y))
        print(p,'v',f['version'],len(r),len(s),'SAME' if not bad and len(r)==len(s) else bad)
    else:
        l=open(D+p.replace('trap-answer','trap_answer')).read();print(p,'v',f['version'],'SAME' if f['text'].strip()==l.strip() else 'DIFF')
