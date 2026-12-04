#!/usr/bin/env python
# -*- coding: utf-8 -*-
#
# Copyright 2019 Francesco Ambrosetti

import filecmp
import os
import shutil
from pathlib import Path

import pytest

import proabc_2.proABC as pr


# Use pytest fixtures for setup
@pytest.fixture
def setup_environment(tmp_path):
    database_dir = Path(Path(__file__).parent.parent, "src", "proabc_2", "database")
    ig_database_H = os.path.join(database_dir, "IGHVp.fasta")
    ig_database_K = os.path.join(database_dir, "IGKVp.fasta")
    ig_database_L = os.path.join(database_dir, "IGLVp.fasta")

    hmmpath = ""
    jobid = str(tmp_path / "Test_data")
    os.makedirs(jobid, exist_ok=True)
    light = "light.fasta"
    heavy = "heavy.fasta"

    # Make a temporary folder to run the tests in
    test_dir = Path("tmp")
    test_dir.mkdir(exist_ok=True)
    # test_dir = str(test_dir) + "/"

    # Put the input in the temporary folder
    src = Path(Path(__file__).parent, "golden_data", "light.fasta")
    dst = Path(test_dir, "light.fasta")
    shutil.copy(src, dst)

    src = Path(Path(__file__).parent, "golden_data", "heavy.fasta")
    dst = Path(test_dir, "heavy.fasta")
    shutil.copy(src, dst)

    log_path = os.path.join(jobid, "test.log")
    with open(log_path, "w") as log:  # create empty file and use as log
        pr.get_features(
            str(test_dir) + "/",
            hmmpath,
            light,
            heavy,
            ig_database_H,
            ig_database_K,
            ig_database_L,
            log,
        )

    test_features = str(Path(Path(__file__).parent, "golden_data", "Test-features.csv"))
    example_features = str(
        Path(Path(__file__).parent, "golden_data", "Example-features.csv")
    )
    yield test_features, example_features

    # Clean up the temporary folder
    shutil.rmtree(test_dir)


def test_features(setup_environment):
    golden_feat, feat = setup_environment
    assert filecmp.cmp(golden_feat, feat), "Features files are different"


@pytest.fixture
def prediction_dir(tmp_path):
    """Run the full prediction on the golden example and return its folder.

    This needs HMMER and IGBLAST, so it only runs inside the Docker test
    image (where the THIRD-PARTY tools and their env vars are set up).
    """
    golden = Path(__file__).parent / "golden_data"
    work = tmp_path / "pred"
    work.mkdir()
    shutil.copy(golden / "heavy.fasta", work / "heavy.fasta")
    shutil.copy(golden / "light.fasta", work / "light.fasta")
    pr.prediction(str(work), "heavy.fasta", "light.fasta")
    return work, golden / "pred"


@pytest.mark.parametrize("chain", ["heavy", "light"])
def test_prediction(prediction_dir, chain):
    """The NumPy prediction reproduces the golden output of the TensorFlow
    model (the probabilities are stored rounded to 2 decimals)."""
    import pandas as pd

    work, golden = prediction_dir
    got = pd.read_csv(work / f"{chain}-pred.csv", index_col=0)
    expected = pd.read_csv(golden / f"{chain}-pred.csv", index_col=0)
    pd.testing.assert_frame_equal(got, expected)


def test_report(tmp_path):
    """write_report builds a self-contained report.html with a plot per chain
    and the residues above the threshold listed as active."""
    import pandas as pd

    import proabc_2.report as rp

    golden = Path(__file__).parent / "golden_data" / "pred"
    heavy = pd.read_csv(golden / "heavy-pred.csv", index_col=0)
    light = pd.read_csv(golden / "light-pred.csv", index_col=0)
    rp.write_report(str(tmp_path), heavy, light, threshold=0.3)

    html = (tmp_path / "report.html").read_text()
    assert html.count("<polyline") == 6  # pt/hb/hy for two chains
    assert 'class="active"' in html  # some residues are above 0.3
    assert "cdn" not in html.lower() and "<script src" not in html  # self-contained
    assert 'class="hit"' in html and "<title>" in html  # hover tooltips
    assert "data-dir=asc" in html  # sortable-column arrows


def test_report_viewer(tmp_path):
    """With a structure, the report adds the Mol* viewer and writes the state
    that highlights the active residues by their PDB numbering."""
    import pandas as pd

    import proabc_2.report as rp

    def frame(resids):
        n = len(resids)
        return pd.DataFrame(
            {
                "Chothia": list(range(1, n + 1)),
                "Sequence": list("ACDEFG"[:n]),
                "pt": [0.9, 0.1, 0.9, 0.1, 0.9, 0.1][:n],
                "hb": [0.1] * n,
                "hy": [0.1] * n,
                "PDB_resid": resids,
            }
        )

    heavy = frame(["100", "100A", "101", "102", "103", "104"])
    light = frame(["1", "2", "3"])
    rp.write_report(
        str(tmp_path), heavy, light, 0.5, structure="ab.pdb", chains={"H": "H", "L": "L"}
    )

    html = (tmp_path / "report.html").read_text()
    assert "mvs-stories-viewer" in html and "molstar@" in html
    state = (tmp_path / "state.mvsj").read_text()
    assert "100" in state and "ab.pdb" in state  # the active residues and structure
