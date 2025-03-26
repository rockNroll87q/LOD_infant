import sys

sys.path.append("/LOD_infant/LOD-Brain/src/")
from LOD_Brain.model import layers
from LOD_Brain.model import losses
from LOD_Brain.config import Config
from LOD_Brain.python_utils import select_colors_from_gt_slice, color
from LOD_Brain.data import volume_manager
import tensorflow as tf
import nibabel as nib
import numpy as np
from scipy import stats
import matplotlib.pyplot as plt
from os.path import join as opj
from pathlib import Path
import os
import glob
from tqdm import tqdm
import pandas as pd

config = Config()
common_path = "/LOD_infant"
weights_file_iSeg_aug = opj(
    common_path,
    "iSeg19/wandb/run-20250227_090709-2fz10osu/files/checkpoints/model.64-0.8880",
)

custom_objects = {
    "Plain": layers.Plain,
    "BottleNeck": layers.BottleNeck,
    "UpPlain": layers.UpPlain,
    "UpBottleNeck": layers.UpBottleNeck,
    "per_channel_dice_loss": losses.per_channel_dice_loss,
    "tversky_metric": losses.tversky_metric,
    "jaccard_metric": losses.jaccard_metric,
    "compute_per_channel_dice": losses.compute_per_channel_dice,
}
model_iSeg_aug = tf.keras.models.load_model(
    weights_file_iSeg_aug, custom_objects=custom_objects
)
config = Config()


def predict_and_save_out_volume(model, test_data, out_dir, save_prob_map=False):
    """
    Function to test numerically the model.

    :param model: trained model
    :param test_data: struct with data needed: T1w and GT volumes, pathnames, header
    :param out_dir: out folder where to store predicted volumes
    :param save_prob_map: save or not the probability map (heavy)
    """

    # Predict the value from the model
    y_test_prob_map = np.squeeze(model.predict(test_data["i_t1"], verbose=False))

    # compute the argmax (hard-thresholding) of the probability map to obtain the labelled volume
    y_test_pred = np.argmax(y_test_prob_map, axis=-1).astype(dtype="uint8")

    # Compose the output filename and headers
    i_subj_id = os.path.basename(test_data["i_t1_path"])[:-7]
    i_fullfilename_out = opj(out_dir, i_subj_id + "_t1.nii.gz")
    i_fullfilename_gt = opj(out_dir, i_subj_id + "_gt.nii.gz")
    i_fullfilename_pred = opj(out_dir, i_subj_id + "_predicted_volume_final.nii.gz")
    i_fullfilename_prob = opj(out_dir, i_subj_id + "_prob_map_volume.nii.gz")

    # Save out files: gt, predicted, and probability map
    t1_np = test_data["i_t1"][0, :, :, :, 0]
    t1_np -= np.min(t1_np)  # return to range [0, 255]
    t1_np /= np.max(t1_np)
    t1_np = np.round(t1_np * 255).astype(np.uint8)
    t1_vol = nib.Nifti1Image(
        t1_np, affine=test_data["affine"], header=test_data["header"]
    )
    # nib.save(t1_vol, i_fullfilename_out)

    # y_gt = (np.argmax(test_data['i_gt'][0, ...], axis=-1)).astype(np.uint8)
    # gt_vol = nib.Nifti1Image(y_gt, affine=test_data['affine'], header=test_data['header'])
    # nib.save(gt_vol, i_fullfilename_gt)

    pred_vol = nib.Nifti1Image(
        y_test_pred, affine=test_data["affine"], header=test_data["header"]
    )
    nib.save(pred_vol, i_fullfilename_pred)

    prob_map_vol = nib.Nifti1Image(
        y_test_prob_map, affine=test_data["affine"], header=test_data["header"]
    )
    if save_prob_map:
        nib.save(prob_map_vol, i_fullfilename_prob)

    return


def main():
    # Paths to test and ground truth directories
    path_test = "/InfantBrain/iSeg19/Processed/Images"
    path_test_gt = "/InfantBrain/iSeg19/Processed/GT"
    out_dir_iSeg_Aug = "/InfantBrain/iSeg19/predicted/Aug/lod_infant_iSeg"

    # Ensure output directory exists
    Path(out_dir_iSeg_Aug).mkdir(parents=True, exist_ok=True)

    # Sorting all files with the correct '.nii.gz' extension
    path = sorted(glob.glob(os.path.join(path_test, "*T1W.nii.gz")))
    path_gt = sorted(glob.glob(os.path.join(path_test_gt, "*.nii.gz")))
    print("Predict and save in progress...")
    for i in tqdm(range(len(path))):
        i_X = nib.load(path[i])
        i_X_vol = np.array(i_X.get_fdata()).astype(dtype="float32")

        # Preprocess the volume
        i_X_vol = stats.zscore(i_X_vol, axis=None)
        i_X_vol = volume_manager.volume_normalisation(
            i_X_vol, config.data.normalisation
        )
        i_X_vol = np.expand_dims(i_X_vol, axis=[0, -1])

        test_data = {
            "i_t1": i_X_vol,
            "i_t1_path": path[i],
            "header": i_X.header,
            "affine": i_X.affine,
        }

        predict_and_save_out_volume(
            model_iSeg_aug, test_data, out_dir_iSeg_Aug, save_prob_map=False
        )


if __name__ == "__main__":
    main()
