#!/usr/bin/python3
"""Evidence helpers: fixed lab context, timestamped command outputs, no secrets."""
import os, subprocess, json, datetime, time
from pathlib import Path
R=Path(__file__).resolve().parents[1]; E=R/'evidence'; E.mkdir(exist_ok=True)
os.environ['KUBECONFIG']=str(R/'.state/kubeconfig')
K=['kubectl','--context=kind-tp7-k8s']
def run(args,name=None,check=True):
 p=subprocess.run(args,cwd=R,text=True,stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
 if name:(E/(name+'.txt')).write_text(datetime.datetime.now(datetime.timezone.utc).isoformat()+'\n$ '+' '.join(args)+'\n'+p.stdout+'\nexit='+str(p.returncode)+'\n')
 if check and p.returncode:raise RuntimeError(p.stdout)
 return p.stdout
def state(name):
 return run(K+['-n','argocd','get','application','ensah-app-dev','-o','json'],name)
def healthy(timeout=600):
 end=time.monotonic()+timeout
 while time.monotonic()<end:
  a=json.loads(state('latest-application'))
  if a.get('status',{}).get('sync',{}).get('status')=='Synced' and a.get('status',{}).get('health',{}).get('status')=='Healthy' and a.get('status',{}).get('sync',{}).get('revision')==run(['git','rev-parse','HEAD']).strip():return a
  time.sleep(5)
 raise RuntimeError('Application did not become Synced/Healthy')
def refresh():run(K+['-n','argocd','annotate','application','ensah-app-dev','argocd.argoproj.io/refresh=hard','--overwrite'])
if __name__=='__main__':
 run(K+['get','nodes','-o','wide'],'nodes')
 run(K+['-n','argocd','get','pods','-o','wide'],'argocd-pods')
