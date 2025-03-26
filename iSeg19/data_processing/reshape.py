'''
Created on Thursday - Aug 20 2024, 13:45:23

@author: Alemu Sisay Nigru, University of Brescia

Description:
    * Reshape iSeg predicted volumes from 255x255x255 back to its original iSeg size

Usage:
    cd /LOD_infant/iSeg19/data_processing/
    python reshape.py
Note: Should run on infantfreesurfer environment
'''
import os
import subprocess

def run_mri_convert(original, conform, output):
    """
    Runs the mri_convert command with the specified parameters.

    Args:
        original: Path to the original image.
        conform: Path to the image to conform to.
        output: Path to the output image.
    """
    bash_command = "mri_convert --resample_type cubic --reslice_like   {} {} {}".format(conform, original, output)
    try:
        subprocess.run(bash_command, shell=True, check=True)
    except subprocess.CalledProcessError as e:
        print("Error running mri_convert for {}: {}".format(original,e))

def process_images(original_dir, conform_dir, output_dir):
    """
    Processes images in the specified directories.

    Args:
        original_dir: Directory containing the original images.
        conform_dir: Directory containing the conform images.
        output_dir: Directory to save the output images.
    """
    for filename in os.listdir(original_dir):
        if filename.endswith(".nii.gz"):
            original_path = os.path.join(original_dir, filename)
            f_name = filename.split('_')[1]
            conform_path = os.path.join(conform_dir, 'iseg_'+f_name+'_T1W.nii.gz') 
            output_path = os.path.join(output_dir, 'iseg_'+f_name+'_T1W.nii.gz')
            run_mri_convert(original_path, conform_path, output_path)

if __name__ == "__main__":
    original_dir = "/InfantBrain/iSeg19/predicted/Aug/lod_infant_iSeg/"
    conform_dir = "/InfantBrain/iSeg19/niiTr"
    output_dir = "/InfantBrain/iSeg19/predicted/orignal_size"

    # Create output directory if it doesn't exist
    os.makedirs(output_dir, exist_ok=True) 

    process_images(original_dir, conform_dir, output_dir)