#!/bin/bash

# Script to obtain the GT from intantSurfer_GT.sh.
# To run on the hpc grid or local pc with:

# $ cd '/analyse/Project0235/segmentator/data/BCP/src/'
# $ bash ./infantSurfer_GT.sh


# bash
# clear
# sleep 2200
# cd '/analyse/Project0235/segmentator/data/BCP/src/'
# bash ./infantSurfer_GT.sh


# See '/analyse/Project0235/inference/data/glasgow/3T/src/fs_to_mrbrains.py'

# Export paths
SUBJ_NII_DIR="/analyse/Project0235/segmentator/data/BCP/T1w/"
export OUT_DIR="/analyse/Project0235/segmentator/data/BCP/GT/"
export LOGS_DIR="/analyse/Project0235/segmentator/data/BCP/logs/infantSurfer_GT_output/"
export OUT_IDENTIFIER="iS_7classes.nii.gz"
export TMP_FOLDER=$OUT_DIR"_tmp_infantSurfer_MS/"          # Inside the OUT_DIR: runnable on multiple machine
export FIND_AGE="/analyse/Project0235/segmentator/data/BCP/src/find_age.py"
# if command -v python3 &> /dev/null; then
#     export PYTHON_RUN=python3 
# else
#     export PYTHON_RUN=/home/micheles/anaconda3/bin/python3.8
# fi
export PYTHON_RUN=/home/micheles/anaconda3/bin/python3.8
PARALLEL="/analyse/Project0204/packages/parallel/parallel-20191222/src/parallel"

N_THREADS=5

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
    # $4: $I_SUBJ_CODE

    FULL_FILENAME_OUT=$2
    I_SUBJ_FILENAME=$3
    I_SUBJ_CODE=$4
    I_OUT_TMP_FOLDER=$TMP_FOLDER$I_SUBJ_FILENAME"/"
    
    # If the temp output folder does not exist then calculate the brainMask (means doing it by someone)
    if [ ! -d $I_OUT_TMP_FOLDER ]; then
    
        # If output does not exist then calculate the brainMask (means already done it)
        if [ ! -f $FULL_FILENAME_OUT ]; then

            echo $1
            SECONDS=0
            
            # Create out if they do not exist -> exists already for sure
            I_SUBJ_OUT_DIR=$OUT_DIR$I_SUBJ_CODE"/"
            if [ ! -d $I_SUBJ_OUT_DIR ]; then
                mkdir $I_SUBJ_OUT_DIR
            fi
            if [ ! -d $I_OUT_TMP_FOLDER ]; then
                mkdir $I_OUT_TMP_FOLDER
            fi

            # Copy T1w in the tmp folder
            cp $1 $I_OUT_TMP_FOLDER"/mprage.nii.gz"

            # Find the age of the participant
            AGE=$($PYTHON_RUN $FIND_AGE --subj_id $1)

            # If 'AGE' == 0, return an error
            if [ $AGE -eq 0 ]; then
                echo "Error with "$I_SUBJ_FILENAME
                return
            fi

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
            OUT_INFANT_SF_TMP=$I_OUT_TMP_FOLDER"work/"$I_SUBJ_FILENAME"/mri/aseg.mgz"
            OUT_INFANT_SF=${FULL_FILENAME_OUT%"iS_7classes.nii.gz"}"iS_aseg_NS.mgz"
            if [ -f $OUT_INFANT_SF_TMP ]; then
                # Keep these files: 'aseg.mgz' back to native space
                mri_vol2vol --mov $OUT_INFANT_SF_TMP --targ $I_OUT_TMP_FOLDER"mprage.nii.gz" --regheader --o $OUT_INFANT_SF --no-save-reg --nearest > $I_OUT_TMP_FOLDER"conv_aseg.txt"

                # Convert 'aseg_NS.mgz' to 'iS_7classes.nii.gz'
                $PYTHON_RUN -W ignore "/analyse/Project0235/segmentator/src/utils/fs_to_mrbrains.py" --path_in=$OUT_INFANT_SF --path_out=$FULL_FILENAME_OUT --conversion="aseg_to_mrbr_infantSurfer" > $I_OUT_TMP_FOLDER"iS_7classes.txt"
            else
                echo "Error with "$I_SUBJ_FILENAME
            fi

            # Delete tmp files
            rm -r $I_OUT_TMP_FOLDER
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
    I_SUBJ_CODE=$(echo `basename "$I_SUBJ_FILENAME"` | cut -d "_" -f 2 | cut -d "b" -f 2)
    FULL_FILENAME_OUT=$OUT_DIR$I_SUBJ_CODE"/"$I_SUBJ_FILENAME"_"$OUT_IDENTIFIER
    
    # Run threads relative to skull stripping
    gt_estimation_function $1 $FULL_FILENAME_OUT $I_SUBJ_FILENAME $I_SUBJ_CODE

}
export -f grab_and_run_function

# $PARALLEL --jobs $N_THREADS "grab_and_run_function {}" ::: $SUBJ_NII_DIR*
find $SUBJ_NII_DIR -type f -name "*T1w.nii.gz" | $PARALLEL --jobs $N_THREADS "grab_and_run_function {}"
# find /mnt/DATA/dataset/ABCD_v50/T1w/ -type f -name "*.nii.gz" | parallel --jobs 2 "sleep 1;echo {}"

echo "ALL DONE"








# Need to add:
    # SINGULARITYENV_PREPEND_PATH=/usr/local/fsl/bin/ 
# and remove "--cleanenv"
# If version is older than 4.x

                # docker run --rm -it \
                #     --mount type=bind,source=/analyse/Project0235/_tmp_infantSurfer_MS/,target=/data \
                #     --env SUBJECTS_DIR=/data/ \
                #     ubuntu:latest \
                #     rocknroll87q/dockerinfant:latest \
                #     infant_recon_all --s $I_SUBJ_FILENAME --age $AGE > $LOGS_DIR$I_SUBJ_FILENAME"_iS_out_log.txt"
                #     -v "/home/micheles/Desktop/:/data/" \

## Example
# A=/mnt/DATA/dataset/ABCD_v50/T1w/ABCDv5.0_NDARINVZZZP87KR_baselineYear1Arm1_ABCD-MPROC-T1_20170804123.nii.gz
# I_SUBJ_FILENAME=$(echo `basename "$A"`)
# I_SUBJ_FILENAME=${I_SUBJ_FILENAME%".nii.gz"}
# FULL_FILENAME_OUT=$OUT_DIR$I_SUBJ_FILENAME"/"$OUT_IDENTIFIER

            # recon-all -all -expert "/analyse/Project0235/segmentator/src/utils/FS_options.opts" -i $1 -subjid $I_SUBJ_FILENAME -openmp $N_MULTI_OPENMP > $LOGS_DIR$I_SUBJ_FILENAME"_FS_out_log.txt"




            # Keep these files: 'aseg.mgz', 'aparc+aseg.mgz', and 'brainmask.mgz' (converted in native space)
            # Convert FS's results back to native space
            # mri_vol2vol --mov $I_OUT_TMP_FOLDER"work/"$I_SUBJ_FILENAME"/mri/aseg.mgz" --targ $I_OUT_TMP_FOLDER"mprage.nii.gz" --regheader --o $I_SUBJ_OUT_DIR"iS_aseg_NS.mgz" --no-save-reg --nearest > $I_OUT_TMP_FOLDER"conv_aseg.txt"
            # mri_vol2vol --mov $I_OUT_TMP_FOLDER"work/""brainmask.mgz" --targ $I_OUT_TMP_FOLDER"work/rawavg.mgz" --regheader --o $I_SUBJ_OUT_DIR"FS_brainMask_NS.mgz" --no-save-reg > $I_OUT_TMP_FOLDER"conv_brainmask.txt"
            # mri_vol2vol --mov $I_OUT_TMP_FOLDER"work/""aparc+aseg.mgz" --targ $I_OUT_TMP_FOLDER"work/rawavg.mgz" --regheader --o $I_SUBJ_OUT_DIR"FS_aparc+aseg_NS.mgz" --no-save-reg --nearest > $I_OUT_TMP_FOLDER"conv_aparc.txt"
            # Convert 'FS_aparc+aseg_NS.mgz' to 'FS_a+a_7classes.nii.gz'
            # $PYTHON_RUN -W ignore "/analyse/Project0235/segmentator/src/utils/fs_to_mrbrains.py" --path_in=$I_SUBJ_OUT_DIR"FS_aparc+aseg_NS.mgz" --path_out=$4 --conversion="aa_to_mrbr" > $I_OUT_TMP_FOLDER"FS_a+a_7classes.txt"


## The script below is running well, but it doesn't consider the different time segmentations take.
## $PARALLEL instead spawns a new process when one finishes, keeping the CPUs active and thus saving time
#N_THREADS=20
#(
## For every anat
#for i_subj in $SUBJ_NII_DIR* ; do
#
#    # Decompose 'i_subj' for the folder name and ID
#    I_SUBJ_FILENAME=$(echo `basename "$i_subj"`)
#    I_SUBJ_FILENAME=${I_SUBJ_FILENAME%".nii.gz"}
#    #I_DB=$(echo `basename "$i_subj"` | cut -d "_" -f 1)
#    FULL_FILENAME_OUT=$OUT_DIR$I_SUBJ_FILENAME"/"$OUT_IDENTIFIER
#
#    # Run threads relative to skull stripping
#    ((i=i%N_THREADS)); ((i++==0)) && wait
#    gt_estimation_function $i_subj $FULL_FILENAME_OUT $I_SUBJ_FILENAME &
#done
#)


## initialize and populate an array containing the name of every directory
#cd $SUBJ_NII_DIR
#SUBJ_ARR=$(find '.' -maxdepth 1 -type d)
#
#MRI_PER_NODE=10
#CYCLES="$((${#SUBJ_ARR[@]}/MRI_PER_NODE))"
#
#
#for (( i_cycle=0; i_cycle<$CYCLES; i_cycle++ )); do
#
#    for ${SUBJ_ARR[@]:$i_cycle:$MRI_PER_NODE}; do
#        break
#    done
#done




# For every subject
#for i_subj in $SUBJ_NII_DIR/* ; do
#
#	# Decompose 'i_subj' for the folder name and ID
#	echo $i_subj
#	SUBJ_ID_DATE=$(echo `basename "$i_subj"`)
#	SUBJ_ID=$(echo `basename "$i_subj"` | cut -d "_" -f 2)
#
#	# If folder does not exist then calculate the GT
#    OUT_DIR=$OUT_DIR$SUBJ_ID_DATE
#    if [ ! -d "$OUT_DIR" ]; then
#
#        # Compose the name 'UNI' and 'INV2'
#		UNI=$SUBJ_NII_DIR$SUBJ_ID_DATE"/UNI_Images/"$SUBJ_ID"_ANAT_mp2rage_sag_p3_0.6mm_UNI_Images_crop_db_denoised.nii.gz"
#
#		# Run FS command
#        recon-all -all -i $UNI -subjid $SUBJ_ID_DATE -openmp 2 > $LOGS_DIR$SUBJ_ID_DATE"_FS_out_log.txt"
#	fi
#done

#echo "ALL DONE"

#    SUBJ_ID=$(echo $SUBJ_ID_DATE | cut -d "_" -f 2)


#-expert "../analyses/FS_options.opts"
