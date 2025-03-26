"""
Created on Thursday - July 13 2024, 14:27:25

@author: Alemu Sisay Nigru, University of Brescia

Description:
    * Convert img and hdr files of iSeg19 data to nii.

Usage:
    
    python img_hdr2nii.py

Notes:
"""


import SimpleITK as sitk
import os

join = os.path.join
#%% training set: convert hdr to nii
hdrpath = r"/InfantBrain/iSeg19/iSeg-2019-Training"
niipath = r"/InfantBrain/iSeg19/niiTr"
labelpath = r"/InfantBrain/iSeg19/labelsTr"

for i in range(1, 11):
    label_name = "subject-" + str(i) + "-label.hdr"
    t1_name = "subject-" + str(i) + "-T1.hdr"
    t2_name = "subject-" + str(i) + "-T2.hdr"
    t1_img = sitk.ReadImage(join(hdrpath, t1_name))
    t2_img = sitk.ReadImage(join(hdrpath, t2_name))
    label_img = sitk.ReadImage(join(hdrpath, label_name))
    t1_savename = "iseg_" + str(i) + "_T1W.nii.gz"
    t2_savename = "iseg_" + str(i) + "_T2W.nii.gz"
    label_savename = "iseg_" + str(i) + ".nii.gz"
    sitk.WriteImage(t1_img, join(niipath, t1_savename))
    sitk.WriteImage(t2_img, join(niipath, t2_savename))
    sitk.WriteImage(label_img, join(labelpath, label_savename))


#%% validation set: convert hdr to nii
hdrpath = r"/InfantBrain/iSeg19/iSeg-2019-Validation"
niipath = r"/InfantBrain/iSeg19/niiValid"

for i in range(11, 24):
    t1_name = "subject-" + str(i) + "-T1.hdr"
    t2_name = "subject-" + str(i) + "-T2.hdr"
    t1_img = sitk.ReadImage(join(hdrpath, t1_name))
    t2_img = sitk.ReadImage(join(hdrpath, t2_name))

    t1_savename = "iseg_" + str(i) + "_T1W.nii.gz"
    t2_savename = "iseg_" + str(i) + "_T2W.nii.gz"

    sitk.WriteImage(t1_img, join(niipath, t1_savename))
    sitk.WriteImage(t2_img, join(niipath, t2_savename))
