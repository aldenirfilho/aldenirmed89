"""Teste da coleta sem tráfego, identificadores ou destinatários reais."""
import subprocess
import unittest
from pathlib import Path


class DailyReachTests(unittest.TestCase):
    def test_duplicate_date_privacy_and_boundaries(self):
        script = r"""
const vm=require('node:vm'), fs=require('node:fs'), assert=require('node:assert/strict');
const src=fs.readFileSync('assets/daily-reach.js','utf8');
const event='am360x-navegador-dia-v1';
function run({privacy=false,frame=false,denied=false,host='https://aldenirfilho.github.io',skip=false,bot=false}={}){
  const calls=[], values=new Map(), listeners={};
  const localStorage={getItem:k=>skip&&k==='skipgc'?'t':values.get(k),
    setItem(k,v){if(denied)throw Error();values.set(k,v)},removeItem:k=>values.delete(k)};
  const window={addEventListener:(t,f)=>listeners[t]=f};window.top=frame?{}:window;
  const document={visibilityState:'visible',addEventListener:window.addEventListener,
    querySelector:()=>({dataset:{enabled:'true',siteCode:'aldenirrochadeoliveirafilho1989',dailyEvent:event}})};
  const c={URL,URLSearchParams,localStorage,window,document,navigator:{globalPrivacyControl:privacy,webdriver:bot},
    fetch:async (url,opts)=>{calls.push({url,opts});return {ok:true}}, location:{origin:host,pathname:'/aldenirmed89/desktop/',search:'?private=EXCLUDED'}};
  vm.runInNewContext(src,c); vm.runInNewContext(src,c); listeners.pageshow?.(); listeners.visibilitychange?.();
  return {calls,values,c,listeners};
}
for(const options of [{privacy:true},{frame:true},{denied:true},{skip:true},{host:'http://localhost'},{bot:true}])assert.equal(run(options).calls.length,0);
const {calls,values,c,listeners}=run({});
assert.equal(calls.length,1);assert.equal(values.size,1);
assert.deepEqual([...values.values()],[new Date().toISOString().slice(0,10)]);
const {url,opts}=calls[0];
assert.equal(url.origin,'https://aldenirrochadeoliveirafilho1989.goatcounter.com');
assert.equal(url.searchParams.get('p'),event);assert.equal(url.searchParams.get('ns'),'1');assert.equal(url.searchParams.get('e'),'1');
assert.deepEqual([...url.searchParams.keys()],['p','e','ns','t']);
assert.equal(opts.referrerPolicy,'no-referrer');assert.equal(opts.credentials,'omit');
assert(!url.href.includes('EXCLUDED'));assert(!url.href.includes('desktop'));
values.set([...values.keys()][0],'2025-01-01');c.document.visibilityState='hidden';listeners.visibilitychange();
assert.equal(calls.length,1);c.document.visibilityState='visible';listeners.visibilitychange();assert.equal(calls.length,2);
"""
        result = subprocess.run(['node', '-e', script], cwd=Path(__file__).resolve().parents[1],
                                capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)
