# MOONDROP Rays · A/B

**Two EQ presets, three taps, no companion app during playback.** Choose a curve in [MOONDROP Hub](https://hub.moondroplab.tech/), save it to a slot with the physical volume buttons, then switch with **+ − +**. One beep means A. Two mean B.

[Install RC3](docs/installation.md) · [Check your presets](docs/readback.md) · [How it works](docs/design.md) · [Test results](docs/testing.md) · [Download the simulated tones](assets/rc3-tones.wav)

> [!WARNING]
> **Experimental, unofficial firmware for the standard MOONDROP Rays on 0.6.** Tested on one unit. A failed write can erase settings or prevent startup. There is no demonstrated recovery if the device stops appearing over USB. Remove the earphones before flashing or testing tones. Keep a separate copy of every curve you care about.

## Download RC3

| Platform | Download | Start here |
| --- | --- | --- |
| Windows 10/11 | [Windows ZIP](https://github.com/luizsdev/moondrop-rays/releases/download/rc3/Rays-RC3-Windows.zip) | Extract all, then double-click **Rays-RC3-Windows.html** in Edge or Chrome. No Python required. |
| macOS | [macOS setup ZIP](https://github.com/luizsdev/moondrop-rays/releases/download/rc3/Rays-RC3-Setup.zip) | Extract, then open **Prepare.command** with Python 3, curl and Chrome available. |

Both installers fetch the exact 0.6 file directly from MOONDROP and verify it before preparing RC3. The Windows page runs in browser memory and requires Internet access on each launch. Opening the page does not change the device. **Step 1 enters update mode.** Read the [installation guide](docs/installation.md) first. The Windows version has passed browser preparation and simulated USB tests. A physical Windows installation remains unverified.

## Button guide

| Tap in order | Action | Feedback |
| --- | --- | --- |
| **+ − +** | Switch between the two slots | One lower beep for A, two for B |
| **+ + − −** | Save the current EQ to A | One higher beep |
| **− − + +** | Save the current EQ to B | Two higher beeps |

Tap quickly and release between presses. Leave a few seconds between gestures. Ordinary volume events still reach the host, so each switch can raise the volume by one step. Check volume before listening.

## Save your first pair

1. [Install and verify RC3](docs/installation.md). Check the settings record first. If all 476 bytes read as FF, follow the [empty-record procedure](docs/readback.md#when-every-byte-is-ff) before trying to save a custom pair.
2. In the Hub, apply the first EQ. Close the Hub. Tap **+ + − −** once. Wait five seconds with the cable connected. Check A before continuing.
3. Apply a different EQ, close the Hub, then tap **− − + +** once. Wait five seconds and check both slots.
4. Unplug and reconnect. Leave the Hub closed. Check the saved pair, then tap **+ − +** to switch. If the current EQ matches neither slot, the first switch selects A.

The Hub can show an old selection after a physical switch. Two custom curves can also share index 7. Compare all eight bands and the gains. A switch changes the active EQ in RAM. Reconnecting restores the last saved current EQ, which may differ from the last one you heard.

## What has actually worked?

On one Mac-connected Rays, both fallback curves matched eight out of eight bands. The listener heard one and two beeps with playback paused. A save restored a previously empty settings record, and all 476 bytes matched after unplugging and reconnecting. The device returned to FPS2 after another pair of switches.

The listening report is subjective. No acoustic response, exact DAC clock, continuous absence of USB packets or phone compatibility was measured. The new English installer was tested against a simulated HID device. Its firmware and outgoing update reports match the earlier installation byte for byte. [Read the evidence and limits](docs/testing.md).

## [Download the macOS setup ZIP](https://github.com/luizsdev/moondrop-rays/releases/download/rc3/Rays-RC3-Setup.zip)

Extract the ZIP first. On macOS with Python 3, curl and Chrome, run **Prepare.command** from the extracted folder. It fetches the exact 0.6 update directly from MOONDROP, verifies its hash, builds RC3 locally and opens the installer. Read the [installation guide](docs/installation.md) before selecting the device. Flashing requires manual confirmation.

To prepare the files without opening Chrome, run `python3 -B fetch.py` from the extracted directory. No login, USB connection, Python packages or compiler are needed for preparation. A verified local stock.bin is reused offline.

## Manual offline build

Supply your own exact official 0.6 firmware as `stock.bin` in this directory. The build uses Python 3 and its standard library. It checks the input, generates the patch, and prepares the local installer without accessing USB.

```sh
python3 -B build.py
```

Read the [installation and rollback guide](docs/installation.md) before opening the generated launcher. The release ZIPs contain no complete vendor firmware, modified firmware image or device dumps. The emergency EQ parameters are part of the source. This project is independent of MOONDROP.
