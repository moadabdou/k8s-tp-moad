#!/usr/bin/python3
from lab import *
def capture(n):
 state(n);run(['node','scripts/capture.cjs',n]);run(K+['-n','dev','get','deployment,service,pods','-o','wide'],n+'-workloads')
healthy();capture('baseline')
# Real source push -> CI image -> bot commit -> Argo rollout.
p=R/'api/app.py';p.write_text(p.read_text().replace('return "ok"','return "ok - TP8 GitOps"'))
run(['git','add','api/app.py']);run(['git','commit','-m','Change health message for continuous deployment']);sha=run(['git','rev-parse','HEAD']).strip();run(['git','push'])
(E/'scenario1-source-sha.txt').write_text(sha)
end=time.monotonic()+600
while time.monotonic()<end:
 runs=json.loads(run(['gh','run','list','--repo','moadabdou/k8s-tp-moad','--json','databaseId,headSha,status,conclusion']))
 found=next((x for x in runs if x['headSha']==sha),None)
 if found and found['status']=='completed':
  assert found['conclusion']=='success',found
  run(['gh','run','view',str(found['databaseId']),'--repo','moadabdou/k8s-tp-moad','--log'],'scenario1-ci');break
 time.sleep(5)
else:raise RuntimeError('CI timeout')
run(['git','pull','--rebase','--autostash']);refresh();healthy()
run(K+['-n','dev','rollout','status','deployment/app-dev-api','--timeout=180s'],'scenario1-rollout')
pod=json.loads(run(K+['-n','dev','get','pods','-l','app=api','-o','json']))['items'][0]['metadata']['name']
response=run(K+['-n','dev','exec',pod,'--','python','-c','import urllib.request;print(urllib.request.urlopen("http://localhost:8000/api/health").read().decode())'],'scenario1-health');assert 'ok - TP8 GitOps' in response
capture('scenario1-continuous')
run(K+['-n','dev','scale','deployment/app-dev-api','--replicas=5'],'scenario2-scale')
run(K+['-n','dev','get','deployment/app-dev-api','-o','json'],'scenario2-drift')
refresh();healthy()
end=time.monotonic()+180
while time.monotonic()<end:
 if json.loads(run(K+['-n','dev','get','deployment/app-dev-api','-o','json']))['spec']['replicas']==1:break
 time.sleep(2)
else:raise RuntimeError('Scale not repaired')
capture('scenario2-selfheal')
old=json.loads(run(K+['-n','dev','get','svc','app-dev-api','-o','json']))['metadata']['uid']
run(K+['-n','dev','delete','svc','app-dev-api'],'scenario3-delete');refresh()
end=time.monotonic()+180
while time.monotonic()<end:
 try:
  new=json.loads(run(K+['-n','dev','get','svc','app-dev-api','-o','json']))['metadata']['uid']
  if new!=old:break
 except RuntimeError:pass
 time.sleep(2)
else:raise RuntimeError('Service not recreated')
(E/'scenario3-uids.json').write_text(json.dumps({'before':old,'after':new}));healthy();capture('scenario3-recreated')
# Deliberately incorrect probe, recovered exclusively by git revert.
import yaml
p=R/'ensah-app/values-dev.yaml';v=yaml.safe_load(p.read_text());v['api']['probePort']=9999;p.write_text(yaml.safe_dump(v))
run(['git','add','ensah-app/values-dev.yaml']);run(['git','commit','-m','Exercise: incorrect API probe port']);bad=run(['git','rev-parse','HEAD']).strip();run(['git','push']);refresh()
end=time.monotonic()+900
while time.monotonic()<end:
 a=json.loads(state('scenario4-progress'))
 if a.get('status',{}).get('health',{}).get('status')=='Degraded':break
 time.sleep(5)
else:raise RuntimeError('Expected Degraded state not observed')
capture('scenario4-degraded')
run(['git','revert','--no-edit',bad],'scenario4-revert');run(['git','push']);refresh();healthy();capture('scenario4-recovered')
(E/'COMPLETE').write_text('Four scenarios validated '+datetime.datetime.now(datetime.timezone.utc).isoformat())
