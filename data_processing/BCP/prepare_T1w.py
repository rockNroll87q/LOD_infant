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

sys.path.append('/analyse/Project0235/segmentator/src/source_3t_multisite/dev/deployment/')
from inference import inference_on_volume


################################################################################################################
## Paths and Constants

Path_in_raw = '/analyse/Project0235/segmentator/data/BCP/raw/'
Path_out_T1w = '/analyse/Project0235/segmentator/data/BCP/T1w/'
Path_out_GT = '/analyse/Project0235/segmentator/data/BCP/GT/'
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


def run_bash_command(bash_command, i_subj_id):
    process = subprocess.run(bash_command.split(),
                    stdout=subprocess.PIPE,
                    universal_newlines=True)
    if process.returncode != 0:         # errors
        print(f'Error with: {i_subj_id}')
    return


################################################################################################################
## Main


def main():
    
    # Find all the T1w
    all_anat = findListOfAnatomical(Path_in_raw, identifier='nii.gz')

    for i_anat in all_anat:
        i_subj_id = (i_anat.split('/raw/')[1]).split('/BCP/')[1].split('/')[1]
        # print(i_subj_id)
        

        ##### T1w #####
        # Compose output filename
        i_name = os.path.basename(i_anat)[:-7]
        i_t1w_filename = opj(Path_out_T1w, 'BCP_sub' + i_subj_id + '_name' + i_name + '.nii.gz')
        if not os.path.exists(i_t1w_filename):

            bash_command = f"mri_convert --conform --resample_type cubic {i_anat} {i_t1w_filename}"     # > {Logs_dir}{i_subj_id}.txt"
            process = subprocess.run(bash_command.split(),
                            stdout=subprocess.PIPE,
                            universal_newlines=True)
            # time_needed = '{:.1f}'.format(timedelta(seconds=(time.time() - start_time)).total_seconds())
            # print('Done! [Tot: ' + time_needed + ' sec.]')

            if process.returncode != 0:         # errors
                print(f'Error in the mri_convert: {i_subj_id}')
                break
        

        ##### GT #####
        # Create a folder with the subject ID in 'GT'
        i_gt_folder = opj(Path_out_GT, i_subj_id)
        if not os.path.exists(i_gt_folder):
            os.mkdir(i_gt_folder)

        # Call the SynthStrip with os
        i_ss_file = opj(i_gt_folder, 'BCP_sub' + i_subj_id + '_name' + i_name + '_mask_ss.nii.gz')
        if not os.path.exists(i_ss_file):

            bash_command = f"mri_synth_strip --input {i_t1w_filename} --output {temp_file} --mask {i_ss_file}"
            process = subprocess.run(bash_command.split(),
                            stdout=subprocess.PIPE,
                            universal_newlines=True)
            # time_needed = '{:.1f}'.format(timedelta(seconds=(time.time() - start_time)).total_seconds())
            # print('Done! [Tot: ' + time_needed + ' sec.]')

            if process.returncode != 0:         # errors
                print(f'Error in the SynthStrip: {i_subj_id}')
                break

            # Load the mask and save it as the opposite
            mask = nib.load(i_ss_file)
            mask_data = -mask.get_fdata()
            mask = nib.Nifti1Image(mask_data, mask.affine, mask.header)
            nib.save(mask, i_ss_file)

        
        ##### T1w masked #####
        i_t1w_filename_masked = i_t1w_filename[:-7] + '_masked.nii.gz'
        if not os.path.exists(i_t1w_filename_masked):

            # Mask with the SynthStrip mask
            mask = nib.load(i_ss_file)
            mask_data = mask.get_fdata()
            nii = nib.load(i_t1w_filename)
            nii_data = nii.get_fdata()
            nii_data[mask_data < 0] = 0

            # # Mask cerebellum with LOD_Brain -> doesn't work: it creates holes in the brain
            # with tmp.TemporaryDirectory() as tmpdir:

            #     # Compute the segmentation mask
            #     i_pred_path, gt_pp = inference_on_volume('7im5hf6z', 
            #                                             i_t1w_filename, 
            #                                             tmpdir.name, 
            #                                             POST_PROCESSING=True, 
            #                                             print_outcome=False, 
            #                                             save_T1w=False)
            #     nii_data[gt_pp == 5] = 0      # cerebellum
            #     nii_data[gt_pp == 6] = 0      # brainstem

            # Save
            nii = nib.Nifti1Image(nii_data, nii.affine, nii.header)
            nib.save(nii, i_t1w_filename_masked)
                
    return


if __name__ == '__main__':

    main()

    # I need a list of 10 volumes I can use for testing.
    # I want the volumes to be with different ages.

        
    # Find all the T1w
    all_anat = findListOfAnatomical(Path_out_T1w, identifier='nii.gz')
    all_anat = [i for i in all_anat if '_masked.nii.gz' not in i]
    all_anat = [i for i in all_anat if 'mo_' in i]

    # Find the months in "-xxmo_" in new csv
    all_months = pd.DataFrame(columns=['sub', 'month', 'filename'])
    for i_anat in all_anat:
        i_df = pd.DataFrame(columns=['sub', 'month', 'filename'])
        i_name = os.path.basename(i_anat)
        i_month = [i for i in i_name.split('-') if 'mo_' in i][0]
        try:
            i_month = int(i_month.split('mo_')[0])
        except:
            i_month = int((i_month.split('mo_')[0]).split('_')[1])
        
        i_sub = i_name.split('_sub')[1].split('_')[0]
        i_df['sub'] = [i_sub]
        i_df['month'] = [i_month]
        i_df['filename'] = [i_name]
        all_months = pd.concat([all_months, i_df], ignore_index=True)
        
    # Extract 15 volumes for testing with different ages, covering the whole range
    all_months = all_months.sort_values(by=['month'])
    all_months = all_months.reset_index(drop=True)
    all_months = all_months.drop_duplicates(subset=['month'], keep='first')
    all_months = all_months.reset_index(drop=True)
    all_months = all_months.sort_values(by=['sub'])
    all_months = all_months.reset_index(drop=True)
    all_months = all_months.drop_duplicates(subset=['sub'], keep='first')
    all_months = all_months.reset_index(drop=True)

    # From 'month' extract 15 values uniformly distributed
    all_months = all_months.sort_values(by=['month'])
    all_months = all_months.reset_index(drop=True)

    out_df = pd.DataFrame(columns=['sub', 'month', 'filename'])
    for i in range(0, len(all_months)+1, int(len(all_months) / 10)):
        out_df = pd.concat([out_df, all_months.iloc[i:i+1]], ignore_index=True)
    
    # Add the last one of 'all_months'
    
    # Remove values with months [13, 31, 43, 81]
    for i in [13, 31, 43]:
        out_df = out_df.drop(out_df[out_df['month'] == i].index)    

    # Add months [48, 3, 9, 81]
    out_df = pd.concat([out_df, all_months[all_months['month'] == 3]], ignore_index=True)
    out_df = pd.concat([out_df, all_months[all_months['month'] == 9]], ignore_index=True)
    out_df = pd.concat([out_df, all_months[all_months['month'] == 48]], ignore_index=True)
    out_df = pd.concat([out_df, all_months.iloc[-1:]], ignore_index=True)

    out_df = out_df.sort_values(by=['month'])
    out_df = out_df.reset_index(drop=True)

    print(out_df)

    # Copy the volumes in a new folder
    for i in range(len(out_df)):
        i_file = out_df['filename'][i]

        # Copy the T1w
        i_t1w_filename = opj(Path_out_T1w, i_file)
        i_t1w_filename_new = opj('/analyse/Project0235/segmentator/data/BCP/testing/', i_file)
        shutil.copyfile(i_t1w_filename, i_t1w_filename_new)

    # Save the csv
    out_df.to_csv('/analyse/Project0235/segmentator/data/BCP/testing/testing.csv', index=False)





        
        # if i == 0:
        #     continue    
        
        # Load the T1w
        # T1w = nib.load(opj(Path_in_T1w, os.path.basename(df['T1'][i])))
        # T1w_data = T1w.get_fdata()

        # Load the mask
        # mask = nib.load(opj(Path_in_mask, os.path.basename(df['mask'][i])))
        # mask_data = T1w.get_fdata()
        # assert mask_data.shape == T1w_data.shape, f'The shape of the mask and the T1w are different: {i_subj_ID}'
        # assert mask_data.shape == (256, 256, 256), f'The shape of the mask is not (256,256,256): {i_subj_ID}'
