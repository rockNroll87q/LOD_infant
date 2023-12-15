# LOD_infant
Infant brain segmentation with LOD Brain




## GT

The docker `rocknroll87q/dockerinfant:latest` contains the code to run FreeSurfer Infant version 20200205.
To run with:

~~~
docker run --rm -i \
    -v "{/where_data_is/}:/data/" \
    --env SUBJECTS_DIR=/data/ \
    rocknroll87q/dockerinfant:latest \
    infant_recon_all --s {T1w_file_name} --age {age_in_months}
~~~

The docker expect a folder in `{/where_data_is/}` with the name of the T1w (i.e., `{T1w_file_name}`) and inside the T1w file called `mprage.nii.gz`.