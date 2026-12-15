const {chromium}=require('../../project/video/node_modules/playwright-core');
const fs=require('fs'),cp=require('child_process'),path=require('path');
(async()=>{
 const root=path.resolve(__dirname,'..');
 const password=cp.execFileSync('kubectl',['--kubeconfig',root+'/.state/kubeconfig','-n','argocd','get','secret','argocd-initial-admin-secret','-o','jsonpath={.data.password}'],{encoding:'utf8'});
 const browser=await chromium.launch({executablePath:'/usr/bin/google-chrome-stable',headless:true,args:['--no-sandbox']});
 const context=await browser.newContext({viewport:{width:1440,height:1000},ignoreHTTPSErrors:true});
 const page=await context.newPage();await page.goto('http://127.0.0.1:8888');
 const token=await page.evaluate(async(p)=>{const r=await fetch('/api/v1/session',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({username:'admin',password:p})});return (await r.json()).token;},Buffer.from(password,'base64').toString());
 if(!token)throw Error('Login failed');
 await context.addCookies([{name:'argocd.token',value:token,url:'http://127.0.0.1:8888',httpOnly:false,sameSite:'Lax'}]);
 await page.goto('http://127.0.0.1:8888/applications/argocd/ensah-app-dev?view=tree');await page.waitForTimeout(3500);
 await page.screenshot({path:root+'/evidence/'+process.argv[2]+'.png',fullPage:true});
 fs.writeFileSync(root+'/evidence/'+process.argv[2]+'-ui.txt',await page.locator('body').innerText());await browser.close();
})();
