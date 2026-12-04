import pandas as pd
from pathlib import Path
import proabc_2.structure as st

FAB = str(Path(__file__).parent / "golden_data" / "mini_fab.pdb")


def test_chain_sequence_keeps_insertion_codes():
    seq, resids = st.chain_sequence(FAB, "H")
    assert seq == "SYGA"
    assert resids == ["100", "100A", "100B", "101"]  # water is skipped


def test_add_pdb_numbering_maps_and_leaves_unaligned_blank():
    # The leading M is not in the structure, so it gets no PDB number.
    df = pd.DataFrame(
        {"Chothia": [1, 2, 3, 4, 5], "Sequence": list("MSYGA"),
         "pt": [0.1] * 5, "hb": [0.1] * 5, "hy": [0.1] * 5}
    )
    seq, resids = st.chain_sequence(FAB, "H")
    out = st.add_pdb_numbering(df, seq, resids)
    assert list(out["PDB_resid"]) == ["", "100", "100A", "100B", "101"]
