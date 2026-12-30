INVICTUS GATE - 9-STAGE ADJUDICATION APP (p3.0)
================================================

What this is
  One local app: a Python gate server plus web pages.
  /app                    sampler page (lot, plan, seals, COA desk, verify)
  /app/pipeline.html      9-stage console (one panel per stage, run all, refusal tests)

What you need
  - Python 3 (3.10 or newer)
  - The package cryptography (run: python -m pip install -r requirements.txt)

Run on Windows
  1. Unzip this folder.
  2. Double-click run_gate.cmd.
     The first run installs cryptography if missing and makes keys\keyring.json.
  3. Open the printed links:
       http://<LAN-IP>:8088/app
       http://<LAN-IP>:8088/app/pipeline.html
     On the same laptop use 127.0.0.1 instead of <LAN-IP>.

Run by hand (any system)
  python -m app.keyring init --dir keys
  python -m app.api --port 8088 --host 127.0.0.1 --keyring keys/keyring.json
  then open http://127.0.0.1:8088/app/pipeline.html

Check the core without the server
  python -m app.demo
  python -m unittest discover -s tests

Files
  app/             gate engine, API, offline verifier, web pages
  run_gate.cmd     one-click start on Windows
  requirements.txt
  tests/           fail-closed tests for the nine stages

Keep private
  keys/keyring.json holds the signing seeds. It is made on first run.
  Do not share it and do not commit it.

Limits of this build
  - It runs on test keys made on this machine.
  - Limits in the pages are stand-in demo values, not legal limits.
  - Lots stay in memory; a server stop clears them.
  - The rule pack signature and the Deputy designation are open decisions.
  - It signs nothing for a real lot, clears no hold and releases no funds.
