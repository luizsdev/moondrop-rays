'use strict'
const data = Uint8Array.from(atob('@@DATA@@'), c => c.charCodeAt(0))
const hex = bytes => Array.from(bytes, b => b.toString(16).padStart(2, '0')).join('')
const delay = ms => new Promise(resolve => setTimeout(resolve, ms))
const element = id => document.getElementById(id)
const log = message => { element('log').textContent = message }
let boot

async function check() {
  const digest = hex(new Uint8Array(await crypto.subtle.digest('SHA-256', data)))
  if (data.length !== 1128 * 512 || digest !== '9b8dbf4050c89472e9236c7196381ccba2a95fd481eca63b86673dcb3b58705d')
    throw Error('Report stream integrity check failed')
}

function action(id, run) {
  const button = element(id)
  button.disabled = false
  button.onclick = async () => {
    button.disabled = true
    try { await run() }
    catch (error) {
      log('Stopped at ' + id + ' · ' + error + '. Record this message. Do not unplug or retry a failed write.')
      if (id !== 'flash') button.disabled = false
    }
  }
}

async function select(vendorId, productId, name) {
  const devices = await navigator.hid.requestDevice({filters: [{vendorId, productId}]})
  const hasReport = c => c.outputReports?.some(r => r.reportId === 75) || c.children?.some(hasReport)
  const d = devices.find(d => d.vendorId === vendorId && d.productId === productId &&
    d.productName === name && (name === 'USB20' || d.collections.some(hasReport)))
  if (!d) throw Error('Select only ' + name)
  await d.open()
  return d
}

function query(d, id, bytes) {
  return new Promise((resolve, reject) => {
    function clean() {
      clearTimeout(timer)
      d.removeEventListener('inputreport', receive)
    }
    function receive(event) {
      if (event.reportId !== id) return
      clean()
      const view = event.data
      resolve(new Uint8Array(view.buffer, view.byteOffset, view.byteLength))
    }
    const timer = setTimeout(() => { clean(); reject(Error('HID timeout')) }, 8000)
    d.addEventListener('inputreport', receive)
    d.sendReport(id, bytes).catch(error => { clean(); reject(error) })
  })
}

async function enter() {
  const d = await select(13784, 283, 'MOONDROP Rays')
  const request = new Uint8Array(63)
  request.set([128, 12, 0])
  const response = await query(d, 75, request)
  if (hex(response.slice(0, 7)) !== '800c00302e3600') throw Error('Unexpected firmware version')
  request.set([1, 255, 0])
  await d.sendReport(75, request)
  log('Rays reported 0.6. Wait for USB20 to appear.')
  action('pair', async () => {
    boot = await select(1638, 2184, 'USB20')
    log('USB20 connected. Waiting for confirmation.')
    action('flash', flash)
  })
}

function crc32(bytes) {
  let crc = -1
  for (const b of bytes) {
    crc ^= b
    for (let i = 0; i < 8; i++) crc = (crc >>> 1) ^ ((crc & 1) ? 0xedb88320 : 0)
  }
  return ~crc >>> 0
}

async function flash() {
  if (!confirm('Flash experimental RC3? Remove earphones. Settings may be lost and the device may fail to start. Keep the cable connected.')) {
    action('flash', flash)
    return
  }
  await check()
  await delay(300)
  for (let offset = 0; offset < data.length; offset += 512) {
    const frame = data.slice(offset, offset + 512)
    const reply = await query(boot, 0, frame)
    const count = offset / 512 + 1
    if (reply.length !== 512 || hex(reply.slice(0, 4)) !== '42555858' ||
        reply[4] !== frame[4] || reply[5] !== 2 || reply[6] !== frame[6] || reply[7] !== 0 ||
        new DataView(reply.buffer, reply.byteOffset).getUint32(10, true) !== crc32(reply.slice(0, 10)) ||
        (frame[4] === 33 && reply[14] !== 0)) throw Error('Invalid reply at report ' + count)
    log(count + ' / 1128 replies · Keep the cable connected')
    if (frame[4] === 16) await delay(300)
    if (frame[4] === 33 && [32, 36].includes(data[offset + 512 + 4])) await delay(200)
  }
  log('1128 / 1128 replies. Restart requested. Wait for Rays to reappear, then check EQ and storage before saving.')
}
const ready = check().then(() => {
  if (!navigator.hid) throw Error('WebHID unavailable. Use desktop Chrome on localhost.')
  log('Integrity verified. Ready to connect.')
  action('enter', enter)
}).catch(error => log(String(error)))
