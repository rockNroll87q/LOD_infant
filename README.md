# LOD_infant
Infant brain segmentation with LOD Brain


# <p align="center">LOD-Brain</p>


Visit the [Project page](https://rocknroll87q.github.io/LOD_infant/).

## Description

Implementation of the paper "Rewiring Development in Brain Segmentation: Leveraging Adult Brain Priors for Enhancing Infant MRI Segmentation ([link](https://github.com/rockNroll87q/LOD_infant/)).

<p align="center">
<img src="LODi/misc/fig2.png" width="700" />  
</p>

This repository includes: 

* The trained model in `/trained_model/1ftnu3f6/`
* A notebook for testing the model on a new data
* A `src` folder with the code for training a new model

## Usage

Visit the relative [page](https://rocknroll87q.github.io/LOD_infant/usage) to learn how to use `CEREBRUM-7T` from source code, docker, or singularity.

## Data

Visit the relative [page](https://rocknroll87q.github.io/LOD_infant/data) for all the information needed about the data.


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

## Authors

[Michele Svanera](https://github.com/rockNroll87q)
&
[Alemu Sisay Nigru](https://github.com/AlexSisay)


## Citation

If you find this code useful in your research, please consider citing our paper:

Svanera, M., Savardi, M., Signoroni, A., Benini, S., & Muckli, L. (2024). Fighting the scanner effect in brain MRI segmentation with a progressive level-of-detail network trained on multi-site data. Medical Image Analysis, 93, 103090. https://doi.org/10.1016/j.media.2024.103090

```
@article{SVANERA2024103090,
  title = {Fighting the scanner effect in brain MRI segmentation with a progressive level-of-detail network trained on multi-site data},
  journal = {Medical Image Analysis},
  volume = {93},
  pages = {103090},
  year = {2024},
  issn = {1361-8415},
  doi = {https://doi.org/10.1016/j.media.2024.103090},
  url = {https://www.sciencedirect.com/science/article/pii/S136184152400015X},
  author = {Michele Svanera and Mattia Savardi and Alberto Signoroni and Sergio Benini and Lars Muckli},
  keywords = {3D segmentation, Brain MRI, Progressive level-of-detail architecture, Multi-site learning},
}
```
