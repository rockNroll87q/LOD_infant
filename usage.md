---
layout: page
title: <a href="https://rocknroll87q.github.io/LOD_infant/">LODi</a>
---

[Back to the project page](https://rocknroll87q.github.io/LOD_infant/)

# Usage

Use the supplied **LODi infant model, `1ftnu3f6`**, to segment T1-weighted infant MRI. The code and checkpoint are included in the repository.

## 1. Install from source

Use **Python 3.8 on Linux x86-64**. From a terminal:

```bash
git clone --branch main https://github.com/rockNroll87q/LOD_infant.git
cd LOD_infant/LODi/src

python3.8 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade "pip<25.1"
python -m pip install -r requirements-inference.txt
```

`requirements-inference.txt` contains the inference dependencies, including TensorFlow 2.4.1 and the matching TensorFlow Addons 0.12.1. Use it for this tutorial; the larger `requirements.txt` records the research environment.

### Check the installation without processing an MRI

Run these commands from `LODi/src`:

```bash
python -m pip check
python inference.py --help
python -c "from inference import load_training_model; model, _ = load_training_model('1ftnu3f6'); print('Infant model loaded:', model.input_shape, model.output_shape)"
python -m unittest discover -s tests -v
```

The model-loading command should print input shape `(None, 256, 256, 256, 1)` and output shape `(None, 256, 256, 256, 7)`. The tests use small synthetic data to check control flow and image coordinates. These checks do not run a segmentation and were completed with Python 3.8.20 on Linux x86-64.

## 2. Run the infant model

From `LODi/src`, with the environment activated:

```bash
python inference.py \
  --training_name 1ftnu3f6 \
  --vol_in /absolute/path/sub-01_T1w.nii.gz \
  --out_folder /absolute/path/results
```

For several scans, replace `--vol_in` with a directory containing your T1w `.nii.gz` files. Subdirectories are searched too. Use unique filenames and keep the output folder outside the input directory.

The script defaults to the infant model; the command above makes the choice explicit with `--training_name 1ftnu3f6`. Run from `LODi/src` so the script can find `../trained_model/1ftnu3f6`.

## 3. Docker

The Dockerfile uses the existing CUDA/TensorFlow runtime and installs the inference dependencies, including TensorFlow Addons. It includes the infant checkpoint and selects `1ftnu3f6` automatically. The image is for Linux x86-64; GPU execution requires an NVIDIA GPU with Docker GPU support.

From the repository root (`LOD_infant`), build it:

```bash
docker build --platform linux/amd64 -t lodi-infant:local .
```

The build checks script startup and loads the infant checkpoint without processing an MRI. You can also check the command after building:

```bash
docker run --rm --platform linux/amd64 lodi-infant:local --help
```

To process a directory of scans:

```bash
LODI_INPUT=/absolute/path/t1w_inputs
LODI_OUTPUT=/absolute/path/results
mkdir -p "$LODI_OUTPUT"

docker run --rm --gpus all \
  -v "$LODI_INPUT:/data:ro" \
  -v "$LODI_OUTPUT:/output" \
  lodi-infant:local
```

For one scan, add `--vol_in /data/sub-01_T1w.nii.gz --out_folder /output` after the image name. The infant model remains selected.

The base image's availability and configuration were checked. Docker build/run validation requires a Docker-enabled machine; it was not executed in the documentation-check environment.

## 4. Singularity

On a machine with the Docker image above and access to its running Docker daemon, convert it to a Singularity image:

```bash
singularity build LODi.sif docker-daemon:lodi-infant:local
```

You can then copy `LODi.sif` to your Linux GPU machine or cluster. Set the input and output paths, then run:

```bash
LODI_INPUT=/absolute/path/t1w_inputs
LODI_OUTPUT=/absolute/path/results
mkdir -p "$LODI_OUTPUT"

singularity exec --cleanenv --nv \
  -B "$LODI_INPUT:/data:ro" \
  -B "$LODI_OUTPUT:/output" \
  --pwd /source \
  LODi.sif \
  python /source/inference.py \
  --training_name 1ftnu3f6 \
  --vol_in /data \
  --out_folder /output
```

For a startup check without processing an MRI, replace the arguments after `inference.py` with `--help`. Keep `--pwd /source`: it is needed for model discovery. The conversion syntax follows the [SingularityCE documentation](https://docs.sylabs.io/guides/latest/user-guide/singularity_and_docker.html#containers-cached-by-the-docker-daemon); conversion/execution was not tested here.

## Output

Results are saved in a timestamped folder, for example `results/testing_YYYY-MM-DD_HH-MM-SS/`:

- `<input_name>_predicted_volume.nii.gz`: the segmentation.
- `<input_name>_prob_map_volume.nii.gz`: the class maps saved with default postprocessing.

| Label | Structure |
| --- | --- |
| 0 | Background |
| 1 | White matter |
| 2 | Ganglia |
| 3 | Gray matter |
| 4 | Ventricles |
| 5 | Cerebellum |
| 6 | Brain stem |

The script crops/pads the input to **256 × 256 × 256** and converts it to LIA orientation. Outputs stay in that processed grid; they are not restored to the original image grid. Check that cropping does not remove brain tissue.

Postprocessing is enabled by default. Use `--no_post` to disable it; only the segmentation is then saved. The class maps saved with default postprocessing are smoothed/filtered and are not renormalized across classes.

Full inference needs substantially more memory than the startup checks. Use a suitable GPU workstation or cluster for processing. The checks above verify dependency installation, script startup and infant checkpoint loading; they do not establish segmentation accuracy.
