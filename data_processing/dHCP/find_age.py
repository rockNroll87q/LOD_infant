#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Tuesday - December 12 2023, 18:16:05

@author: Michele Svanera, University of Glasgow

"""


## Imports

import argparse
import pandas as pd
import numpy as np


## Main
def main(subj_id):

    df = pd.read_csv(
        "/analyse/Project0235/segmentator/data/dHCP/analyses/participants.tsv",
        low_memory=False,
        sep="\t",
    )
    subj_id = (subj_id[4:]).split("_")[0]
    age = df[df["participant_id"] == subj_id]["birth_age"].values[0]
    age = int(np.round(age))
    print(age)

    return


if __name__ == "__main__":

    parser = argparse.ArgumentParser(description="Find age of the subject")
    parser.add_argument(
        "--subj_id", help="subj_id", required=True
    )  # ex. 'BCP_subMNBCP272097_nameBSLERP_272097-20150316_2_T1w'
    subj_id = parser.parse_args().subj_id

    main(subj_id)
