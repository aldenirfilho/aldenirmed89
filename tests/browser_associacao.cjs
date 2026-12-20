// Run with node tests/browser_associacao.cjs. All network requests and alerts are local fixtures.
(async()=>{
const path=require("node:path")
const browser=await require(process.env.PLAYWRIGHT_MODULE || "playwright").chromium.launch({channel:process.env.CHROME_CHANNEL || "chrome",headless:true})
const assert=require("node:assert/strict")
try{
const base="https://aldenirfilho.github.io/aldenirmed89/",dir=path.resolve(__dirname,".."),crew="18_Centro_Tripulacao/"
const initial={schemaVersion:1,generatedAt:"2026-12-20T21:00:00Z",items:[{
  id:"f".repeat(64),section:"comunidade",title:"Canal",publishedAt:"2026-12-20T21:00:00Z",
  url:base+crew+"index.html#associacao"
}]}
async function check(width){
 const c=await browser.newContext({viewport:{width,height:960},reducedMotion:"reduce",serviceWorkers:"block"})
 const p=await c.newPage(),errors=[],requests=[]
 let current=initial
 p.setDefaultTimeout(3500)
 p.on("pageerror",e=>errors.push(e.message))
 await c.route("**/*",r=>{
  const url=r.request().url()
  if(!url.startsWith(base))return r.abort()
  const href=url.slice(base.length).split(/[?#]/)[0]||'index.html'
  if(href.startsWith("assets/"))return r.fulfill({path:path.join(dir,href)})
  if(!href.startsWith(crew))return r.fulfill({contentType:'text/html',body:'<html><body><script defer src="/aldenirmed89/'+crew+'assets/associacao.js"></script></body></html>'})
  if(href.endsWith("atualizacoes.json")){requests.push(url);return r.fulfill({json:current})}
  const file=href.endsWith('/')?href+"index.html":href
  return r.fulfill({path:path.join(dir,file)})
 })
 await c.addInitScript(()=>{
  window.alerts=[];window.requests=0
  window.Notification=class {static permission=location.pathname.endsWith("standalone")?"granted":"default";static async requestPermission(){window.requests++;this.permission="granted";return "granted"};constructor(...values){window.alerts.push(values)}}
 })
 await p.goto(base+"noSubscription")
 assert.equal(requests.length,0)
 await p.goto(base+crew+"#associacao")
 await p.waitForSelector("#newsList li")
 await p.evaluate(()=>document.fonts.ready)
 await p.waitForTimeout(300)
 const layout=await p.evaluate(()=>({over:document.documentElement.scrollWidth-document.documentElement.clientWidth,top:document.querySelector("#associacao").getBoundingClientRect().top,header:document.querySelector(".mission-header").getBoundingClientRect().bottom,focused:document.activeElement.id}))
 console.log(width,layout)
 assert.equal(layout.over,0)
 assert(layout.top >= layout.header - 1)
 if(process.env.CAPTURE)await p.screenshot({path:path.join(process.env.CAPTURE,'assoc-'+width+'.png')})
 assert.equal(await p.evaluate(()=>requests),0)
 assert.equal(await p.locator("#topicList input:checked").count(),7)
 for(const topic of ["todos","radar","clinica","temi","biblioteca","ferramentas","comunidade","blog"]){
  await p.selectOption("#feedTopic",topic)
  const feed=base+crew+"feeds/"+topic+".xml"
  assert.equal(await p.inputValue("#feedURL"),feed)
  const join="https://associados-aldenirmed-360x.aldenirmed.chatgpt.site/?canal="+topic
  assert.equal(await p.getAttribute("#joinMember","href"),join+"#boletim")
  assert.equal(await p.getAttribute("#pushMember","href"),join+"#aparelho")
  assert.equal(await p.getAttribute("#pushMember","rel"),"noreferrer")
  assert.equal(await p.getAttribute("#emailOnly","href"),"https://simple-newsletter.com/?feed="+encodeURIComponent(feed)+"#subscribe")
 }
 assert.equal(await p.getAttribute("#joinMember","rel"),"noreferrer")
 assert.equal(await p.locator("#joinMember").isVisible(),true)
 assert.equal(await p.locator("#emailOnly").isHidden(),true)
 await p.click("#externalNewsletter summary")
 assert.equal(await p.locator("#emailOnly").isVisible(),true)
 await p.click("#externalNewsletter summary")
 assert.equal(await p.getAttribute("#membersAdmin","href"),"https://associados-aldenirmed-360x.aldenirmed.chatgpt.site/admin")
 assert.equal(await p.locator("#membersAdmin").isHidden(),true)
 assert.equal(await p.locator("#copyFeed").isHidden(),true)
 await p.click("#otherFeeds summary")
 await p.click("#copyFeed")
 await p.locator('#copyResult:not(:empty)').waitFor()
 assert.equal(await p.evaluate(()=>requests),0)
 await p.locator("#topicList input[value=blog]").uncheck()
 await p.click("#enableBell")
 await p.locator("#disableBell").waitFor()
 assert.equal(await p.evaluate(()=>requests),1)
 const fake=(id,section)=>({...initial.items[0],id:id.repeat(64),section})
 current={...initial,generatedAt:"2026-12-20T22:30:30Z",items:[fake("a","blog"),...initial.items]}
 await p.click("#refreshNews")
 await p.locator("#refreshNews:enabled").waitFor()
 assert.equal(await p.evaluate(()=>alerts.length),0)
 current={...initial,generatedAt:"2026-12-20T22:35:30Z",items:[fake("b","radar"),...current.items]}
 await p.click("#refreshNews")
 await p.locator("#refreshNews:enabled").waitFor()
 assert.equal(await p.evaluate(()=>alerts.length),1)
 await p.click("#refreshNews")
 await p.locator("#refreshNews:enabled").waitFor()
 assert.equal(await p.evaluate(()=>alerts.length),1)
 const other=await c.newPage()
 current={...initial,generatedAt:"2026-12-20T22:40:00Z",items:[fake("c","radar"),...current.items]}
 await other.goto(base+"standalone")
 await other.waitForFunction(()=>alerts.length===1)
 assert.equal(await other.evaluate(()=>requests),0)
 await other.reload({waitUntil:"networkidle"})
 assert.equal(await other.evaluate(()=>alerts.length),0)
 current={...initial,generatedAt:"2026-12-20T22:45:00Z",items:[{...fake("d","blog"),url:"javascript:alert(1)"}]}
 await p.click("#refreshNews")
 await p.locator("#newsStatus[data-error]").waitFor()
 assert.equal(await p.locator("#newsList a[href^='javascript:']").count(),0)
 const savedTopics=await p.evaluate(()=>JSON.parse(localStorage.getItem("aldenirmed360x:associacao:v1")).topics)
 await p.goto(base+crew+"#avisos-blog")
 await p.waitForFunction(()=>document.activeElement.id==="enableBell")
 assert.equal(new URL(p.url()).hash,"#avisos")
 assert.equal(await p.inputValue("#feedTopic"),"blog")
 assert.equal(await p.getAttribute("#joinMember","href"),"https://associados-aldenirmed-360x.aldenirmed.chatgpt.site/?canal=blog#boletim")
 assert.equal(await p.locator("#topicList input:checked").count(),1)
 assert.equal(await p.locator("#topicList input[value=blog]").isChecked(),true)
 assert.deepEqual(await p.evaluate(()=>JSON.parse(localStorage.getItem("aldenirmed360x:associacao:v1")).topics),savedTopics)
 await p.click("#disableBell")
 await p.waitForFunction(()=>!localStorage.getItem('aldenirmed360x:associacao:v1'))
 await p.click("button[data-view=admin]")
 await p.waitForSelector("#membersAdmin")
 assert.equal(await p.locator("#adminContent").isHidden(),true)
 await p.click("button[data-view=settings]")
 await p.locator("#settingsPanel a[href='#associacao']").click()
 await p.waitForSelector("#associacao")
 await p.click("a[href='#novidades']")
 await p.waitForFunction(()=>document.activeElement.id==="novidades")
 assert.equal(await p.locator("#newsList li").count(),3)
 await p.goto(base+crew+"index.html#avisos")
 await p.waitForFunction(()=>document.activeElement.id==="avisos")
 await p.waitForSelector("#newsStatus[data-error]")
 assert.equal(await p.isDisabled("#enableBell"),true)
 await p.goto(base+crew+"index.html#listening")
 await p.waitForSelector("#listeningPanel")
 assert.equal(await p.locator("#publicPanel").isHidden(),true)
 current=initial
 await p.goto(base+crew+"#avisos-radar")
 await p.waitForFunction(()=>document.activeElement.id==="enableBell")
 assert.equal(await p.locator("#topicList input:checked").count(),1)
 assert.equal(await p.locator("#topicList input[value=radar]").isChecked(),true)
 await p.goto(base+crew+"#avisos-todos")
 await p.waitForFunction(()=>document.activeElement.id==="enableBell"&&document.querySelectorAll("#topicList input:checked").length===7)
 await p.goto(base+crew+"#avisos-invalido")
 await p.waitForFunction(()=>location.hash==="")
 assert.equal(await p.inputValue("#feedTopic"),"todos")
 assert.equal(await p.evaluate(()=>requests),0)
 assert.equal(await p.evaluate(()=>localStorage.getItem("aldenirmed360x:associacao:v1")),null)
 await p.addInitScript(()=>{Object.defineProperty(window,'Notification',{value:undefined})})
 await p.goto(base+crew+"index.html#associacao")
 await p.waitForSelector("#newsList li")
 assert.equal(await p.isDisabled("#enableBell"),true)
 assert.equal(await p.locator("#feedTopic").isDisabled(),false)
 assert.deepEqual(errors,[])
 await c.close()
}
for(let width of [320,390,920,1280])await check(width)
}finally{await browser.close()}
})().catch(err=>{console.error(err);process.exitCode=1})
