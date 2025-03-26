#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Wednesday - July 31 2024, 17:33:09

@author: Michele Svanera, University of Glasgow

"""


## Imports

import os, sys
import argparse
from os.path import join as opj
import time
from datetime import timedelta
import concurrent.futures

import numpy as np
import nibabel as nib
import subprocess
import matplotlib.pyplot as plt
from nibabel.processing import conform


## Paths and Constants

Path_in = "/InfantBrain/dHCP/dHCP_raw/Package_1231311"
Path_out = "/InfantBrain/dHCP/dHCP_processed"


## Functions


def findListOfAnatomical(path_in, identifier="nii.gz"):
    all_anat = []
    for root, _, files in os.walk(path_in):
        for i_file in files:
            if i_file.endswith(identifier):
                all_anat.append(root + "/" + i_file)

    all_anat = sorted(list(np.unique(all_anat)))
    return [i for i in all_anat if "/._" not in i]


def run_bash_command(bash_command, i_subj_id):
    process = subprocess.run(
        bash_command.split(), stdout=subprocess.PIPE, universal_newlines=True
    )
    if process.returncode != 0:  # errors
        print(f"Error with: {i_subj_id}")
    return


def padding_volume(vol_in, vol_out, new_shape, value=0):
    """
    Pad a volume to a new shape.
    If new_shape is a list or tuple, it will be used as the new shape.
    If new_shape is a float or int, it will be used as the new shape for all dimensions.
    IN:
        vol_in: filename in
        vol_out: filename out
        new_shape: list, tuple, int or float
        value: int or float
    OUT:
        padded_vol: 3D numpy array
    """

    i_vol = nib.load(vol_in)
    i_vol_data = i_vol.get_fdata()

    # Check if volume has 3 dimensions
    if len(i_vol_data.shape) > 3:
        i_vol_data = np.squeeze(i_vol_data)         # ex. (1, 256, 256, 256) -> (256, 256, 256)
        if len(i_vol_data.shape) > 3:
            i_vol_data = i_vol_data[
                :, :, :, 0
            ]  # ex. (256, 256, 256, 1) -> (256, 256, 256)

    if isinstance(new_shape, (int, float)):
        new_shape = (new_shape, new_shape, new_shape)
    else:
        raise ("The parameter new_shape has an unsupported type. No padding!")

    # Deal with volumes bigger than 'Shape_needed' (ex. (300, 320, 208))
    if any(i_vol_data.shape[i] > new_shape[i] for i in range(3)):
        cropped_shape = [min([new_shape[i], i_vol_data.shape[i]]) for i in range(3)]


        # Instead of taking the first N values, I want to take the middle N values
        to_crop = [i_vol_data.shape[i] - cropped_shape[i] for i in range(3)]
        i_vol_data = i_vol_data[
            (to_crop[0] // 2) : (to_crop[0] // 2 + cropped_shape[0]),
            (to_crop[1] // 2) : (to_crop[1] // 2 + cropped_shape[1]),
            (to_crop[2] // 2) : (to_crop[2] // 2 + cropped_shape[2]),
        ]

        # Update the affine and save
        new_transform = np.eye(4)
        vol_header = i_vol.header.copy()
        to_crop_norm = [i * j for i, j in zip(to_crop, vol_header["pixdim"][1:4])]
        new_transform[0:3, -1] = [-j for j in to_crop_norm]
        vol_affine = i_vol.affine.copy()
        vol_affine = vol_affine @ np.linalg.inv(new_transform)
        vol_header["dim"][1:4] = i_vol_data.shape
        i_vol_out = nib.Nifti1Image(i_vol_data, affine=vol_affine, header=vol_header)
        nib.save(i_vol_out, vol_out)

        # Re-load the data
        i_vol = nib.load(vol_out)
        i_vol_data = i_vol.get_fdata()

    # Find the padding needed
    if isinstance(new_shape, (list, tuple)):
        padding_needed = tuple([(n - i) for n, i in zip(new_shape, i_vol_data.shape)])
    elif isinstance(new_shape, (int, float)):
        padding_needed = tuple([(new_shape - i) for i in i_vol_data.shape])
        new_shape = (new_shape, new_shape, new_shape)
    else:
        raise ("The parameter new_shape has an unsupported type. No padding!")
    padding_needed = tuple(
        [tuple([int(np.floor(i / 2)), int(np.ceil(i / 2))]) for i in padding_needed]
    )

    if np.sum(padding_needed) == 0:  # No padding needed
        return

    # Padding and save
    i_vol_data_out = np.pad(
        i_vol_data,
        padding_needed,
        "constant",
        constant_values=(value if isinstance(value, (int, float)) else 0),
    )

    new_transform = np.eye(4)
    new_transform[0:3, -1] = [j[0] for j in padding_needed]
    vol_affine = i_vol.affine.copy()
    vol_affine = vol_affine @ np.linalg.inv(new_transform)
    vol_header = i_vol.header.copy()
    vol_header["dim"][1:4] = i_vol_data.shape
    i_vol_out = nib.Nifti1Image(i_vol_data_out, affine=vol_affine, header=vol_header)
    nib.save(i_vol_out, vol_out)

    return


def thread_function(i_subj):

    i_subj_id = os.path.basename(i_subj)
    print(f"Working on {i_subj_id}")
    i_subj_out = opj(Path_out, i_subj_id)

    # Check if the file is already there
    if os.path.exists(i_subj_out):
        # check that the volume is LIA space and padded (aka done already)
        i_vol = nib.load(i_subj_out)
        if i_vol.shape == (256, 256, 256):
            if nib.aff2axcodes(i_vol.affine) == ("L", "I", "A"):
                return

    # Copy T1w
    bash_command = f'cp {i_subj} {i_subj_out}'
    run_bash_command(bash_command, i_subj_id)

    # Padding to 256x256x256 (and crop if needed)
    padding_volume(i_subj_out, i_subj_out, 256, 0)

    # Reorient to LIA if needed
    i_vol = nib.load(i_subj_out)  # Load the nifti
    if not nib.aff2axcodes(i_vol.affine) == (
        "L",
        "I",
        "A",
    ):  # Deal with orientation: it needs to be 'LIA'
        i_vol = conform(
            i_vol,
            out_shape=i_vol.shape,
            voxel_size=i_vol.header["pixdim"][1:4],
            orientation="LIA",
        )
        nib.save(i_vol, i_subj_out)

    return


## Main


def main():
    start_time = time.time()

    # List of 'T1' files
    all_anat = findListOfAnatomical(Path_in, identifier=".nii.gz")
    all_anat = [i for i in all_anat if "_T1w.nii.gz" in i]
    all_anat = sorted([i for i in all_anat if "_desc" not in i])

    print(f"Ready to copy {len(all_anat)} files")

    if not os.path.exists(Path_out):
        os.makedirs(Path_out)

    # # Loop over all subjects
    # for i_subj in all_anat:
    #     i_subj_id = os.path.basename(i_subj)
    #     i_subj_out = opj(Path_out, i_subj_id)

    #     # Check if the file is already there
    #     if os.path.exists(i_subj_out):
    #         # check that the volume is LIA space and padded (aka done already)
    #         i_vol = nib.load(i_subj_out)
    #         if i_vol.shape == (256, 256, 256):
    #             if nib.aff2axcodes(i_vol.affine) == ('L', 'I', 'A'):
    #                 return

    #     # Copy T1w
    #     bash_command = f'cp {i_subj} {i_subj_out}'
    #     run_bash_command(bash_command, i_subj_id)

    #     # Padding to 256x256x256
    #     padding_volume(i_subj_out, i_subj_out, 256, 0)

    #     # Reorient to LIA if needed
    #     i_vol = nib.load(i_subj_out)   # Load the nifti
    #     if not nib.aff2axcodes(i_vol.affine) == ('L', 'I', 'A'):       # Deal with orientation: it needs to be 'LIA'
    #         i_vol = conform(i_vol, out_shape=i_vol.shape, voxel_size=i_vol.header['pixdim'][1:4], orientation='LIA')
    #         nib.save(i_vol, i_subj_out)

    # Multi-threading
    with concurrent.futures.ProcessPoolExecutor(max_workers=30) as executor:
        results = executor.map(thread_function, all_anat)

    time_needed = timedelta(seconds=(time.time() - start_time))
    print("Done! [Tot: " + str(time_needed) + "]")

    return


if __name__ == "__main__":

    main()
