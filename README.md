# LOD_infant
Infant brain segmentation with LOD Brain


# <p align="center">LODi</p>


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

Nigru, AS., Svanera, M., Dibble, A., Dalby C.,  Savardi, M., Benini, S. (2026). Rewiring Development in Brain Segmentation: Leveraging Adult Brain Priors for Enhancing Infant MRI Segmentation, https://arxiv.org/abs/2510.09306

```
@misc{nigru2026rewiringdevelopmentbrainsegmentation,
      title={Rewiring Development in Brain Segmentation: Leveraging Adult Brain Priors for Enhancing Infant MRI Segmentation}, 
      author={Alemu Sisay Nigru and Michele Svanera and Austin Dibble and Connor Dalby and Mattia Savardi and Sergio Benini},
      year={2026},
      eprint={2510.09306},
      archivePrefix={arXiv},
      primaryClass={eess.IV},
      url={https://arxiv.org/abs/2510.09306}, 
}
```
