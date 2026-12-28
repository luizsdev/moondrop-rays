# How RC3 works

[Usage](../README.md) · [Validation](testing.md) · [Storage inspection](readback.md)

The host provides power and a configured USB connection. The firmware recognizes taps and changes the live EQ on the device. The Hub supplies a new curve when you want to reassign a slot. The physical gesture commits that assignment.

```mermaid
flowchart TD
    Hub[Hub EQ preview] --> RAM[Active eight-band EQ]
    RAM -->|Save gesture| Check{Record valid?}
    Check -->|Yes| Save[Encode slot and current EQ]
    Check -->|Repeated FF and matching FPS2 save A| Seed[Seed FPS2 and fallback B]
    Check -->|Other invalid data| Stop[Stop without writing]
    Seed --> Write[Native settings write]
    Save --> Write
    Write --> Verify{All 476 bytes match?}
    Verify -->|Yes| Tone[Queue save tone]
    Verify -->|No| Lock[Block further saves this session]
    Switch[Switch gesture] --> Pick[Choose opposite slot or fallback]
    Pick --> RAM
    Pick --> DSP[Apply coefficients and queue switch tone]
```

## Button handling and EQ

[controller.rv](../src/controller.rv) observes the volume button events before the normal handler. The sequence window runs from the first tap and uses up to 300 firmware ticks. Tick duration was not independently calibrated. A middle-button event cancels a partial pattern. The foreground dispatcher consumes the pending action. Volume reports still pass through.

The switch compares the live curve to A, including parameters, gains and index. If it matches A, RC3 selects B. Otherwise it selects A. Identical slots are indistinguishable by this rule. The curve is reconstructed using [fixed-point math](../src/math.rv) and passed through the native DSP path. Saving checks that reconstructed coefficients match the original before committing. Some filter types or noncanonical parameter values will be rejected.

The two embedded profiles are derived from the tested pair. A is the HiFi curve attributed to mzs1121700478, with −1.5 dB preamp. B is a custom curve with −3.5 dB preamp. These are fallback parameters, independent of user edits in the saved pair. The project includes their numerical values so the RC3 binary can be reproduced.

## Settings layout

Offsets are decimal bytes within the 476-byte record observed at logical address `0x80000`. No independent second bank was established.

| Bytes | Purpose |
| --- | --- |
| 0–15 | Outer settings, global gain, compact marker at 12 and current index at 14 |
| 16–19 | ASCII RAB1 |
| 20–85 | Slot A |
| 86–151 | Slot B |
| 152–217 | Saved current curve |
| 218–235 | Reserved area |
| 236–239 | Little-endian CRC32 of bytes 16–235 |
| 240–475 | Remaining settings, including secondary EQ data and preamp at 472 |

Each 66-byte slot stores eight frequencies, Q values and band gains in three 16-byte arrays, eight filter types, then index, preamp, global gain and a four-byte mask. The CRC covers the compact body only. Outer markers and current index and gains are cross-checked separately. A pure EQ preview can stay in RAM while auxiliary changes may still invoke native persistence. Saving a matching slot and matching current record can acknowledge success without another erase.

On an all-FF record, boot leaves the normal default intact. An explicit switch can load the embedded pair after two agreeing reads. Recovery requires an explicit A save, three complete FF comparisons and a reference FPS2 image allowing marker value 1 instead of 2 at offsets 4, 12 and 470. The native save is followed by full readback. Power loss between erase and programming can still destroy the only known copy.

## Audio

[audio.rv](../src/audio.rv) queues one pulse for A or two for B. At 48 and 96 kHz the nominal switch frequency is 1 kHz, doubling for saves. Pulses last 60 ms with a 70 ms gap. At 44.1 kHz the same samples as 48 kHz play more slowly. Peak tone amplitude before native gain is about 1/256 of digital full scale. This is not a sound pressure measurement.

- With playback packets, the renderer adds a ramped tone to both channels using saturating arithmetic before the original gain stage.
- In a pause, the foreground path can request local blocks of 48 stereo frames. It checks stream state, sample rate, gains, channel readiness and the configuration bits used by the stock code. It starts with silence and waits for matching channel 2 completions. The stock warm-up path can require 500 completions. Channel 5 supplies a readiness flag in the model.
- USB playback has priority. The local path can stop on a state change, stale request, mismatched descriptor or missing completion. One submitted block may still finish. Physical timing, host mute behavior and the exact DAC clock remain unmeasured.

## Rebuilding the image

[The assembler](../src/rv.py) emits the small RV32 subset needed by the patch. [The builder](../src/candidate.py) verifies the original instructions at each hook, disjoint output ranges, direct targets, section checksums and final SHA-256. File offsets 0x100–0xFFF and 0xB434–0xBFFF hold the additions. The always-live main frame grows to 512 bytes, including a 384-byte local audio buffer. Address mapping and peripheral roles are inferred from the stock image and observed behavior.

The [universal browser installer](../installer/universal.js) fetches the pinned stock image, reconstructs the two reference tables from that image and applies the patch produced by [universal.py](../universal.py). The browser verifies the resulting image before framing it. The equivalent offline builder [build.py](../build.py) frames two sections at 0x48000000 and 0x48040000 into 256-byte chunks. One handshake, two section descriptors, 1124 data packets and one reset form 1128 padded 512-byte reports. The WebHID client checks the stream digest, device identity, firmware response, sequence, response CRC and data-write status. These integrity checks cannot certify compatibility with an unknown hardware revision.
