const fs = require('node:fs')
const vm = require('node:vm')
const assert = require('node:assert/strict')
const source = fs.readFileSync('build/Install.html','utf8').split('<script>')[1].split('</script>')[0]
const mock = fs.readFileSync('tests/mock.js','utf8')
const context = {Buffer, assert, require, crypto:require('node:crypto').webcrypto, console, atob, setTimeout, clearTimeout, Uint8Array, DataView}
vm.runInNewContext(mock + '\n' + source + '\n' + `;(async()=>{
  await ready
  const ui = id => document.getElementById(id)
  const click = async id => {assert(!ui(id).disabled); await ui(id).onclick()}
  assert.equal(reports.length,0)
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
