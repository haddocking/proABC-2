# proABC-2

[![PyPI - Version](https://img.shields.io/pypi/v/proabc-2)](https://pypi.org/project/proabc-2/)
![PyPI - License](https://img.shields.io/pypi/l/proabc-2)
![PyPI - Status](https://img.shields.io/pypi/status/proabc-2)
![PyPI - Python Version](https://img.shields.io/pypi/pyversions/proabc-2)
[![DOI](https://zenodo.org/badge/211312312.svg)](https://doi.org/10.5281/zenodo.13929372)
[![ci](https://github.com/haddocking/proABC-2/actions/workflows/ci.yml/badge.svg)](https://github.com/haddocking/proABC-2/actions/workflows/ci.yml)
[![Codacy Badge](https://app.codacy.com/project/badge/Grade/ce83248d0f1f47ff96e0bc7656c83514)](https://app.codacy.com/gh/haddocking/proABC-2/dashboard?utm_source=gh&utm_medium=referral&utm_content=&utm_campaign=Badge_grade)
[![Codacy Badge](https://app.codacy.com/project/badge/Coverage/ce83248d0f1f47ff96e0bc7656c83514)](https://app.codacy.com/gh/haddocking/proABC-2/dashboard?utm_source=gh&utm_medium=referral&utm_content=&utm_campaign=Badge_coverage)
[![fair-software.eu](https://img.shields.io/badge/fair--software.eu-%E2%97%8F%20%20%E2%97%8F%20%20%E2%97%8F%20%20%E2%97%8B%20%20%E2%97%8F-yellow)](https://fair-software.eu)
[![AI Declaration](https://img.shields.io/badge/AI_Declaration-aidecl.yaml-blue)](https://github.com/haddocking/proABC-2/blob/main/aidecl.yaml)

![proabc2 logo](https://raw.githubusercontent.com/haddocking/proABC-2/main/logo/logo.png)

Predicts the antibody residues that will make contact with the antigen and the type of interaction using a Convolutional Neural Network (CNN).

## Installation

proABC-2 is available both locally as a python package and as a Docker container. See below instructions for each case.

### Docker

The docker image is available on the Github Container Registry and can be pulled using the following command:

```bash
docker pull ghcr.io/haddocking/proabc-2:latest
```

The image is `linux/amd64` only, because IGBLAST ships no arm64 Linux binary.
On an Apple Silicon (arm64) Mac it runs under emulation; build and run it with
`--platform linux/amd64`, for example:

```bash
docker build --platform linux/amd64 -t proabc-2 .
docker run --platform linux/amd64 --rm ... proabc-2 ...
```

### Local

> proABC-2 has some [third-party](THIRD_PARTY.md) dependencies that must be installed before running the software.

proABC-2 is available on PyPI and can be installed using pip (Python 3.10 to 3.13):

```text
pip install proabc-2
```

It also depends on two third-party software, HMMER and IGBLAST, check the [third-party](THIRD_PARTY.md) section for more information.

## Example (Local and Docker)

Set up the data to run the example:

- Create a folder named `proabc2-prediction` in the root directory.

```bash
mkdir proabc2-prediction
```

- Create a heavy and light fasta file **inside** `proabc2-prediction` with the following content:

```text
echo ">APDB_H\nEVQLVESGGGLVQPGGSLRLSCAASGYTFTNYGMNWVRQAPGKGLEWVGWINTYTGEPTYAADFKRRFTFSLDTSKSTAYLQMNSLRAEDTAVYYCAKYPHYYGSSHWYFDVWGQGTLVTVSS" > proabc2-prediction/heavy.fasta
```

```text
echo ">APDB_L\nDIQMTQSPSSLSASVGDRVTITCSASQDISNYLNWYQQKPGKAPKVLIYFTSSLHSGVPSRFSGSGSGTDFTLTISSLQPEDFATYYCQQYSTVPWTFGQGTKVEIKRTV" > proabc2-prediction/light.fasta
```

### Execution (Docker)

```bash
docker run \
  --rm \
  --user $(id -u):$(id -g) \
  -v `pwd`:/data \
  ghcr.io/haddocking/proabc-2:latest \
  proabc2-prediction/ heavy.fasta light.fasta
```

### Execution (Local)

```text
proabc2 proabc2-prediction/ heavy.fasta light.fasta
```

Instead of the two fasta files you can give a structure and let proABC-2 take
the chain sequences from it. The predictions are then also numbered by that
structure (a `PDB_resid` column), not only by the Chothia scheme:

```text
proabc2 proabc2-prediction/ --structure fab.pdb --heavy-chain H --light-chain L
```

`--structure` accepts a PDB or mmCIF file in the folder. `--threshold` (default
0.4) sets the `pt` probability at or above which a residue is listed as a
HADDOCK active residue in the report. The default was chosen on the
antibody–antigen complexes of Docking Benchmark 5, see
[benchmarks/threshold.md](benchmarks/threshold.md).

### Results

The output will be in the same folder as the input files, named as `heavy-pred.csv` and `light-pred.csv`, together with a self-contained `report.html`.

They consist of several columns:

- **Chothia**: position of the residue according to the Chothia numbering scheme
- **Sequence**: residue type for each position
- **pt**: probability of making a general interaction with the antigen
- **hb**: probability of making a hydrogen bonds with the antigen
- **hy**: probability of making a hydrophobic interaction with the antigen

When a structure is given (see above), a **PDB_resid** column is added with the
residue numbering of the PDB/mmCIF file (including insertion codes).

| Chothia | Sequence |  pt  |  hb  |  hy  |
| :-----: | :------: | :--: | :--: | :--: |
|    1    |    E     | 0.23 | 0.17 | 0.24 |
|    2    |    V     | 0.23 | 0.15 | 0.23 |
|    3    |    Q     | 0.14 | 0.14 | 0.16 |
|   ...   |   ...    | ...  | ...  | ...  |

```bash
$ head proabc2-prediction/*pred.csv
==> proabc2-prediction/heavy-pred.csv <==
,Chothia,Sequence,pt,hb,hy
0,1,E,0.24,0.18,0.24
1,2,V,0.25,0.15,0.25
2,3,Q,0.16,0.16,0.17
3,4,L,0.14,0.14,0.17
4,5,V,0.14,0.15,0.15
5,6,E,0.16,0.16,0.16
6,7,S,0.14,0.16,0.13
7,8,G,0.17,0.13,0.16
8,9,G,0.14,0.14,0.15

==> proabc2-prediction/light-pred.csv <==
,Chothia,Sequence,pt,hb,hy
0,1,D,0.25,0.18,0.2
1,2,I,0.23,0.15,0.2
2,3,Q,0.15,0.16,0.17
3,4,M,0.15,0.14,0.15
4,5,T,0.16,0.15,0.16
5,6,Q,0.15,0.16,0.14
6,7,S,0.15,0.14,0.12
7,8,P,0.15,0.14,0.13
8,9,S,0.14,0.14,0.14
```

#### report.html

The `report.html` is a single, self-contained page (no internet needed) that
summarises the prediction. For each chain it shows the pt/hb/hy probabilities as
interactive plots along the sequence and a sortable table, and it lists the
residues above the cut-off as a HADDOCK active-residue list. A slider lets you
change the pt cut-off and updates the plots, tables and active lists live. When
a structure is provided, the report also embeds a 3D [Mol\*](https://molstar.org)
viewer that highlights the predicted residues on the structure, and the active
lists use the PDB numbering.

**proABC-2** also accepts the DNA sequences of the antibody chains and uses the [_Biopython Seq module_](https://biopython.org/DIST/docs/api/Bio.Seq-module.html) for the translation into protein sequences.

## Citation

- F. Ambrosetti, T.H. Olsen, P.P. Olimpieri, B. Jiménez-García, E. Milanetti, P. Marcatili, A.M.J.J. Bonvin. ["proABC-2: PRediction Of AntiBody Contacts v2 and its application to information-driven docking"](https://doi.org/10.1093/bioinformatics/btaa644), _Bioinformatics_, 36, 5465-5467 (2020).

## AI Declaration

Large language models (LLM) were used in this repository from v1.0.0, for the
modernisation (the NumPy port, the HTML report and the structure input). The
changes were always reviewed by a human before being merged. See
[aidecl.yaml](https://github.com/haddocking/proABC-2/blob/main/aidecl.yaml) for
machine-readable details of the LLM usage.
