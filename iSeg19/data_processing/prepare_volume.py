#!/usr/bin/env python3
# -*- coding: utf-8 -*-
'''
Created on Thursday - July 13 2023, 14:27:25

@author: Michele Svanera, University of Glasgow

Description:
    * Prepare the T1w:
        * mri_convert
        * move to T1w folder

Usage:
    python prepare_volume.py

Notes:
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
#import matplotlib.pyplot as plt
import pandas as pd
sys.path.append(f"{Path(os.getcwd()).parent.parent}/LOD-Brain/src/")
from inference import inference_on_volume


################################################################################################################
## Paths and Constants


#Path_in_raw = '/InfantBrain/iSeg19/niiValid'
Path_in_raw = '/InfantBrain/ALBERTS/T1W'
#Path_out_T1w = '/InfantBrain/iSeg19/Processed/Images'
Path_out_T1w = '/InfantBrain/ALBERTS/T1_processed'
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

def Reshape():
    """
    Reshape from 256x256x256 to any shape like (the original shape) using infant freesurfer
    
    """
    bash_command = ' mri_convert --resample_type cubic --reslice_like   {} {} {}'.format(original, conform, output)




################################################################################################################
## Main


def main():
    
    # Find all the T1w
    all_anat = findListOfAnatomical(Path_in_raw, identifier='.nii.gz')

    for i_anat in all_anat:
        #i_subj_id = (i_anat.split('/niiValid/')[1])#.split('/BCP/')[1].split('/')[1]
        #i_subj_id = (i_anat.split('/T1w/')[1])
        i_subj_id = (i_anat.split('/T1W/')[1])
        i_t1w_filename = opj(Path_out_T1w, i_subj_id)
        if not os.path.exists(i_t1w_filename):
            #bash_command = f'mri_convert --conform --resample_type cubic {i_anat} {i_t1w_filename}'
            bash_command = "mri_convert --conform --resample_type cubic {} {}".format(i_anat, i_t1w_filename)
            #bash_command = "mri_convert --conform --resample_type cubic " + i_anat + " " + i_t1w_filename
            #print(bash_command)
            process = subprocess.run(bash_command.split(),
                            stdout=subprocess.PIPE,
                            stderr=subprocess.PIPE, 
                            universal_newlines=True)
            if process.returncode != 0:         # errors
                print('Error in the mri_convert: ',i_subj_id)
                break
            print("Conversion done for {}!".format(i_subj_id))


                
    return


if __name__ == '__main__':

    main()



   