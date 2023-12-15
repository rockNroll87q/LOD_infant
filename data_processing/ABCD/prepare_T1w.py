#!/usr/bin/env python3
# -*- coding: utf-8 -*-
'''
Created on Monday - November 20 2023, 15:00:31

@author: Michele Svanera, University of Glasgow

'''


## Imports

from __future__ import division, print_function

import os, sys, tarfile
import argparse
from os.path import join as opj
import subprocess
from datetime import datetime
import tempfile as tmp

import numpy as np
import nibabel as nib
import pandas as pd
import matplotlib.pyplot as plt


## Paths and Constants

Path_in_raw = '/media/micheles/dataset/ABCD/Package_1222385/fmriresults01/abcd-mproc-release5/'
# Path_out_T1w = '/analyse/Project0235/segmentator/data/ABCD/T1w/'
Path_out_T1w = '/media/micheles/dataset/ABCD/T1w/'
temp_file = '/tmp/temp.nii.gz'


## Functions

def findListOfAnatomical(path_in, identifier='nii.gz'):
    all_anat = []
    for root, _, files in os.walk(path_in):
        for i_file in files:
            if i_file.endswith(identifier):
                all_anat.append(root + '/' + i_file)

    all_anat = sorted(list(np.unique(all_anat)))
    return [i for i in all_anat if '/._' not in i]


def run_bash_command(bash_command, i_subj_id):
    process = subprocess.run(bash_command.split(),
                    stdout=subprocess.PIPE,
                    universal_newlines=True)
    if process.returncode != 0:         # errors
        print(f'Error with: {i_subj_id}')
    return


## Main


def main():
    
    # Find all the T1w
    all_anat = findListOfAnatomical(Path_in_raw, identifier='.tgz')

    # Create csv
    df = pd.DataFrame(columns=['subj_id', 'visit', 'descriptor', 'time_stamp', 'T1w_filename'])


    for i_anat in all_anat:
        i_subj_id, i_visit, i_descriptor, i_time_stamp = os.path.basename(i_anat[:-4]).split('_')
        print(i_subj_id)
        i_time_stamp = datetime.strptime(i_time_stamp, '%Y%m%d%H%M%S')

        ##### T1w #####
        # Compose output filename
        i_name = os.path.basename(i_anat)[:-7]
        i_t1w_filename = opj(Path_out_T1w, 'ABCDv5.0_' + i_name + '.nii.gz')
        if not os.path.exists(i_t1w_filename):

            with tmp.TemporaryDirectory() as tmpdir:
                with tarfile.open(i_anat) as i_file:                        # extract all
                    i_file.extractall(tmpdir)
                i_anat = findListOfAnatomical(tmpdir, identifier='.nii')[0] # find anat
                i_img = nib.load(i_anat)                                    # load anat
                i_img_out = nib.Nifti1Image(i_img.get_fdata(), i_img.affine, i_img.header)
                nib.save(i_img_out, i_t1w_filename)                         # save anat
                
        # Update csv
        i_df_row = pd.DataFrame([[i_subj_id, i_visit, i_descriptor, i_time_stamp, i_t1w_filename]], 
                                columns=['subj_id', 'visit', 'descriptor', 'time_stamp', 'T1w_filename'])
        df = pd.concat([df, i_df_row], ignore_index=True)

    # Save csv
    df.to_csv('/analyse/Project0235/segmentator/data/ABCD/analyses/ABCDv5.0_T1w.csv', index=False)

    return


if __name__ == '__main__':

    main()
