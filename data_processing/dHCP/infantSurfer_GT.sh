#!/bin/bash

# Script to obtain the GT from intantSurfer_GT.sh.
# To run on the hpc grid or local pc with:

# $ cd '/analyse/Project0235/segmentator/data/dHCP/src/'
# $ bash ./infantSurfer_GT.sh

# Export paths
SUBJ_NII_DIR="/analyse/Project0235/segmentator/data/dHCP/T1w/"
export OUT_DIR="/analyse/Project0235/segmentator/data/dHCP/GT/"
export LOGS_DIR="/analyse/Project0235/segmentator/data/dHCP/logs/infantSurfer_GT_output/"
export OUT_IDENTIFIER="iS_7classes.nii.gz"
export OUT_IDENTIFIER_AA="iS_a+a_7classes.nii.gz"
export TMP_FOLDER=$OUT_DIR"_tmp_infantSurfer_MS/"          # Inside the OUT_DIR: runnable on multiple machine
export FIND_AGE="/analyse/Project0235/segmentator/data/dHCP/src/find_age.py"
# if command -v python3 &> /dev/null; then
#     export PYTHON_RUN=python3 
# else
#     export PYTHON_RUN=/home/micheles/anaconda3/bin/python3.8
# fi
export PYTHON_RUN=/home/micheles/anaconda3/bin/python3.8
PARALLEL="/analyse/Project0204/packages/parallel/parallel-20191222/src/parallel"

N_THREADS=3

# change FS local variable (output dir)
# export SUBJECTS_DIR=$TMP_FOLDER

# Create out and tmp folder if they do not exist
if [ ! -d $OUT_DIR ]; then
    mkdir $OUT_DIR
fi
if [ ! -d $TMP_FOLDER ]; then
    mkdir $TMP_FOLDER
fi
if [ ! -d $LOGS_DIR ]; then
    mkdir $LOGS_DIR
fi

gt_estimation_function(){
    # Function to ontbain the FS's GT (and the relabeled)
    # $1: $i_subj (aka T1)
    # $2: $FULL_FILENAME_OUT
    # $3: $I_SUBJ_FILENAME

    I_SUBJ_FILENAME=$3
    I_OUT_TMP_FOLDER=$TMP_FOLDER$I_SUBJ_FILENAME"/"
    
    # If the temp output folder does not exist then calculate the brainMask (means doing it by someone)
    if [ ! -d $I_OUT_TMP_FOLDER ]; then
    
        # If output does not exist then calculate the brainMask (means already done it)
        if [ ! -f $2 ]; then

            echo $1
            SECONDS=0
            
            # Create out if they do not exist
            I_SUBJ_OUT_DIR=$OUT_DIR$I_SUBJ_FILENAME"/"
            if [ ! -d $I_SUBJ_OUT_DIR ]; then
                mkdir $I_SUBJ_OUT_DIR
            fi
            if [ ! -d $I_OUT_TMP_FOLDER ]; then
                mkdir $I_OUT_TMP_FOLDER
            fi

            # Copy T1w in the tmp folder
            cp $1 $I_OUT_TMP_FOLDER"/mprage.nii.gz"

            # Find the age of the participant
            AGE=$($PYTHON_RUN $FIND_AGE --subj_id $I_SUBJ_FILENAME)

            # Check if "docker" is available
            if command -v singularity &> /dev/null; then
                if [[ ! "$HOSTNAME" = *"compute"* ]]; then      # If not a hpc1.compute-* node
                    singularity exec --cleanenv --nv --no-home \
                        -B $TMP_FOLDER:/data/ \
                        --env SUBJECTS_DIR=/data/ \
                        --env APPEND_PATH=/usr/local/fsl/bin \
                        /analyse/Project0235/segmentator/demo/docker_infant/freesurfer-infant-20200205.simg \
                        infant_recon_all --s $I_SUBJ_FILENAME --age $AGE > $LOGS_DIR$I_SUBJ_FILENAME"_iS_out_log.txt"
                else                                            # hpc1.compute-* node
                    singularity exec --cleanenv --no-home \
                        -B $TMP_FOLDER:/data/ \
                        /analyse/Project0235/segmentator/demo/docker_infant/freesurfer-infant-20200205_hcp1 \
                        infant_recon_all --s $I_SUBJ_FILENAME --age $AGE > $LOGS_DIR$I_SUBJ_FILENAME"_iS_out_log.txt"
                fi
            else
                return "singularity not available"
            fi

            # Check if the output is correct
            OUT_INFANT_SF=$I_OUT_TMP_FOLDER"work/"$I_SUBJ_FILENAME"/mri/aseg.mgz"
            if [ -f $OUT_INFANT_SF ]; then
                # Keep these files: 'aseg.mgz' back to native space
                mri_vol2vol --mov $OUT_INFANT_SF --targ $I_OUT_TMP_FOLDER"mprage.nii.gz" --regheader --o $I_SUBJ_OUT_DIR"iS_aseg_NS.mgz" --no-save-reg --nearest > $I_OUT_TMP_FOLDER"conv_aseg.txt"

                # Convert 'aseg_NS.mgz' to 'iS_7classes.nii.gz'
                $PYTHON_RUN -W ignore "/analyse/Project0235/segmentator/src/utils/fs_to_mrbrains.py" --path_in=$I_SUBJ_OUT_DIR"iS_aseg_NS.mgz" --path_out=$2 --conversion="aseg_to_mrbr" > $I_OUT_TMP_FOLDER"iS_7classes.txt"
            else
                echo "Error with "$I_SUBJ_FILENAME
            fi

            # Delete tmp files
            # rm -r $I_OUT_TMP_FOLDER               # Docker prevent to delete the folder
            echo $[$SECONDS/60]"-minutes"
                
        fi
    fi
}
export -f gt_estimation_function

grab_and_run_function(){
    # Function to grab the i_subj and run the GT function: to use with $PARALLEL
    #   IN: $i_subj (i.e., $1)
    #   OUT: ** run GT estimation **
    #   $1: $i_subj (aka T1)

    # Decompose 'i_subj' for the folder name and ID
    I_SUBJ_FILENAME=$(echo `basename "$1"`)
    I_SUBJ_FILENAME=${I_SUBJ_FILENAME%".nii.gz"}
    FULL_FILENAME_OUT=$OUT_DIR$I_SUBJ_FILENAME"/"$OUT_IDENTIFIER
    
    # Run threads relative to skull stripping
    gt_estimation_function $1 $FULL_FILENAME_OUT $I_SUBJ_FILENAME

}
export -f grab_and_run_function

# $PARALLEL --jobs $N_THREADS "grab_and_run_function {}" ::: $SUBJ_NII_DIR*
find $SUBJ_NII_DIR -type f -name "*.nii.gz" | $PARALLEL --jobs $N_THREADS "grab_and_run_function {}"
# find /mnt/DATA/dataset/ABCD_v50/T1w/ -type f -name "*.nii.gz" | parallel --jobs 2 "sleep 1;echo {}"

echo "ALL DONE"





