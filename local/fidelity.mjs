import puppeteer from 'puppeteer-core';
import {spawn} from 'node:child_process';
import {setTimeout as sleep} from 'node:timers/promises';
for(const [name,cmd] of Object.entries({
 Lightpanda:['/b/lp','serve','--port','9222'],
 Blood:['/b/package/bin/blood-browser','--remote-debugging-port=9222','about:blank'],
 Chromium:[process.env.SHELL_BIN||'/ms-playwright/chromium_headless_shell-1234/chrome-linux/headless_shell','--no-sandbox','--disable-gpu','--remote-debugging-port=9222','about:blank']
})){
 const p=spawn(cmd[0],cmd.slice(1),{stdio:'ignore',detached:true})
 try{
  await sleep(500)
  const b=await puppeteer.connect({browserURL:'http://127.0.0.1:9222',protocolTimeout:5000})
  const page=await b.newPage()
  await page.setContent(`<!doctype html><style>.hidden{display:none}main{display:grid;grid-template-columns:120px 180px}</style><main><div>Price<span class="hidden">Old price</span></div><div id="price">$15</div></main><button>Buy</button><output></output><script>document.querySelector("button").onclick=async()=>{await Promise.resolve();document.querySelector("output").textContent="Purchased"}</script>`)
  const result=await page.evaluate(()=>({text:document.querySelector('main').innerText,width:document.querySelector('#price').getBoundingClientRect().width}))
  try{await page.click('button');result.click=await page.evaluate(()=>document.querySelector('output').textContent)}catch(e){result.click=e.message}
  try{const bytes=await page.screenshot();result.screenshotBytes=bytes.length}catch(e){result.screenshot=e.message}
  console.log(JSON.stringify({name,...result}));await b.disconnect()
 }catch(e){console.log(JSON.stringify({name,error:e.message}))}finally{process.kill(-p.pid,'SIGKILL')}
}
