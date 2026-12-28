# MOONDROP Rays · A/B

**Two EQ presets, three taps, no companion app during playback.** Choose a curve in [MOONDROP Hub](https://hub.moondroplab.tech/), save it to a slot with the physical volume buttons, then switch with **+ − +**. One beep means A. Two mean B.

[Install RC3](docs/installation.md) · [Check your presets](docs/readback.md) · [How it works](docs/design.md) · [Test results](docs/testing.md) · [Download the simulated tones](assets/rc3-tones.wav)

> [!WARNING]
> **Experimental, unofficial firmware for the standard MOONDROP Rays on 0.6.** Tested on one unit. A failed write can erase settings or prevent startup. There is no demonstrated recovery if the device stops appearing over USB. Remove the earphones before flashing or testing tones. Keep a separate copy of every curve you care about.

## [Download RC3 for Windows and macOS](https://github.com/luizsdev/moondrop-rays/releases/download/rc3/Rays-RC3-Universal.zip)

Choose **Rays-RC3-Universal.zip** on both platforms. No Python, terminal, compiler or administrator access is required. The older platform-specific ZIPs remain available for existing links.

1. Extract the ZIP and open **Rays-RC3-Universal.html** in desktop **Google Chrome** on Mac or Windows. Microsoft Edge is also an option on Windows. If Safari opens on your Mac, use Finder → Open With → Google Chrome.
2. Wait for **Integrity verified. Ready to connect.** Internet access is required each time. The page downloads official 0.6 directly from MOONDROP and prepares RC3 in memory.
3. Read the [installation guide](docs/installation.md) before selecting a device. Opening the file does not touch USB. Step 1 enters update mode. Step 3 asks for confirmation before writing.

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

## Development

See [reproducibility and tests](docs/testing.md) for the optional Python build, the USB simulator and browser package generation. The universal installer needs no development tools. Its ZIP contains a patch and instructions. The complete firmware is assembled on your computer.
