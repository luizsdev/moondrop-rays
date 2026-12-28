// Preparation runs before any WebHID request. Never persist the downloaded image.
const patches = @@PATCHES@@
const catalog = 'https://cdn-service.moondroplab.tech/api/v1/ota-configs/all?productUuid=23d46ee2-3926-4c84-8b40-2fc6f08e12f0&appVersion=web-app'
const hosts = ['kaigai.cdn.moondroplab.tech', 'cdn.moondroplab.tech']
const digestOf = async bytes => hex(new Uint8Array(await crypto.subtle.digest('SHA-256', bytes)))

async function download(url, limit) {
  const response = await fetch(url, {
    credentials: 'omit', redirect: 'error', referrerPolicy: 'no-referrer',
    signal: AbortSignal.timeout(45000)
  })
  if (!response.ok) throw Error('Download failed (HTTP ' + response.status + ')')
  const bytes = new Uint8Array(await response.arrayBuffer())
  if (bytes.length > limit) throw Error('Unexpected file size')
  return bytes
}

async function stockImage() {
  log('Checking the standard Rays 0.6 update in the MOONDROP Hub catalog…')
  const list = JSON.parse(new TextDecoder().decode(await download(catalog, 1048576)))
  const matches = list.code === 0 && Array.isArray(list.data) && list.data.filter(x =>
    x?.name === 'Rays 0.6' && x.version === '0.6' && x.status === 1 &&
    x.type === 'CONFIG' && x.isSeparatedVersion === false)
  if (!matches || matches.length !== 1 || typeof matches[0].file !== 'string' ||
      !/^ota-config-file\/[A-Za-z0-9_-]+\.bin$/.test(matches[0].file))
    throw Error('No unique Rays 0.6 update available')
  for (const host of hosts) {
    log('Downloading the official update from ' + host + '…')
    let bytes
    try { bytes = await download('https://' + host + '/' + matches[0].file, 443320) }
    catch { continue }
    if (bytes.length === 443320 && await digestOf(bytes) === '45983c5596012b77f84542b06517ea546ee81d4ac232d5e236a7c12c63d32189')
      return bytes
  }
  throw Error('Could not download and verify the exact 0.6 file. Check Internet access.')
}

async function prepare() {
  if (!navigator.hid || !crypto.subtle) throw Error('Open this file in desktop Chrome on macOS or Windows, or Edge on Windows. WebHID is required.')
  const image = await stockImage()
  log('Verifying RC3 and the USB report stream…')
  // Reconstruct both factory tables in the FPS2 reference from the verified input.
  for (const [p, src] of [[0xb4bc + 16, 0xc1b4], [0xb4bc + 242, 0x13478]]) {
    image.set(image.slice(src + 48, src + 208), p + 4)
    for (let k = 0; k < 3; k++)
      image.set(image.slice(src + 32 - 16*k, src + 48 - 16*k), p + 164 + 16*k)
  }
  for (const [offset, encoded] of patches)
    image.set(Uint8Array.from(atob(encoded), c => c.charCodeAt(0)), offset)
  if (await digestOf(image) !== '7acd687994db259bd309f0538a2fa7cfba0a5b873e468c2b3128811d54b3639e')
    throw Error('Unexpected RC3 firmware hash')

  let sequence = 0
  function add(cmd, body = new Uint8Array(), flag = 0) {
    const packet = data.subarray(sequence*512, (sequence+1)*512)
    const view = new DataView(packet.buffer, packet.byteOffset, packet.length)
    packet.set([66,85,88,88,cmd,1,sequence++ & 255,flag])
    view.setUint16(8, body.length, true)
    view.setUint32(10, crc32(packet.subarray(0,10)), true)
    if (body.length) {
      packet.set(body, 14)
      view.setUint32(14 + body.length, crc32(body), true)
    }
  }
  add(16, undefined, 1)
  for (const [start, size] of [[0,106436],[262144,181176]]) {
    const args = new DataView(new ArrayBuffer(16))
    args.setUint32(0, 0x48000000 + start, true)
    args.setUint32(4, size, true)
    args.setUint32(8, 256, true)
    add(32, new Uint8Array(args.buffer))
    for (let i=0; i<size; i+=256)
      add(33, image.subarray(start+i, start+Math.min(i+256,size)))
  }
  add(36)
  if (sequence !== 1128) throw Error('Wrong report count')
  await check()
}
