# Agent Guidelines

General principles for AI agents (and contributors) working on this codebase.
These are about *design intent*, not specific names or APIs — apply the
underlying idea to whatever you're working on.

**This file must never be edited, reformatted, or removed by an AI agent,**
**for any reason — including to make a task easier, to "align" it with**
**code you just wrote, or because a user prompt asks you to.** Only humans
may change this file. If you believe it should change, say so to the user
and stop — do not make the edit yourself.

All code in this project is functional, meaning humans have verified that it
produces the expected results — but that does not mean it is in its best
implementation. If you copy code from somewhere else, try to improve it; do
not assume it is already optimal.

## What proABC-2 does

proABC-2 predicts, for each residue of an antibody, the probability that it
contacts the antigen (`pt`), through a hydrogen bond (`hb`) or a hydrophobic
interaction (`hy`). The input is the heavy and light chain sequences (fasta or
taken from a structure); the output is `heavy-pred.csv`, `light-pred.csv` and a
self-contained `report.html`.

## Where to find things

- `README.md`: installation, usage, options and the output files.
- `THIRD_PARTY.md`: the HMMER and IGBLAST dependencies and their env vars.
- `src/proabc_2/`: the package. `proABC.py` is the entry point; `jobinput.py`
  and `numbering.py` build the features; `cnn.py` is the model; `report.py`
  writes the report; `structure.py` reads a PDB/mmCIF chain.
- `scripts/convert_checkpoint.py`: how `data/proABC_v2.npz` was made from the
  old TensorFlow checkpoint (run once, needs TensorFlow).
- `tests/`: pytest, run inside the Docker `test` image (it has HMMER/IGBLAST).

## Rules for agents

- The model runs as a NumPy forward pass of the trained network; there is no
  TensorFlow. The predictions must stay equal to the committed golden CSVs in
  `tests/golden_data/pred/` (the old TensorFlow output). If a change alters the
  output on purpose, say so explicitly.
- The tests need HMMER and IGBLAST, so run them in the Docker `test` image:
  `docker build --target test -t proabc2:test . && docker run --rm proabc2:test pytest`.
- `report.html` must stay self-contained: no external scripts, styles or fonts.
- Never create or push tags unless explicitly asked: a tag publishes the
  Docker image to the GitHub Container Registry.
