# P3 · Sampler app

The phone app is built. It runs in the phone browser, from the gate itself. It
needs no store, no account and no network except the gate.

## What it does

| Step | Who does it | What is written |
|---|---|---|
| Pair the phone | you, once | a new device key. The seed stays on the phone. |
| Register the lot | you | lot id, supplier, quantities, production record |
| Fix the plan | you | three jars, increments, jar mass. Fixed before the first bag opens. |
| Photograph the seal | you, three times | the photo stays on the phone; only its SHA-256 goes out |
| Sign each envelope | the phone | Ed25519 with the device key |
| Mint the root hash | the gate | one H0 for the lot, anchored |
| COA desk | the desk | custody links, certificate read twice, pack, verdict, bundle |
| Verify | anyone | 16 checks, offline, plus a token to hand over |

## Run it

```bash
python -m app.keyring init --dir keys                     # once, keep offline
python -m app.api --port 8088 --keyring keys/keyring.json
```

On this computer: open `http://127.0.0.1:8088/app`.

On a phone on the same Wi-Fi: open `http://<this-computer-lan-ip>:8088/app`.

## What the phone can and cannot do over plain http

- **Photo:** works. The camera opens through the file picker. The hash is made
  in the page with plain JavaScript, so no browser crypto is needed.
- **Location:** plain http blocks it. The app then shows three fields, and you
  type the coordinates from a second device. The receipt marks the location as
  "typed by hand", and the gate records that text as given. For a real pilot,
  serve the page over https so the fix comes from the phone.
- **Signature:** works. The page signs with the paired key, and the gate checks
  the signature. A wrong key is refused at stage 3 with `DEVICE_SIGNATURE_INVALID`.

## The file list

```
app/web/index.html            three screens: Sample, COA desk, Verify
app/web/app.js                camera, hash, sign, send, receipt
app/web/phone.js              canonical json, message bytes, sign, api
app/web/sha256.js             SHA-256 in plain JavaScript
app/web/tweetnacl.js          Ed25519 and SHA-512, MIT, vendored
app/web/style.css             dark, large targets, phone first
app/web/sw.js                 shell cache; the gate is never cached
app/web/manifest.webmanifest  add to home screen
```

## Checks that ran

```bash
node tools/checksum.mjs > out/phone.json && PYTHONPATH=. python tools/check_crypto.py out/phone.json
node tools/phone_sim.mjs --base http://127.0.0.1:8088
```

- Phone SHA-256 equals `hashlib.sha256`, five inputs.
- Phone canonical JSON equals `app/canon.py`, byte for byte.
- A phone signature verifies at the gate with the published key.
- One lot walked with the phone code: H0 minted, verdict PASS, 16 verifier
  checks, token served back.

## What is still stand-in

- The pack is a demo pack. A real one needs `D-1`, `D-2`, `D-3`.
- The timestamp anchor is a local key, not an RFC 3161 authority.
- The certificate bytes go to the gate, but no object-lock bucket holds them.
- The pairing hands the seed to the phone in the clear. A production phone keeps
  the key in its secure element and never sends it anywhere.

This build shows the method with a real sample in your hand. It signs nothing for
a real lot, clears no hold, and releases no funds.
