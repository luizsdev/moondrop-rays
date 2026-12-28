const fs = require('node:fs')
const vm = require('node:vm')
const assert = require('node:assert/strict')
const universal = process.argv.includes('--universal')
const source = fs.readFileSync(universal ? 'build/Rays-RC3-Universal.html' : 'build/Install.html','utf8').split('<script>')[1].split('</script>')[0]
const mock = fs.readFileSync('tests/mock.js','utf8')
let fault = ''
async function fakeFetch(url, options) {
  assert.equal(options.credentials, 'omit')
  assert.equal(options.redirect, 'error')
  const target = new URL(url)
  if (target.hostname === 'cdn-service.moondroplab.tech') {
    const entry = {status:1, name:'Rays 0.6', type:'CONFIG', isSeparatedVersion:false,
      version:'0.6', file:fault === 'path' ? '../other.bin' : 'ota-config-file/test.bin'}
    return new Response(JSON.stringify({code:0,data:fault === 'duplicate' ? [entry,entry] : [entry]}))
  }
  assert.equal(target.pathname, '/ota-config-file/test.bin')
  if (target.hostname === 'kaigai.cdn.moondroplab.tech') throw Error('test fallback')
  assert.equal(target.hostname, 'cdn.moondroplab.tech')
  const stock = fs.readFileSync('stock.bin')
  if (fault === 'hash') stock[100] ^= 1
  return new Response(stock)
}
const context = {process, universal, setFault: value => {fault=value}, TextDecoder, AbortSignal,
  fetch:process.argv.includes('--live') ? fetch : fakeFetch, Buffer, assert, require, crypto:require('node:crypto').webcrypto, console, atob, setTimeout, clearTimeout, Uint8Array, DataView}
vm.runInNewContext(mock + '\n' + source + '\n' + `;(async()=>{
  await ready
  const ui = id => document.getElementById(id)
  const click = async id => {assert(!ui(id).disabled); await ui(id).onclick()}
  assert(!ui('enter').disabled, ui('log').textContent)
  assert.equal(reports.length,0)
  if (universal && !process.argv.includes('--live')) {
    for (const mode of ['duplicate','path','hash']) {
      setFault(mode)
      await assert.rejects(stockImage, /unique|verify/)
    }
    setFault('')
  }
  assert(ui('pair').disabled && ui('flash').disabled)
  data[10]^=1
  await assert.rejects(check,/integrity/)
  data[10]^=1
  await click('enter')
  assert.equal(reports.length,1)
  assert.match(ui('log').textContent,/version/)
  correctVersion=true
  await click('enter')
  await click('pair')
  await click('flash')
  assert.equal(reports.length,3)
  userConfirm=true
  badAck=true
  await click('flash')
  assert.equal(reports.length,4)
  assert.match(ui('log').textContent,/Invalid reply/)
  assert(ui('flash').disabled)
  badAck=false
  await flash()
  assert.match(ui('log').textContent,/1128.*Restart/)
  assert.equal(reports.length,1132)
  assert(require('node:buffer').Buffer.concat(reports.slice(4)).equals(data))
  console.log('PASS hash, version, cancel, bad ACK, all 1128 reports and restart request')
})()`, context).catch(e => {console.error(e);process.exitCode=1})
