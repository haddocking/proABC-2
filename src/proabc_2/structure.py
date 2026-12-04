"""Read antibody chain sequences from a PDB/mmCIF file and map the proABC-2
predictions, which are numbered by the Chothia scheme, onto the residue
numbering of that structure."""

import os
import warnings

from Bio.Align import PairwiseAligner
from Bio.Data.PDBData import protein_letters_3to1
from Bio.PDB import MMCIFParser, PDBParser


def _parser(path):
    ext = os.path.splitext(path)[1].lower()
    if ext in (".cif", ".mmcif"):
        return MMCIFParser(QUIET=True)
    if ext in (".pdb", ".ent"):
        return PDBParser(QUIET=True)
    raise ValueError(f"unsupported structure format: {ext}")


def chain_sequence(path, chain_id):
    """Return the one-letter sequence of `chain_id` and the matching residue
    identifiers ("100", "100A", ...), for the standard amino acids only."""
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")  # PDBConstructionWarning on odd files
        structure = _parser(path).get_structure("ab", path)

    model = next(iter(structure))
    if chain_id not in model:
        chains = sorted(c.id for c in model)
        raise ValueError(f"chain {chain_id!r} not in the structure; chains: {chains}")

    seq, resids = "", []
    for residue in model[chain_id]:
        if residue.id[0] != " ":  # skip hetero/water residues
            continue
        letter = protein_letters_3to1.get(residue.resname)
        if letter is None:
            continue
        seq += letter
        _, resseq, icode = residue.id
        resids.append(f"{resseq}{icode.strip()}")
    if not seq:
        raise ValueError(f"no standard amino acids in chain {chain_id!r}")
    return seq, resids


def add_pdb_numbering(pred_df, seq, resids):
    """Add a PDB_resid column to a prediction DataFrame by aligning its
    sequence to the structure chain. Residues that do not align get ""."""
    pred_seq = "".join(pred_df["Sequence"])

    aligner = PairwiseAligner()
    aligner.mode = "global"
    aligner.match_score = 1
    aligner.mismatch_score = -1
    aligner.open_gap_score = -2
    aligner.extend_gap_score = -0.5
    alignment = aligner.align(pred_seq, seq)[0]

    # Walk the aligned blocks, pairing prediction index i with structure index j
    mapping = {}
    for (i0, i1), (j0, j1) in zip(*alignment.aligned, strict=True):
        for i, j in zip(range(i0, i1), range(j0, j1), strict=True):
            mapping[i] = resids[j]

    pred_df = pred_df.copy()
    pred_df["PDB_resid"] = [mapping.get(i, "") for i in range(len(pred_df))]
    return pred_df
