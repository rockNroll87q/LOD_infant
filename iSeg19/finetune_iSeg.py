"""
Created on Thursday - July 13 2024, 14:27:25

@author: Alemu Sisay Nigru, University of Brescia

Description:
    * Finetune LOD-infant on iSeg data

Usage:
    
    python finetune_iSeg.py

Notes:
"""

import os
import pandas as pd
from pathlib import Path
import sys
import nibabel as nib
import numpy as np

sys.path.append(f"{Path(os.getcwd()).parent}/LOD-Brain/src")
from LOD_Brain.model import layers
from LOD_Brain.model import losses
from LOD_Brain.python_utils import (
    select_colors_from_gt_slice,
    color,
    format_prediction_into_gif,
)
from LOD_Brain.model.network import build_model
import tensorflow as tf

from scipy import stats
import matplotlib.pyplot as plt
from loguru import logger
from LOD_Brain.config import Config
from LOD_Brain.model.utils import freeze_level_lte
from datetime import datetime
import yaml
from os.path import join as opj
from LOD_Brain.data import dataset_manager
from LOD_Brain.data.augmentation import LODInfantAugmenter
from tensorflow.keras.callbacks import (
    ModelCheckpoint,
    ReduceLROnPlateau,
    TensorBoard,
    EarlyStopping,
)
import wandb
from wandb.keras import WandbCallback

_args_system = {}


def _process_system_args():
    global _args_system
    for num, arg in enumerate(sys.argv):
        if "help" in arg:
            show_help()
            sys.exit()
        if arg.startswith(("-", "--")):
            try:
                current_arg = arg.split("=")
                _get_type = current_arg[0].replace("-", "")
                if not validate_config_arg(_get_type):
                    logger.warning(
                        f'The argument "{_get_type}" is not present in the configuration. Is there a typo?'
                    )
                    sys.exit()

                get_type = _get_type.split(".")

                if get_type[0] not in _args_system:
                    _args_system[get_type[0]] = {}
                if len(get_type) == 1:
                    _args_system[get_type[0]] = current_arg[0]
                if len(get_type) == 2:
                    if len(get_type) == 2:
                        if (
                            "[" in current_arg[1]
                        ):  # convert a list-like string in a python list.
                            _args_system[get_type[0]][get_type[1]] = eval(
                                current_arg[1]
                            )
                        else:
                            _args_system[get_type[0]][get_type[1]] = current_arg[1]
            except ValueError:
                pass


def train_model(config: Config, model, ds_train, ds_val, class_weights):
    """
    Train a single pre-instantiated model
    :param config: config object
    :param model: tf model
    :param ds_train: tf.data
    :param ds_val: tf.data
    :param class_weights: class weights to feed the fit function
    :return:
    """
    model.summary(
        print_fn=lambda x: logger.info(x), line_length=120
    )  # log the summary of the model
    STEPS_PER_EPOCH = config.finetuning.train_size // config.finetuning.batch_size
    # Callbacks
    wandb_callback = WandbCallback(
        monitor="val_loss",
        verbose=0,
        mode="auto",
        save_weights_only=True,
        log_weights=True,
        log_gradients=False,
        save_model=False,
        log_batch_frequency=int(config.finetuning.validation_freq * STEPS_PER_EPOCH),
    )
    # TODO: Add a callback to log the result volume of a segmentation test (on wandb via a LambdaCallback)
    tb_callback = TensorBoard(
        log_dir=(config.finetuning.exp_path.parent / "logs").as_posix(),
        histogram_freq=0,
        # profile_batch='10, 15'
    )
    checkpoint_filepath = (
        config.finetuning.exp_path
        / "checkpoints"
        / "model.{epoch:02d}-{val_compute_per_channel_dice:.4f}"
    ).as_posix()
    checkpointer = ModelCheckpoint(
        filepath=checkpoint_filepath,
        monitor="val_compute_per_channel_dice",
        save_best_only=True,  # config.finetuning.save_train_best_model_only,            #True,
        mode="max",
        save_freq="epoch",  # int(config.training.validation_freq * STEPS_PER_EPOCH),
        verbose=1,
        save_format="tf",
    )

    def log_wandb_mask(epoch, logs):
        if not epoch % config.finetuning.validation_freq:
            # Use the model to predict the values from the validation dataset.
            vol = next(ds_val.as_numpy_iterator())
            segm = model.predict(vol[0])

            out = format_prediction_into_gif(vol[0], segm)
            gt = format_prediction_into_gif(vol[0], vol[1])

            # log all composite images to W&B
            wandb.log({"predictions": wandb.Video(out, fps=4, format="gif")})
            wandb.log({"gt": wandb.Video(gt, fps=4, format="gif")})

    im_callback = tf.keras.callbacks.LambdaCallback(on_epoch_end=log_wandb_mask)

    earlystopper = EarlyStopping(
        monitor="val_loss", patience=10, verbose=1, restore_best_weights=True
    )
    reduce_lr = ReduceLROnPlateau(
        monitor="val_loss", factor=0.25, patience=5, min_lr=1e-7, verbose=1
    )

    # Training loop
    model.fit(
        ds_train,
        steps_per_epoch=config.finetuning.train_size // config.finetuning.batch_size,
        epochs=config.finetuning.epochs,
        validation_data=ds_val,
        validation_steps=config.finetuning.validation_steps,
        validation_freq=config.finetuning.validation_freq,
        callbacks=[
            tb_callback,
            wandb_callback,
            reduce_lr,
            earlystopper,
            checkpointer,
            im_callback,
        ],
        # class_weight = class_weights,
        verbose=2,
    )


def main():
    config = Config()
    config.data.Path_in_csv = "/InfantBrain/csv"
    # config.data.Filename_csv = "BCP_iSeg_sku_str.csv" #iSeg19.csv
    config.data.Filename_csv = "iSeg19.csv"
    # config.data.Filename_csv = "BCP_iSeg19_6months.csv"
    config.data.Path_in_data = "/InfantBrain/iSeg19/Processed"
    config.data.Inh_vol_path = "/InfantBrain/inhomogeneity.npy"
    # config.network.num_classes = 7
    config.network.num_classes = 4
    config.augment.augmentation = True
    # config.finetuning.train_size = 0.7
    # config.training.train_size = 0.7
    # weights_file = "/LOD_infant/LOD-Brain/trained_model/1ftnu3f6/checkpoints/model.47-0.92968.h5"
    weights_file = "/LOD_infant/iSeg19/wandb/run-20250226_110056-1sgdy40h/files/checkpoints/model.48-0.9467"
    config.finetuning.weights_path = weights_file
    wandb.init(entity="po_unibs", project="iSeg19", name="iSeg")
    # Config is a variable that holds and saves hyperparameters and inputs
    wandb.run.config.update(config.dict(), allow_val_change=True)
    wandb.run.name = (
        f'{datetime.now().strftime("%m%d.%H%M%S")}_lv{config.network.num_levels}_'
        f'{"c2f_" if config.finetuning.coarse_to_fine else ""}id{wandb.run.id}'
    )
    wandb.run.save()
    config.exp_name = wandb.run.name if wandb.run.name else wandb.run.id
    tf.random.set_seed(config.seed)
    np.random.seed(config.seed)

    config.finetuning.exp_path = Path(wandb.run.dir)
    with open(config.finetuning.exp_path.parent / "config.yaml", "w") as f:
        yaml.dump(config.dict(), f, sort_keys=False)
    # logger file handler
    logger.add(opj(config.finetuning.exp_path.as_posix(), config.exp_name + ".log"))
    logger.info(f"Config: {config}")

    # Find a GPU available and set others not visible
    logger.info("\n\n\n******** Run started ********")
    logger.info("%10s : %s" % ("Running on", os.uname()[1]))
    logger.info("Command line: " + sys.executable + " " + " ".join(sys.argv))
    # python_utils.findGPUtoUse()

    # Retrieve all the volume pathways from the csv and other attributes
    logger.info("\n\n\n******** Dataset preparation ********")
    dataset = dataset_manager.prepareDataset(config)
    config.finetuning.train_size = len(dataset["X_train_paths"])

    # Create TF datasets for train and valid sets
    augmenter = LODInfantAugmenter.get_augmenter(
        dataset["inhomogeneity_volume"], config.augment
    )
    ds_train, ds_valid = dataset_manager.TFDatasetGenerator(config, dataset, augmenter)

    custom_objects = {
        "Plain": layers.Plain,
        "BottleNeck": layers.BottleNeck,
        "UpPlain": layers.UpPlain,
        "UpBottleNeck": layers.UpBottleNeck,
        "per_channel_dice_loss": losses.per_channel_dice_loss,
        "tversky_metric": losses.tversky_metric,
        "jaccard_metric": losses.jaccard_metric,
        "compute_per_channel_dice": losses.compute_per_channel_dice,
    }
    logger.info(f"Load weights from {weights_file}")
    model = tf.keras.models.load_model(weights_file, custom_objects=custom_objects)
    x = tf.keras.layers.Conv3D(
        filters=config.network.num_classes,
        kernel_size=(1, 1, 1),
        activation="softmax",
        kernel_initializer=config.network.kernel_initializer,
        kernel_regularizer=tf.keras.regularizers.L2(config.network.kernel_regularizer),
        name=f"main_output_iseg19",
    )(model.layers[-2].output)
    model = tf.keras.models.Model(model.layers[0].input, x)

    ft_config = config.copy()
    ft_config.finetuning.lr = 1e-4  # original: 1e-3
    ft_config.finetuning.epochs = 100
    ft_config.augment.augmentation = True
    (ft_config.finetuning.exp_path / "checkpoints").mkdir(parents=True, exist_ok=True)
    logger.info(f"\n\n\n******** Finetuning ********")
    opt = model._get_optimizer(config.finetuning.optimizer)
    opt.lr.assign(ft_config.finetuning.lr)
    model.compile(
        optimizer=opt,
        loss=losses.losses_dict[config.finetuning.ft_loss],
        metrics=list(losses.metrics_dict.values()),
    )
    train_model(ft_config, model, ds_train, ds_valid, dataset["class_weights"])


if __name__ == "__main__":
    # _process_system_args()
    main()
