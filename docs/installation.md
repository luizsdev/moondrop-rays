# Build, install and roll back RC3

[Button guide](../README.md) · [Readback](readback.md) · [Troubleshooting](#if-something-goes-wrong)

## [Download RC3 for Windows and macOS](https://github.com/luizsdev/moondrop-rays/releases/download/rc3/Rays-RC3-Universal.zip)

Choose **Rays-RC3-Universal.zip** on both platforms. No Python, terminal, compiler or administrator access is required. The older platform-specific ZIPs remain available for existing links.

1. Extract the ZIP and open **Rays-RC3-Universal.html** in desktop **Google Chrome** on Mac or Windows. Microsoft Edge is also an option on Windows. If Safari opens on your Mac, use Finder → Open With → Google Chrome.
2. Wait for **Integrity verified. Ready to connect.** Internet access is required each time. The page downloads official 0.6 directly from MOONDROP and prepares RC3 in memory.
3. Read the [installation guide](#usb-steps-for-both-platforms) before selecting a device. Opening the file does not touch USB. Step 1 enters update mode. Step 3 asks for confirmation before writing.

**Universal ZIP SHA-256** `bdc55833461794662d38c9ca796e339486b98467914e1d247839ad747ad3d0a5`

Only use the standard MOONDROP Rays on 0.6. AG Rays and FreeDSP are unsupported. Save an external copy of your curves before proceeding. No login is required. The browser checks the exact official image, reconstructed firmware and all outgoing reports. If verification fails, stop. Do not disable browser or operating system protections.

## USB steps for both platforms

Remove earphones, lower volume, pause playback, close other HID clients and connect only the target Rays. Keep the cable connected and the page open until the device restarts.

| Step | What to select | What changes |
| --- | --- | --- |
| 1 | MOONDROP Rays | Checks the 0.6 response and immediately requests update mode |
| 2 | The newly appeared USB20 | Opens the bootloader connection |
| 3 | Flash experimental RC3 | Confirmation starts the write |

Wait for **1128 / 1128** replies and for MOONDROP Rays to reappear. This count includes a restart request. It cannot prove a successful boot. Close the page. On macOS, the optional [readback tools](readback.md) can check the record. On Windows, check the active EQ in the Hub after reconnecting. The Hub cannot verify all 476 bytes. Never attempt empty-record recovery from a missing beep or a stale highlight alone. The reported version can still be 0.6.

## If something goes wrong

- **No WebHID or no device** — Check the browser, device model, cable and competing apps before entering update mode. Never select a random USB20 device.
- **Timeout while reading EQ** — Close other clients. Retry only the read. Incomplete output cannot establish a saved preset. If the read remains inconsistent, stop.
- **Missing beep** — Check the EQ and storage first. Muting, unsupported rates, an unavailable output channel or an interrupted tone can all cause silence. Do not raise the volume to compensate.
- **Failed write or lost USB connection during installation** — Save the exact error and reply count. Keep the connection stable. Do not blindly retry, unplug during a write or assume USB20 alone implies recovery. Seek device-specific support.
- **Return to stock** — If the normal device still responds and the official Hub offers the correct update, reinstall the official 0.6 release through the Hub. Expect to recreate your settings. An earlier unit recovered settings persistence this way after RC1. A full RC3 rollback and recovery from a non-enumerating unit have not been demonstrated. The local installer only targets RC3.
