#!/usr/bin/env python3
# -*- coding: utf-8 -*-
'''
Created on Thursday - July 13 2023, 14:27:25

@author: Michele Svanera, University of Glasgow

Description:
    * Prepare the T1w:
        * mri_convert
        * move to T1w folder
    * Skull stripping with SynthStrip

Usage:
    cd /analyse/Project0235/segmentator/data/BCP/src
    python prepare_T1w.py

Notes:
* Manually deleted 
    /raw/Package_1219160/image03/BCP/xnat_archive_BCP_arc001_subjects/NCBCP865900/v04-1-15mo-20171120/NRRD/NCBCP865900-v04-1-15mo_1_2_T1w.nii.gz 
    /raw/Package_1219160/image03/BCP/xnat_archive_BCP_arc001_subjects/NCBCP865900/v04-1-15mo-20171120/NRRD/NCBCP865900-v04-1-15mo_1_3_T1w.nii.gz

'''


################################################################################################################
## Imports

import os, sys
import argparse
from os.path import join as opj
import subprocess
from datetime import timedelta
import time
import tempfile as tmp
import shutil

import numpy as np
import nibabel as nib
import matplotlib.pyplot as plt
import pandas as pd

sys.path.append('/root/InfantBrainCode/Test_Infant/LOD_infant/LOD-Brain/src/')
from inference import inference_on_volume


################################################################################################################
## Paths and Constants

Path_in_raw = '/root/InfantBrain/Rawdata/BCP/image03/BCP/xnat_archive_BCP_arc001_subjects/'
Path_out_T1w = '/root/InfantBrain/BCP_T1w/'
#Path_out_GT = '/analyse/Project0235/segmentator/data/BCP/GT/'
temp_file = '/tmp/temp.nii.gz'


################################################################################################################
## Functions

def findListOfAnatomical(path_in, identifier='nii.gz'):
    all_anat = []
    for root, _, files in os.walk(path_in):
        for i_file in files:
            if i_file.endswith(identifier):
                all_anat.append(root + '/' + i_file)

    all_anat = sorted(list(np.unique(all_anat)))
    return [i for i in all_anat if '/._' not in i]





################################################################################################################
## Main


def main():
    
    # Find all the T1w
    all_anat = findListOfAnatomical(Path_in_raw, identifier='T1w.nii.gz')

    for i_anat in all_anat:
        i_subj_id = (i_anat.split('/Rawdata/')[1]).split('/BCP/')[1].split('/')[1]
        # print(i_subj_id)
        

        ##### T1w #####
        # Compose output filename
        i_name = os.path.basename(i_anat)[:-7]
        if not os.path.exists(opj(Path_out_T1w, i_subj_id)):
            os.makedirs(opj(Path_out_T1w, i_subj_id))
        i_t1w_filename = opj(Path_out_T1w, i_subj_id, i_name + '.nii.gz')
        if not os.path.exists(i_t1w_filename):

            bash_command = f"mri_convert --conform --resample_type cubic {i_anat} {i_t1w_filename}"
            #bash_command = "mri_convert --conform --resample_type cubic " + i_anat + " " + i_t1w_filename
            #print(bash_command)
            process = subprocess.run(bash_command.split(),
                            stdout=subprocess.PIPE,
                            stderr=subprocess.PIPE, 
                            universal_newlines=True)

            print(f"Conversion done for {i_subj_id}!")
            if process.returncode != 0:         # errors
                print('Error in the mri_convert: ',i_subj_id)
                break

                
    return


if __name__ == '__main__':

    main()

    # I need a list of 10 volumes I can use for testing.
    # I want the volumes to be with different ages.

   