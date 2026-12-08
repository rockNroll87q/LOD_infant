# Existing CUDA 11 / TensorFlow 2.4 runtime, pinned to the inspected image.
FROM rocknroll87q/cerebrum3t-multisite@sha256:9e391973ea0d0c5d974ce3f1fc2ba782aebdb50e1756a26e104b319eeda749bc

COPY LODi/src/requirements-inference.txt /tmp/requirements-inference.txt
RUN python -m pip install --no-cache-dir -r /tmp/requirements-inference.txt

# inference.py resolves ../trained_model from the current working directory.
COPY LODi/src/ /source/
COPY LODi/trained_model/1ftnu3f6/ /trained_model/1ftnu3f6/
COPY LICENSE /source/LICENSE
WORKDIR /source

# Check startup and the infant checkpoint during the build; no MRI is processed.
RUN python inference.py --help \
 && python -c "from inference import load_training_model; model, _ = load_training_model('1ftnu3f6'); print('Infant model loaded:', model.input_shape, model.output_shape)"

ENTRYPOINT ["python", "/source/inference.py", "--training_name", "1ftnu3f6"]
CMD ["--vol_in", "/data", "--out_folder", "/output"]
