#!/usr/bin/env python3
# -*- coding: utf-8 -*-
'''
Created on Tuesday - December 12 2023, 16:43:44

@author: Michele Svanera, University of Glasgow

# To run on dagobah.

'''


## Imports

import os, sys
import argparse
from os.path import join as opj

import numpy as np
import nibabel as nib
import pandas as pd
import matplotlib.pyplot as plt
from datetime import datetime
import time


## Paths and Constants

Path_in = '/mnt/DATA/dataset/ABCD_v50/misc/'
Path_out = Path_in


## Functions



## Main


def main():

    # Load csv
    df = pd.read_csv(opj(Path_in, 'ABCDv5.0_T1w.csv'))

    df_ages = pd.read_csv(opj(Path_in, 'Package_1222400', 'abcd_tb_tlb01.txt') , sep="\t" )        # tried with: 'abcd_gdtlb01.txt', 'abcd_sst_tlb01.txt'
    df_ages = df_ages.iloc[1:]
    df_ages.reset_index(drop=True, inplace=True)
    df_ages = df_ages.drop(columns=list(set(df_ages.columns) - set(['interview_age', 'subjectkey', 'sex', 'eventname', 'interview_date']))) 
    df_ages = df_ages.rename(columns={'subjectkey': 'subj_id'})
    df_ages['subj_id'] = df_ages['subj_id'].str.replace('_', '')
    df_ages['eventname'] = df_ages['eventname'].str.replace('_', '')

    # df = pd.merge(df_ages, df, on='subj_id', how='inner')
    df_out = pd.DataFrame(columns = list(set(list(df.columns) + list(df_ages.columns))))
    for indx, i_row in df.iterrows():
        i_df_age = df_ages[df_ages['subj_id'] == i_row['subj_id']]
        if len(i_df_age) > 1:           # more visits by the subject: search which one
            i_df_age = i_df_age[i_df_age['eventname'].apply(lambda x: x.lower()) == i_row['visit'].lower()]
        if len(i_df_age) == 1:
            i_df_out = pd.merge(i_df_age, i_row.to_frame().T, on='subj_id', how='inner')
        else:
            i_df_out = i_row.to_frame().T
        df_out = pd.concat([df_out, i_df_out])

        # assert len(i_df_age) == 1, 'Error: more than one row for subject {}'.format(i_row['subj_id'])
        assert len(i_row.to_frame().T) == 1, 'Error: more than one row for subject {}'.format(i_row['subj_id'])
        assert len(i_df_out) == 1, 'Error: more than one row for subject {}'.format(i_row['subj_id'])
        assert i_df_out['visit'].values[0] in i_df_out['T1w_filename'].values[0]    # check that the visit is in the filename

        # Check interview date
        # date_1 = datetime.strptime(i_df_age['interview_date'].values[0], '%m/%d/%Y')
        # date_2 = datetime.strptime(i_row['time_stamp'], '%Y-%m-%d %H:%M:%S')
        # if date_1.date() != date_2.date():
        #     print('Warning: interview date is different from the one in the age file for subject {}'.format(i_row['subj_id']))
        #     print('Date in age file: {}'.format(date_1.date()))
        #     print('Date in T1w file: {}'.format(date_2.date()))
        #     print('')
        # assert date_2.date() == date_1.date(), 'Error: interview date is different from the one in the age file'

    df_out = df_out.drop(columns=['interview_date', 'eventname'])
    df_out = df_out.rename(columns={'time_stamp': 'interview_date'})
    df_out = df_out.rename(columns={'sex': 'PatientSex'})
    df_out = df_out.rename(columns={'interview_age': 'PatientAge'})
    df_out.reset_index(drop=True, inplace=True)

    print('Number of nan in each column:')
    print(df_out.isnull().sum())

    # Save csv
    df_out.to_csv(opj(Path_out, 'ABCDv5.0_T1w_with_ages.csv'), index=False)


    return


if __name__ == '__main__':

    main()
