import numpy as np
import pandas as pd

"""Data processing"""


def valid_X_categories():
    """Hardcoding of the features which the network will account for.

    If a data record has a feature which is not in the valid_cat,
    it is trained as if it did not have an input for that feature.
    """

    valid_cat = {
        "H_Germline": np.array(
            [
                "IGHV1-Homo",
                "IGHV1-Mus",
                "IGHV1-Oryctolagus",
                "IGHV1-Rattus",
                "IGHV2-Homo",
                "IGHV2-Mus",
                "IGHV2-Rattus",
                "IGHV3-Canis",
                "IGHV3-Homo",
                "IGHV3-Mus",
                "IGHV3-Rattus",
                "IGHV4-Homo",
                "IGHV4-Mus",
                "IGHV5-Homo",
                "IGHV5-Mus",
                "IGHV5-Rattus",
                "IGHV6-Homo",
                "IGHV6-Mus",
                "IGHV6-Rattus",
                "IGHV7-Homo",
                "IGHV7-Mus",
                "IGHV8-Mus",
                "IGHV9-Mus",
                "IGHV10-Mus",
                "IGHV10-Rattus",
                "IGHV12-Mus",
                "IGHV14-Mus",
            ]
        ),
        "L_Germline": np.array(
            [
                "IGKV1-Homo",
                "IGKV1-Mus",
                "IGKV1-Oryctolagus",
                "IGKV2-Homo",
                "IGKV2-Mus",
                "IGKV2-Rattus",
                "IGKV3-Homo",
                "IGKV3-Mus",
                "IGKV3-Rattus",
                "IGKV4-Homo",
                "IGKV4-Mus",
                "IGKV5-Mus",
                "IGKV6-Homo",
                "IGKV6-Mus",
                "IGKV6-Rattus",
                "IGKV7-Homo",
                "IGKV8-Mus",
                "IGKV8-Rattus",
                "IGKV9-Mus",
                "IGKV10-Mus",
                "IGKV11-Mus",
                "IGKV12-Mus",
                "IGKV12-Rattus",
                "IGKV13-Mus",
                "IGKV14-Mus",
                "IGKV15-Mus",
                "IGKV16-Mus",
                "IGKV17-Mus",
                "IGKV19-Mus",
                "IGKV19-Rattus",
                "IGKV22-Rattus",
                "IGLV1-Canis",
                "IGLV1-Homo",
                "IGLV1-Mus",
                "IGLV2-Homo",
                "IGLV3-Homo",
                "IGLV3-Mus",
                "IGLV3-Oryctolagus",
                "IGLV3-Rattus",
                "IGLV4-Homo",
                "IGLV4-Rattus",
                "IGLV5-Homo",
                "IGLV6-Homo",
                "IGLV8-Canis",
            ]
        ),
        "H_CanHV1": np.array(["1", "2", "3", "O"]),
        "H_CanHV2": np.array(["1", "2", "3", "4", "O"]),
        "H_CanHV3": np.array(["bulged", "non-bulged", "short"]),
        "L_CanHV1": np.array(["1", "2", "3", "4", "5", "6", "7", "8", "O"]),
        "L_CanHV2": np.array(["1", "2", "O"]),
        "L_CanHV3": np.array(["1", "2", "3", "4", "5", "6", "7", "8", "O"]),
    }

    return valid_cat


def categorize_X_data(a_df):
    """Categorizes the data into valid categories (valid_cats) which are ready as input into a network."""
    tmp_data = a_df.copy()
    valid_cats = valid_X_categories()

    germ_df = pd.concat(
        [
            pd.get_dummies(
                pd.Categorical(
                    tmp_data["H_Germline"], categories=valid_cats["H_Germline"]
                ),
                prefix="H_G",
            ),
            pd.get_dummies(
                pd.Categorical(
                    tmp_data["L_Germline"], categories=valid_cats["L_Germline"]
                ),
                prefix="L_G",
            ),
        ],
        axis=1,
        sort=False,
    )
    H_can_df = pd.concat(
        [
            pd.get_dummies(
                pd.Categorical(
                    tmp_data["H_CanHV1"].astype(str), categories=valid_cats["H_CanHV1"]
                ),
                prefix="H_Can1",
            ),
            pd.get_dummies(
                pd.Categorical(
                    tmp_data["H_CanHV2"].astype(str), categories=valid_cats["H_CanHV2"]
                ),
                prefix="H_Can2",
            ),
            pd.get_dummies(
                pd.Categorical(
                    tmp_data["H_CanHV3"].astype(str), categories=valid_cats["H_CanHV3"]
                ),
                prefix="H_Can3",
            ),
        ],
        axis=1,
        sort=False,
    )

    L_can_df = pd.concat(
        [
            pd.get_dummies(
                pd.Categorical(
                    tmp_data["L_CanHV1"].astype(str), categories=valid_cats["L_CanHV1"]
                ),
                prefix="L_Can1",
            ),
            pd.get_dummies(
                pd.Categorical(
                    tmp_data["L_CanHV2"].astype(str), categories=valid_cats["L_CanHV2"]
                ),
                prefix="L_Can2",
            ),
            pd.get_dummies(
                pd.Categorical(
                    tmp_data["L_CanHV3"].astype(str), categories=valid_cats["L_CanHV3"]
                ),
                prefix="L_Can3",
            ),
        ],
        axis=1,
        sort=False,
    )
    HV_len_df = tmp_data.loc[
        :,
        ["H_HV1_len", "H_HV2_len", "H_HV3_len", "L_HV1_len", "L_HV2_len", "L_HV3_len"],
    ]
    feat_data = pd.concat([H_can_df, L_can_df, germ_df], axis=1)
    feat_data.index = tmp_data.index
    return pd.concat([HV_len_df, feat_data], axis=1).to_numpy(dtype=float)


def encode_X_sequence(a_df, encoding, add_position=1):
    """Encodes sequences based on encoding scheme with padding for even length."""
    a_array = a_df.sum(axis=1).values
    embedding_dic = embedding_read(encoding)
    tmp_data = list(str_padding(a_array, length="max"))
    return give_score(tmp_data, embedding_dic, add_position)


def embedding_read(Embedding_file):
    """Turns the embedding file into a dictionary for easy use."""
    embedding_dic = {}
    with open(Embedding_file, "r") as f:
        for line in f:
            if not line.startswith("#"):
                line = line.split()
                embedding_dic[line[0]] = [float(i) for i in line[1:]]
    return embedding_dic


def str_padding(a_array, length="max"):
    """Padding using X to each string in a nested list, in order to make all
    strings the same length. Padding is on both sides of the string.
    """
    if length == "max":
        max_l = len(max(a_array, key=len))
    else:
        max_l = int(length)

    for num, val in enumerate(a_array):
        if len(val) <= max_l:
            num_x = max_l - len(val)
            # Put X's on both sides of the sequence
            yield ("X" * int(np.ceil(num_x / 2))) + val + (
                "X" * int(np.floor(num_x / 2))
            )


def give_score(a_array, score_dic, add_position=0):
    """Applies the embedding to the sequence.

    Additionally a normalization of the position of the residue within the
    sequence can also be added.
    """
    if add_position == 0:
        return np.array([np.array([score_dic[j] for j in i]) for i in a_array])
    elif add_position == 1:
        return np.array(
            [
                np.array([score_dic[j] + [num / len(i)] for num, j in enumerate(i)])
                for i in a_array
            ]
        )


"""Model"""


def elu(x):
    return np.where(x > 0, x, np.expm1(np.minimum(x, 0)))


def sigmoid(x):
    return 1 / (1 + np.exp(-x))


def conv1d(x, kernel, bias):
    """Conv1D with stride 1 and 'valid' padding, x: (batch, steps, channels)"""
    k = kernel.shape[0]
    steps = x.shape[1] - k + 1
    windows = np.stack([x[:, i : i + steps] for i in range(k)], axis=2)
    return np.einsum("bski,kio->bso", windows, kernel) + bias


def maxpool1d(x, pool_size, strides):
    """MaxPooling1D with 'valid' padding"""
    steps = (x.shape[1] - pool_size) // strides + 1
    return np.stack(
        [x[:, i * strides : i * strides + pool_size].max(axis=1) for i in range(steps)],
        axis=1,
    )


def predict(model_name, x_data):
    """Make the predictions of the trained proABC-2 network.

    This is the forward pass of the TensorFlow model proABC-2 was trained
    with (dropout does nothing at inference); the weights come from
    scripts/convert_checkpoint.py.
    """
    w = np.load(model_name + ".npz")
    x1, x2 = x_data
    x11, x12 = x1[:, :153], x1[:, 153:]

    x11 = maxpool1d(elu(conv1d(x11, w["conv11_kernel"], w["conv11_bias"])), 10, 3)
    x12 = maxpool1d(elu(conv1d(x12, w["conv12_kernel"], w["conv12_bias"])), 10, 3)
    x1 = np.concatenate([x11, x12], axis=1)
    x1 = maxpool1d(elu(conv1d(x1, w["conv2_kernel"], w["conv2_bias"])), 6, 3)

    x1 = np.concatenate([x1.reshape(x1.shape[0], -1), x2], axis=1)
    x1 = elu(x1 @ w["d1_kernel"] + w["d1_bias"])
    return sigmoid(x1 @ w["d2_kernel"] + w["d2_bias"])
