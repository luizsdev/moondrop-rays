# Check the active EQ and the saved pair

The active curve, the persisted settings and the sound reaching the ear are three separate observations. Use the two readers below for the first two. Neither reader measures audio.

## macOS readers

From the repository root, with the existing Apple command-line tools available, compile the two small HID clients. They use report 75 to request data from a single matching interface. They issue no configuration, erase or update commands.

```sh
mkdir -p build
for tool in read_eq read_record; do
  xcrun --sdk macosx clang -Wall -O1 -framework IOKit -framework CoreFoundation \
    "tools/$tool.c" -o "build/$tool" || exit 1
done
```

Close the Hub and other HID clients. Leave only one Rays connected. Use a new file name for each sample to avoid overwriting an earlier capture.

```sh
build/read_eq > build/active.hex && wc -l build/active.hex
build/read_record > build/before.hex && python3 tools/inspect_record.py build/before.hex
```

Both commands should return twelve lines of HID data in their respective files. A nonzero exit or timeout invalidates that capture. Repeat a read in a new file if needed. A consistent result matters more than the Hub highlight.

The EQ file contains the active index, eight band replies in order, preamp, global gain and the index again. With the report ID stripped, each band row holds the band number at byte 4, five coefficient words at bytes 7–26, frequency at 27, Q at 29, gain at 31 and type at 33. Multibyte values are little-endian. Q and gain use 1/256 units. Compare the entire band payload and gains to a known-good capture.

## Prove persistence

After a successful save, wait at least five seconds and take a fresh record capture. Disconnect only when no write is in progress. Wait five seconds, reconnect without opening the Hub or pressing buttons, then capture again.

```sh
build/read_record > build/after.hex && python3 tools/inspect_record.py build/after.hex
```

Compare the printed **476-byte SHA-256** to the capture taken immediately after saving. The inspector checks addresses and the four overlapping bytes in the final two reports. For RAB1 it checks the inner CRC and prints A, B and the saved current curve. The current curve in this report is the last persisted selection. Use the separate EQ reader for the live state. Never flash a settings dump.

## When every byte is FF

A full FF response is consistent with an empty record. It does not prove physical erasure. Only consider this procedure after repeat complete reads, including one following a clean reconnect, show all FF. The digest is `6014b202385aa136291df620d3de009e948cc020d4e215784a34aebb58b3d855`. Stop for partial data, an invalid CRC or intermittent disagreement.

1. Keep your external backup. With the Hub closed, try **+ − +**. The embedded pair should be available even with FF. Switching does not rebuild the record.
2. To attempt rebuilding it, apply **FPS2** in the Hub and close it. Check the active EQ and confirm that storage is still FF. RC3 checks the full live reference internally. Another unit may have different auxiliary fields.
3. **This next gesture writes settings.** Tap **+ + − −** once. Wait at least five seconds without disconnecting. Do not repeat on silence. Read the record.
4. The expected result is A and saved current set to FPS2, with B set to the embedded −3.5 dB curve. The reference digest is `4bb589b2c4ed49bf1eb8c335dbd3061f1fb01beeb196ce638cfeb46703fe2162`. Verify it again after reconnecting before assigning other curves.

This operation cannot restore lost edits or repair hardware. Repeated false FF readings could lead to overwriting valid settings. A failed post-write comparison blocks further saves in that session. Do not cycle power to get around that protection and retry blindly.
