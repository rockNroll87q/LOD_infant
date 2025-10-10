"""
Created on Thursday - May 16 2024, 14:27:25

@author: Alemu Sisay Nigru, University of Brescia

Description:
    * Extract age information on BCP and save it as csv file

Usage:
    python generate_age_site_info.py

Notes:
"""

import os
import pandas as pd

# path_old_csv = '/root/InfantBrain/csv/BCP.csv'
path_old_csv = "InfantBrain/csv/BCP_iSeg19.csv"
path_raw_csv = "InfantBrain/Rawdata/BCP/image03.txt"
save_path = "InfantBrain/csv"


def extract_age(path_raw, path_csv, save_path):
    """
    Take the path of the raw txt file and a csv file created by
    csv_creation.py and extract age in month.
    """
    df_txt = pd.read_csv(path_raw, sep="\t")
    df_txt = df_txt[1:]
    dataset = pd.read_csv(path_csv)
    all_T1w_path = [i for i in dataset["T1Path"]]
    age = []
    # print(len(all_T1w_path))
    for i_path in dataset["T1Path"]:
        i_name = os.path.basename(i_path)
        try:
            # Extract age from the filename if available
            i_month = [i for i in i_name.split("-") if "mo" in i][0]
        except:
            # get the age from the raw txt file
            sub_id = int(i_path.split("/")[4][5:])
            age.append(
                int(
                    df_txt[df_txt["src_subject_id"] == sub_id].interview_age.unique()[0]
                )
            )
            continue
        try:
            i_month = int(i_month.split("mo")[0])
        except:
            i_month = int((i_month.split("mo")[0]).split("_")[1])
        age.append(i_month)
    dataset.insert(5, "Age", age)
    dataset.to_csv(f"{save_path}/BCP_site_age_info.csv", index=False)
    #dataset.to_csv(f"{save_path}/BCP_iSeg19_site_age_info.csv", index=False)
    print(
        f"Done! Your csv file is saved at {save_path} as BCP_site_age_info.csv"
    )
    return dataset


def main():
    extract_age(path_raw_csv, path_old_csv, save_path)


if __name__ == "__main__":
    main()
