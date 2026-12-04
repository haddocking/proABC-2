# Active-residue cut-off (`--threshold`)

The `pt` cut-off above which `report.html` lists a residue as a HADDOCK active
residue was benchmarked on the antibody–antigen complexes of Docking
Benchmark 5 ([haddocking/BM5-clean](https://github.com/haddocking/BM5-clean),
`HADDOCK-ready/categories/AA.txt`, 55 complexes). The default is **0.4**.

## Method

- Input: the heavy and light chains of the bound complex (`XXX_target.pdb`),
  run with `--structure`, so the predictions carry the structure numbering.
- True paratope: the antibody residues within 5 Å of the antigen
  (`ana_scripts/target.contacts5`); the 3.9 Å contacts give the same ranking.
- A residue is predicted active when `pt >= cut-off`. Precision, recall and F1
  are computed per complex and averaged.
- 52 complexes: 3RJQ (nanobody, no light chain) is left out; 3SE8 is not
  recognised as an antibody and 4FP8 (long CDR-H1 insertion) fails the
  alignment.

## Results (5 Å contacts, 52 complexes)

| cut-off | precision | recall | F1 | active residues H / L (median) |
| :-----: | :-------: | :----: | :--: | :--------------------------: |
| 0.30 | 0.48 | 0.91 | 0.62 | 26 / 19 |
| 0.35 | 0.63 | 0.81 | 0.70 | 19 / 11 |
| 0.37 | 0.66 | 0.76 | 0.70 | 17 / 10 |
| 0.38 | 0.68 | 0.72 | 0.69 | 16 / 8 |
| **0.40** | **0.73** | **0.61** | **0.65** | **14 / 6** |
| 0.42 | 0.77 | 0.49 | 0.59 | 11 / 4 |
| 0.45 | 0.80 | 0.23 | 0.36 | 5 / 2 |
| 0.50 | – | 0.02 | 0.04 | 0 / 0 |
| all Chothia CDR residues | 0.39 | 0.83 | 0.52 | 24 / 27 |

11% of the variable-domain residues are paratope residues (the precision of a
random choice).

The `pt` values are low: the highest `pt` per complex is 0.46–0.54, so at the
former default of 0.5, 37 of the 52 complexes have no active residue. F1 is
highest at 0.35–0.37; 0.4 is chosen because a shorter list with a higher
precision is preferable for HADDOCK active residues.

## Limitations

- proABC-2 was trained on SAbDab structures, which likely include many of these
  complexes: the absolute precision and recall are probably optimistic.
- The input sequences are those of the curated bound structures, without the
  residues missing from the bound or unbound PDB entries.
