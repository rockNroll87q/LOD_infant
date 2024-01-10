#!/usr/bin/env python3
# -*- coding: utf-8 -*-
'''
Created on Monday - January 08 2024, 12:41:48

@author: Michele Svanera, University of Glasgow

Check that each folder has the files:
    iS_7classes.nii.gz
    iS_aseg_NS.mgz
Otherwise, delete the folder.

'''


## Imports


import os, sys
import argparse
from os.path import join as opj

import numpy as np
import nibabel as nib
import matplotlib.pyplot as plt


## Paths and Constants
Path_in = '/analyse/Project0235/segmentator/data/ABCD/GT/'



## Functions



## Main


def main():

    # List of folders
    all_out_folders = os.listdir(Path_in)
    all_out_folders = [f for f in all_out_folders if f[0] != '.' and f[0] != '_']

    for i in all_out_folders:
        
        # Check if the folder has the files
        if not os.path.exists(opj(Path_in, i, 'iS_7classes.nii.gz')) or not os.path.exists(opj(Path_in, i, 'iS_aseg_NS.mgz')):

            # If not, delete the folder
            print('Deleting folder: {}'.format(i))
            os.system('rm -r {}'.format(opj(Path_in, i)))
    
    return


if __name__ == '__main__':

    main()
