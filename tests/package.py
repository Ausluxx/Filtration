"""Start the packaged desktop version from a folder with spaces, using each server, block every outside host, and study.
  python tools/make_packages.py && python tests/package.py [python] [powershell]     FILTRATION_PWSH=path of PowerShell"""
import os, subprocess, sys, time, json, zipfile, shutil
from playwright.sync_api import sync_playwright
bad=0
def ck(n,c,i=''):
    global bad; bad+=not c; print('ok  ' if c else 'FAIL', n, '' if c else i)
for kind,port in [(k,8765) for k in (sys.argv[1:] or ['python','powershell'])]:
    d='/tmp/My Study Folder/'+kind; shutil.rmtree(d,ignore_errors=True); os.makedirs(d); subprocess.run(['unzip','-q',os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','dist','Filtration-Windows.zip'),'-d',d],check=True); r=d+'/Filtration'
    ck('no work or history inside', not os.path.exists(r+'/userdata') and not os.path.exists(r+'/.git'))
    cmd=['sh',r+'/start-filtration.sh','--no-browser'] if kind=='python' else [os.environ.get('FILTRATION_PWSH','pwsh'),'-NoLogo','-NoProfile','-File',r+'/server/server.ps1','-NoBrowser']
    p=subprocess.Popen(cmd,env={**os.environ,'DOTNET_SYSTEM_GLOBALIZATION_INVARIANT':'1'},cwd='/',stdout=subprocess.DEVNULL); time.sleep(4)
    try:
      with sync_playwright() as pw:
        b=pw.chromium.launch(); c=b.new_context(); out=[]
        c.route('**/*',lambda q:(q.continue_() if q.request.url.startswith('http://localhost') or q.request.url.startswith(('data:','blob:')) else (out.append(q.request.url),q.abort())))
        g=c.new_page(); err=[]; g.on('pageerror',lambda e:err.append(str(e))); g.goto(f'http://localhost:{port}/'); g.wait_for_selector('.mast h1'); ck(kind+': desk opens',True)
        g.evaluate("location.hash='#lesson-factor-models'"); g.wait_for_timeout(1500); cells=g.locator('.cell, .nbcell, [data-run]').count(); g.get_by_role('button',name='Run',exact=True).first.click()
        t=time.time(); g.wait_for_timeout(1000)
        r2=g.evaluate("async()=>{const P=await import('./js/py.js'); const k=Object.keys(P); return k}"); 
        g.evaluate("location.hash='#notebooks'"); g.wait_for_timeout(500)
        v=g.evaluate("""async()=>{const P=await import('./js/py.js'); const r=await P.run("import numpy, scipy, pandas, statsmodels, sklearn, sympy, matplotlib, cvxpy, filtration as fl\\nstr((len(fl.load('spx_vix')), round(fl.bs_price(100,100,1,.05,.2),4)))",'t'); return JSON.stringify(r)}""")
        ck(kind+': all packages and licensed data without internet','4977' in v and '10.4506' in v,v[:500]); print('   ',round(time.time()-t,1),'s'); ck(kind+': nothing asked from outside',not out,out[:5]); ck(kind+': no errors',not err,err[:3])
        g.evaluate("async()=>{(await import('./js/store.js')).set('note-pack',{title:'x',text:'y',lesson:''})}"); g.wait_for_timeout(2500)
      ck(kind+': work is a file on disk',os.path.exists(r+'/userdata/docs/note-pack.json'),os.listdir(r+'/userdata/docs') if os.path.exists(r+'/userdata/docs') else '')
    finally: p.terminate(); p.wait(); time.sleep(1)
sys.exit(bad)
