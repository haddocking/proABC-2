"""Convert the TensorFlow checkpoint of proABC-2 to the NumPy weights file.

This was run once to make `src/proabc_2/data/proABC_v2.npz` from the
checkpoint of v0.1.2 (`git checkout v0.1.2 -- src/proabc_2/data`); it needs
TensorFlow, which proABC-2 itself no longer uses:

    pip install tensorflow
    python scripts/convert_checkpoint.py src/proabc_2/data/proABC_v2 src/proabc_2/data/proABC_v2.npz
"""

import sys

import numpy as np
import tensorflow as tf

LAYERS = ["conv11", "conv12", "conv2", "d1", "d2"]


def main(checkpoint, output):
    reader = tf.train.load_checkpoint(checkpoint)
    weights = {}
    for layer in LAYERS:
        for var in ["kernel", "bias"]:
            weights[f"{layer}_{var}"] = reader.get_tensor(
                f"{layer}/{var}/.ATTRIBUTES/VARIABLE_VALUE"
            )
    np.savez_compressed(output, **weights)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
