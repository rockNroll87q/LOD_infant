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

    df = pd.read_csv('/analyse/Project0235/segmentator/data/BCP/analysis/image03_age.csv', low_memory=False)
    age = df[df['T1w_path'] == subj_id]['Age'].values[0]
    print(age)

    return


if __name__ == '__main__':

    parser = argparse.ArgumentParser(description='Find age of the subject') 
    parser.add_argument('--subj_id', help='subj_id', required=True)     # ex. 'BCP_subMNBCP272097_nameBSLERP_272097-20150316_2_T1w'
    subj_id = parser.parse_args().subj_id

    main(subj_id)
