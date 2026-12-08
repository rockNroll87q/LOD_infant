# LODi: infant brain segmentation

LODi segments T1-weighted infant brain MRI using the supplied **infant model, `1ftnu3f6`**.

Implementation of [Rewiring Development in Brain Segmentation: Leveraging Adult Brain Priors for Enhancing Infant MRI Segmentation](https://arxiv.org/abs/2510.09306).

[Project page](https://rocknroll87q.github.io/LOD_infant/)

<p align="center">
  <img src="LODi/misc/fig2.png" width="700" alt="Overview of the LODi framework" />
</p>

## Usage

See the [usage page](https://rocknroll87q.github.io/LOD_infant/usage) for installation and inference instructions.

## Repository contents and data

- `LODi/src/inference.py`: command-line inference.
- `LODi/trained_model/1ftnu3f6/`: infant checkpoint and configuration.
- `LODi/trained_model/7im5hf6z/`: adult checkpoint used for pretraining.
- `LODi/src/main.py` and `LODi/src/LODi/`: research training code and shared modules.
- `data_processing/` and `iSeg19/`: research data preparation and experiment scripts.

Training datasets are obtained separately; see the [paper](https://arxiv.org/abs/2510.09306) for details. Training scripts retain experiment-specific paths and are not a portable training tutorial.

### Reference labels with FreeSurfer Infant

The separate `rocknroll87q/dockerinfant:latest` image runs FreeSurfer Infant version 20200205 for reference-label generation. It is optional and is not required to run the pretrained LODi model.

Place a scan at `/absolute/path/subjects/sub-01/mprage.nii.gz`, then run, replacing `6` with the infant's age in months:

```bash
docker run --rm -i \
  -v "/absolute/path/subjects:/data" \
  --env SUBJECTS_DIR=/data \
  rocknroll87q/dockerinfant:latest \
  infant_recon_all --s sub-01 --age 6
```

Conversion of FreeSurfer output to the seven LODi labels is a separate research-data step.

## Verification

Dependency installation, CLI startup and infant checkpoint loading were checked with Python 3.8.20 on Linux x86-64. Small synthetic regression tests check inference control flow and cropping coordinates without running the neural network:

```bash
# From LODi/src, with the environment activated:
python -m unittest discover -s tests -v
```

The Dockerfile and container paths were inspected; Docker and Singularity build/run checks were not executed because their engines were unavailable. Full segmentation and segmentation accuracy were not evaluated by these setup checks.

## Authors

[Michele Svanera](https://github.com/rockNroll87q) and [Alemu Sisay Nigru](https://github.com/AlexSisay).

## Citation

If you use this code, please cite:

Nigru, A. S., Svanera, M., Dibble, A., Dalby, C., Savardi, M., and Benini, S. (2025). *Rewiring Development in Brain Segmentation: Leveraging Adult Brain Priors for Enhancing Infant MRI Segmentation*. [arXiv:2510.09306](https://arxiv.org/abs/2510.09306).

```bibtex
@misc{nigru2025rewiringdevelopmentbrainsegmentation,
  title={Rewiring Development in Brain Segmentation: Leveraging Adult Brain Priors for Enhancing Infant MRI Segmentation},
  author={Alemu Sisay Nigru and Michele Svanera and Austin Dibble and Connor Dalby and Mattia Savardi and Sergio Benini},
  year={2025},
  eprint={2510.09306},
  archivePrefix={arXiv},
  primaryClass={eess.IV},
  url={https://arxiv.org/abs/2510.09306}
}
```

## License

[MIT](LICENSE).
