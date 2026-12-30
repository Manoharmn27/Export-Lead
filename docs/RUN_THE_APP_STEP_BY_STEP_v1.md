# Run the sampler app, step by step

`RATIFIED-PHASE1` · build p3.0 · 14 Dec 2026

This file tells you how to start the build on your laptop, how to use it on your
phone, and how to read the result. Read it once from top to bottom with the phone
in your hand.

## 1 · Where each part runs

| Part | Runs on | What you do there |
|---|---|---|
| The gate, the checks, the hashes | your **laptop** | start one Python command |
| The screen you touch | **phone and laptop** | open one web address |
| Camera, sample hash, signature | **phone browser** | tap the buttons |

The phone runs no Python. The phone loads a web page from your laptop and that
page does its own work inside the browser. The laptop and the phone must be on
the same Wi-Fi.

## 2 · Before you start

1. Python is installed on the laptop. Check: open a terminal and type
   `python --version`. The answer must start with `Python 3`.
2. Chrome is installed. The browser runs the page. Any current phone browser works.
3. The project folder is `C:\Manu\Invictus`.
4. Your phone and the laptop are on the same Wi-Fi network.

## 3 · Step 1, on the laptop: start the gate

1. Open `C:\Manu\Invictus`.
2. Double-click **`run_gate.cmd`**.
3. A black window opens and stays open. On the first run it writes the signing keys
   to `C:\Manu\Invictus\keys\keyring.json`. It then prints a line like this:

   ```
   open this on the laptop and on the phone :
     http://192.168.1.105:8088/app
   ```

4. Write that address down. The numbers change when you change Wi-Fi, so read it
   again each time.
5. If Windows asks about the firewall, click **Allow** for **private networks**.
   If you click Block, the phone cannot reach the laptop.

Same thing from a terminal, if you like that better:

```bash
cd /c/Manu/Invictus
python -m app.keyring init --dir keys
python -m app.api --port 8088 --host 192.168.1.105 --keyring keys/keyring.json
```

The first command is for the first run only. It refuses to overwrite your keys,
because those keys are the identity of the gate.

## 4 · Step 2, on the laptop: open the page

1. Open Chrome on the laptop.
2. Type the printed address: `http://192.168.1.105:8088/app`.
3. You see three tabs: **Sample**, **COA desk**, **Verify**.

## 5 · Step 3, on the phone: pair the phone

1. Connect the phone to the same Wi-Fi as the laptop.
2. Open the printed address in the phone browser.
3. In card **0 · This phone**, keep the label, then tap **Pair this phone**.
4. Wait for the line `paired · KEY-DEV-… · device … · key matches`.

Pair once per phone. Pairing gives the phone its own key and the transfer code.
The gate keeps only the public half.

## 6 · Step 4: register the lot

1. In card **1 · The lot**, type the lot id, for example `LOT-TURM-01`.
2. Type the supplier name, the quantity in tonnes, the quantity on the order,
   the number of bags, and the production date.
3. Tap **Register this lot**. The line under the button turns to a lot hash.

Use a new lot id for each new sample. The same lot id twice is refused, because a
lot is written once.

## 7 · Step 5: fix the plan

1. In card **2 · The plan**, keep the sampler id and the accreditation ref.
2. Set the jar mass and the number of increments per jar.
3. Tap **Fix the plan**.

The plan is fixed before the first bag opens. After this step the three jars are
named: buyer, lab, reference. You cannot change the plan later.

## 8 · Step 6: take the sample, with the turmeric in front of you

Do this in the order below, and do not open a bag before its seal photo exists.

1. Go to card **3 · Take the sample**.
2. Start with jar one. Tap **Photograph the closed seal**. The phone camera opens.
   Take the photo of the **closed** seal, so that the seal number is readable.
3. Type the seal number that is printed on that seal.
4. Do the same for jar two and jar three.
5. If the fields for latitude, longitude and accuracy appear, the page cannot read
   the location. Type the coordinates from a second device, or leave them and go
   on. The receipt then says `typed by hand`.
6. Look at **Time on this phone, UTC**. This is the clock that will be used.
7. Tap **Seal all three jars and send the hashes**.

The phone makes the hash of each photo, signs three envelopes with its own key and
sends them. The photos stay on the phone. Only the fingerprints leave the phone.

## 9 · Step 7: read the receipt

Card **4 · Receipt from the gate** appears. It shows the root hash of the sample,
the three seals, the location, the time and the key. The root hash was minted at
the gate, not on the phone.

1. Read the root hash out into your sample book, or screenshot the card.
2. Keep the three photos on the phone until the file is complete.

## 10 · Step 8: the certificate, at the desk

1. Open the **COA desk** tab on the laptop, where the file is easier to type.
2. Type the lot id.
3. Photograph the certificate, or choose its PDF file.
4. Type the seal number printed on the certificate. It must be one of the three
   seals from the sample steps.
5. Type the two values and the two limits, and the clearance date.
6. Tap **Send certificate and run the gate**.

The gate reads the certificate file twice and compares the two reads. Then it runs
the later stages and gives one token of sixteen hex characters. The token is also
written to `C:\Manu\Invictus\out\<token>.json`.

The two limits on this screen are a stand-in. A real pilot takes them from a signed
pack. Nothing here is signed for a real lot.

## 11 · Step 9: check the result

1. Open the **Verify** tab.
2. Type the token.
3. Tap **Check it**.

You see the claim, the root hash, and the list of checks with the count of failures.
A good build shows every check with `ok` and no failures. The same check runs with
no network, from the command line:

```bash
python -m app.verify out/<token>.json
```

Exit code 0 means the bundle passes. Exit code 1 means a check failed. Exit code 2
means the file could not be read.

## 12 · Step 10: stop and start again

1. Close the black window, or press `Ctrl+C` in it. The gate stops.
2. Start `run_gate.cmd` again. The keys stay, because they are in `keys\keyring.json`.
3. The lots in memory are gone after a stop. A bundle that reached the last step
   stays in `out\<token>.json` and can still be verified.

## 13 · If something goes wrong

| What you see | What it means | What to do |
|---|---|---|
| The phone shows that the gate cannot be reached | Phone and laptop are on different networks, or the black window is closed, or the firewall blocked it | Put both on one Wi-Fi. Start `run_gate.cmd` again. Allow the firewall on private networks. |
| The address does not open on the phone | The laptop address changed | Read the new address in the black window |
| `LOT_EXISTS` | The lot id was already used | Use a new lot id, for example `LOT-TURM-02` |
| `PLAN_AUTHOR_MISMATCH` | The sampler id on the plan is not the paired phone | Pair the phone, then type the sampler id that the gate shows |
| `STAGE_OUT_OF_ORDER` | A step was skipped | Do the steps in the order of this file |
| `DEVICE_SIGNATURE_INVALID` | The envelope was signed with another key | Pair this phone again and take the sample again |
| No latitude and longitude fields | The page cannot read the location over plain http | Type the coordinates, or serve the page over https |
| The camera does not open | The browser asked first | Choose the camera in the picker. Allow the camera for this page. |

## 14 · What this build does not do

Write these limits in any report you send. They are true today.

- The pack is a demo pack. A real one needs the three signed packs, which are not
  minted yet.
- The timestamp anchor is a local key, not a public time authority.
- The certificate bytes reach the gate, but no locked store holds them yet.
- The phone keeps its key in the page storage, not in a phone chip.
- The location typed by hand is recorded as typed text, and it says so.
- The gate signs nothing for a real lot, clears no hold and releases no funds.

## 15 · Appendix: what you may send to NRG, and how

`PROPOSAL`

Yes, you can show this to NRG in the Netherlands. Send it as a working local build.
Three rules keep the note honest:

1. Say that the build runs on one laptop and one phone, with your own sample. Do not
   say it runs in a supply chain.
2. List the limits from section 14, word for word. A reviewer trusts a note with
   limits more than a note without them.
3. Do not use the words safe, certified, approved, guaranteed, tamper-proof, or any
   percentage. Do not write that a regulator accepts it. Nobody has agreed to that.

A short note you can send with the PDF of this file and the two screenshots:

> **Subject: order rejection at the border, a working copy for your review**
>
> Dear NRG team,
>
> We want to talk about rejected orders. A buyer tests a sample, the result is good,
> and the order is placed. Months later the goods reach the border, and the lab there
> finds a residue above the limit, or a certificate that does not describe the bags
> in front of it. The container is held, sent back or destroyed.
>
> We think the weak point is the link between the goods and the certificate. We built
> a small working copy of a sample record system that ties the two together, and we
> would like your review of the method.
>
> What it does: a sampler photographs the closed seal of each jar on a phone. The
> phone makes a fingerprint of each photo and signs it with a key that belongs to
> that phone. The gate, on a laptop, mints one root hash for the sample. Later a
> certificate is read twice and linked to the same seals. The result is one file
> with a claim, and anyone can re-check that file with no network.
>
> What it does not do: it is not in use, no lot has been signed, and the rule packs
> and the time stamps are stand-ins in this copy. Section 14 of the attached file
> lists every limit.
>
> We can show the build in a short call, and we can run it again on a sample of your
> choice.
>
> [your name], Invictus-Core, Bengaluru

Before you send, fill in your name and the date, and attach the PDF and two
screenshots of the app. Ask NRG which sample type interests them, so the next run
uses their case and not ours.
