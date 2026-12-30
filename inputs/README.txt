INVICTUS-CORE · INPUTS FOR MANOHAR
Put files in this folder. I read this folder. Date: 23 December 2026.

A · DECISIONS
  Fill inputs/OD_ANSWERS.md. One line each. The row ids come from
  governance/OD_REGISTER.md. The handbook's old numbers (OD-12, 14, 15, 16,
  18, 19) were never issued. Do not use them.

B · DATA FILES (put them in the sub-folders below)
  inputs/leads/       Buyer rows, CSV or Excel. One row per buyer.
                      Fields: company, country, port, HS line, shipments in
                      12 months, website, contact role, lane (A or B).
                      Remove price and unit-value columns before saving.
                      Also: the TDB export if allowed.

  inputs/lab/         One NABL lab report, plus one Spices Board analytical
                      report and official certificate (PDF or photo).
                      Mark which lot and sample seal they belong to.

  inputs/lc/          L/C or terms: expiry date, latest shipment date,
                      payment terms, bill of lading date, LEO date.
                      A photo or plain text is fine. Mask the price if you
                      want. Do not put bank account numbers here.

  inputs/sanctions/   One official sanctions list file (CSV or XML), or a
                      text file that names the list and link to use.

  inputs/rules/       Spices Board circular (PDF) with the pesticide list
                      and limits. In a text file: circular number, date.
                      Also any newer circular you find.

C · SPICES BOARD CALL
  inputs/spices_board_call.txt
  Date, who you spoke to, answers: registration time, testing time, fees,
  exact certificate name, exporter of record (name and CRES number).

D · NODE KEYS (no action now)
  Phase 1 adds a small command. Each member makes one key on their own
  machine and shares only the public part. Test keys stand in until then.
  Never send a private key in chat, mail or a shared folder.

E · PRIVATE FILES
  Do not put bank account numbers, L/C full text with account data, or
  private keys in this folder. Give only the dates and terms.
