# Evidence and reproducibility

[Installation](installation.md) · [Inspect a device](readback.md) · [Implementation](design.md)

## Physical RC3 session

One standard Rays was manually updated from RC2.2 on macOS. The device returned over USB. Six distinct 40-byte samples matched RC3 and differed from both the stock and RC2.2 images. This was a sampled identification, not full flash verification.

| Step | EQ readback | Settings | Listener report |
| --- | --- | --- | --- |
| After installation | Default, 8/8 | Two complete FF reads | — |
| First switch | HiFi, 8/8, −1.5 dB | FF | One beep |
| Second switch | Custom B, 8/8, −3.5 dB | FF | Two beeps |
| First physical reconnect | Default, 8/8 | FF | — |
| Hub preview | FPS2, 8/8 | FF | — |
| Save A | FPS2, 8/8 | RAB1, exact 476-byte match | One beep |
| Second physical reconnect | FPS2, 8/8 | Identical record and valid CRC | — |
| Two more switches | Final FPS2, 8/8 | Unchanged | Two beeps, then one |

No EQ read was taken between the final two gestures. B's stored bytes were checked. A fresh B assignment and its save tone were tested in the model only. Several read requests timed out. Repeating the reads succeeded. No failed write was retried during this session.

Playback was paused. Nearby macOS snapshots showed alternate setting zero and no active endpoints on both streaming interfaces. There was no continuous USB capture during the gestures. The listener report supports paused feedback. It does not establish the exact audio path or acoustic response. No phone, microphone, endurance or hardware mute test was performed.

Earlier RC1 and RC2.1 sessions showed loss of the settings record. RC2.2 added a fallback pair. RC3 added audible feedback and gated recovery. One successful recovery does not establish that the original failure has been eliminated.

## Offline checks

For maintainers only, obtain the exact 443,320-byte official 0.6 update as `stock.bin` in the repository root. Its SHA-256 must be `45983c5596012b77f84542b06517ea546ee81d4ac232d5e236a7c12c63d32189`. Alternatively, run `python3 -B fetch.py` to obtain it from the Hub and run the local build. Keep generated firmware files private. Python uses only its standard library. The optional installer test uses Node.js 22 or newer with built-in Web Crypto and zlib CRC32. Run from the repository root.

```sh
python3 -B build.py
python3 -B src/verify_rc3.py --preview
cmp build/tones.wav assets/rc3-tones.wav
node tests/installer.js
```

The Python harness executes the generated words using a subset interpreter. It checks gesture timing, wraparound, A/B encoding, interrupted saves, short reads, CRC rejection, repeated boots, cold and warm audio paths, USB resume, rate changes, headroom and stereo samples at 44.1, 48 and 96 kHz. Peripheral timing, external storage calls, part of the DSP, and two vendor instructions are modeled. Test output is not a hardware measurement.

The English installer test uses fake devices in memory. It exercises refusal of an incorrect version, cancellation, corrupted data, a bad acknowledgement, and a full transfer. The SHA-256 of the concatenated padded outgoing reports is `9b8dbf4050c89472e9236c7196381ccba2a95fd481eca63b86673dcb3b58705d`. The physical session used the earlier local installer with that same stream. The published English client has not itself been used to flash hardware.

The [simulated WAV](../assets/rc3-tones.wav) plays switch A, switch B, save A and save B in that order. It is deliberately quiet. Do not raise system volume to calibrate the earphones against it.

## Universal browser package

End users need only the universal ZIP, a current WebHID-capable desktop browser and Internet access. The following commands are for maintainers with the pinned stock.bin and the development tools above.

```sh
python3 -B universal.py
node tests/installer.js --universal
node tests/installer.js --universal --live
```

The offline test covers a duplicate catalog entry, a malformed file path, a corrupted stock image, fallback to the second CDN and simulated USB responses. The live variant downloads from MOONDROP but still uses simulated HID. The local HTML also reached the verified, ready-to-connect state in headless Chrome on macOS. No physical Windows flash or Edge session was performed. The published installer contains only patch data and reconstructs the factory tables from the verified download. Both the final image and the complete report stream must match the RC3 hashes before the first button becomes available.
