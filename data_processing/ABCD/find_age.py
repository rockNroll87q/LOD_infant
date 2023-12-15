#!/usr/bin/env python3
# -*- coding: utf-8 -*-
'''
Created on Tuesday - December 12 2023, 18:16:05

@author: Michele Svanera, University of Glasgow

'''


## Imports

import argparse
import pandas as pd


## Main
def main(subj_id):

    df = pd.read_csv('/analyse/Project0235/segmentator/data/ABCD/analyses/ABCDv5.0_T1w_with_ages.csv')
    print(df[df['T1w_filename'] == subj_id]['PatientAge'].values[0])
    
    return


if __name__ == '__main__':

    parser = argparse.ArgumentParser(description='Find age of the subject')
    parser.add_argument('--subj_id', help='subj_id', required=True)
    subj_id = parser.parse_args().subj_id

    main(subj_id)
