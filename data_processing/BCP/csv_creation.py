#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Wednesday - May 01 2024, 08:06:31

@author: Alemu Sisy Nigru, University of Brescia

"""

import pandas as pd
from pathlib import Path
import os

## Paths and Constants
Data_path = "/InfantBrain/BCP_T1w"
GT_path = "/InfantBrain/BCP_GT/GT"
# GT_path = '/InfantBrain/iSeg19/BCP_GT_4class'
save_path = "/InfantBrain/csv"


def generate_csv(gt_path, t1_path):

    dataset = []
    # Look for all the subjects
    for name in os.listdir(GT_path):
        if name.startswith("MNBCP"):
            site = "UMN"
        else:
            site = "UNC"
        # Navigate the T1w volumes in each subjects
        for p_t1 in Path(Data_path).glob(f"%s/*T1w.nii.gz" % (name)):
            # Compose the GT file name
            gt_name = str(p_t1.name)
            p_gt = Path(GT_path).joinpath(Path(name, gt_name))
            # Check both volumes are exist
            if p_gt.exists() and p_t1.exists():
                dataset.append(["BCP", p_t1.as_posix(), p_gt.as_posix(), "", site])
    return dataset


def main():
    # Iterate to all volumes and collect pathes
    dataset = generate_csv(Data_path, GT_path)
    df = pd.DataFrame(dataset, columns=["database", "T1Path", "GTPath", "set", "site"])
    df["set"] = df.index.to_series().apply(
        lambda x: "train"
        if x < df.shape[0] * 0.7
        else "valid"
        if x < df.shape[0] * 0.85
        else "test"
    )
    df.to_csv(f"{save_path}/BCP.csv", index=False)
    #df.to_csv(f"{save_path}/BCP_iSeg19.csv", index=False)
    print(f"Done! Your csv file is saved at {save_path} as BCP.csv")
    return


if __name__ == "__main__":
    main()
