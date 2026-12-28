# Build, install and roll back RC3

[Button guide](../README.md) · [Readback](readback.md) · [Troubleshooting](#if-something-goes-wrong)

## Automatic preparation

Download [Rays-RC3-Setup.zip](https://github.com/luizsdev/moondrop-rays/releases/download/rc3/Rays-RC3-Setup.zip). Extract the entire folder. On macOS with Python 3, curl and Chrome, open **Prepare.command** or run `zsh Prepare.command` from that directory after reviewing the scripts. Do not bypass system protections. For a terminal-only build, run `python3 -B fetch.py`. Neither preparation method sends device commands. Read the precautions below before step 1 in Chrome.

[fetch.py](../fetch.py) requests the standard Rays catalog from the public MOONDROP Hub service. It accepts only one enabled, non-separated Rays 0.6 entry, downloads from a fixed MOONDROP CDN host and verifies both size and SHA-256 before saving stock.bin. It never selects a newer firmware automatically. No credentials, serial number or USB device are needed. The first run needs Internet access. If the vendor removes the file or changes its contents, preparation stops. An existing mismatched stock.bin is left untouched.

If preparation succeeds, skip the manual build and go to [installation](#install-on-macos). Keep your generated files private.

## Before touching USB

Use the **standard MOONDROP Rays**. AG Rays, FreeDSP and other models are outside the tested scope. The local workflow targets macOS with Python 3, desktop Google Chrome with WebHID and a direct USB connection. The optional readers use Apple's existing command-line tools. Do not install anything just to run the assembler if Python 3 is already available.

1. Export or write down the settings and curves you want to keep. [Capture the current record](readback.md) if possible. The record is a comparison copy, not a firmware image.
2. For a manual offline build only, obtain your own official 0.6 update file from a source you trust. A version string alone cannot establish a match. The Hub may offer to install a version without supplying a standalone file. If you cannot obtain the matching file, stop here.
3. Download the repository ZIP and extract it, or clone it. In Terminal, change to the extracted directory. Put the official file there as `stock.bin`. Do not use an earlier modified build as input.

```sh
shasum -a 256 stock.bin
python3 -B build.py
shasum -a 256 build/Rays-RC3.bin
```

| File | Bytes | Required SHA-256 |
| --- | ---: | --- |
| stock.bin | 443320 | `45983c5596012b77f84542b06517ea546ee81d4ac232d5e236a7c12c63d32189` |
| build/Rays-RC3.bin | 443320 | `7acd687994db259bd309f0538a2fa7cfba0a5b873e468c2b3128811d54b3639e` |

Stop on an error or mismatch. A failed build may leave files from an earlier run. Keep Python assertions enabled. The builder also verifies the entire outgoing stream against a digest of the original RC3 installer reports. The generated HTML embeds those reports. Keep the build folder private.

## Install on macOS

Remove the earphones, pause audio and lower the volume. Close the Hub, Ardia and any other HID client. Use stable power. Disconnect other Rays or USB20 devices. Avoid sleep, reloading the page and moving the cable during the update.

```sh
zsh build/Open.command
```

The launcher serves only the generated page on a random loopback port and exits after one successful request or a timeout. Opening the page does not send HID commands.

| Step | What to select | What changes |
| --- | --- | --- |
| 1 | MOONDROP Rays | Checks the 0.6 response and immediately requests update mode |
| 2 | The newly appeared USB20 | Opens the bootloader connection |
| 3 | Flash experimental RC3 | Confirmation starts the write |

Wait for **1128 / 1128** replies and for MOONDROP Rays to reappear. This count includes a restart request. It cannot prove a successful boot. Close the page and [verify the record](readback.md) before any save gesture. The reported version can still be 0.6.

## If something goes wrong

- **No WebHID or no device** — Check the browser, device model, cable and competing apps before entering update mode. Never select a random USB20 device.
- **Timeout while reading EQ** — Close other clients. Retry only the read. Incomplete output cannot establish a saved preset. If the read remains inconsistent, stop.
- **Missing beep** — Check the EQ and storage first. Muting, unsupported rates, an unavailable output channel or an interrupted tone can all cause silence. Do not raise the volume to compensate.
- **Failed write or lost USB connection during installation** — Save the exact error and reply count. Keep the connection stable. Do not blindly retry, unplug during a write or assume USB20 alone implies recovery. Seek device-specific support.
- **Return to stock** — If the normal device still responds and the official Hub offers the correct update, reinstall the official 0.6 release through the Hub. Expect to recreate your settings. An earlier unit recovered settings persistence this way after RC1. A full RC3 rollback and recovery from a non-enumerating unit have not been demonstrated. The local installer only targets RC3.
