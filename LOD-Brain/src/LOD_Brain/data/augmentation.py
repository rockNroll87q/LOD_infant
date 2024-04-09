#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Wednesday - February 17 2021, 16:40:14

@authors:
* Michele Svanera, University of Glasgow
* Mattia Savardi, University of Brescia

Functions to augment training data.
"""

import numpy as np
from scipy.ndimage import affine_transform
from scipy.ndimage import rotate
import albumentations as albu
from albumentations.core.transforms_interface import ImageOnlyTransform, DualTransform
from LOD_Brain.config import Config
from scipy import stats
from brain.utilities import augmentation

def get_augm_transforms(inho_vol, config: Config, volume_size: int = 256):
    """
    Get the transformations for volume (and mask) augmentation.

    :param inho_vol: inhomogeneity volume
    :param volume_size: size of the volume
    :param config: Config class (with all probabilities stored)
    :return: albumentation composition
    """

    return albu.Compose([

        # Default transformations
        albu.VerticalFlip(p = config.augment.prob_flip),  # sagittal plane
        augmentation.InhomogeneityNoiseAugment(inho_vol, p = config.augment.prob_inho),  # Inhomogeneity noise

        # Geometric transformations
        albu.OneOf([
            albu.GridDistortion(num_steps = 5,
                                distort_limit = (-0.10, +0.10),
                                interpolation = 4,
                                border_mode = 1,
                                p = config.augment.prob_grid),
            albu.RandomResizedCrop(height = volume_size,
                                   width = volume_size,
                                   scale = (0.9, 1.0),
                                   ratio = (0.8, 1.20),
                                   interpolation = 4,
                                   p = config.augment.prob_resi),
            augmentation.RotationAugment(p = config.augment.prob_rota),
            augmentation.TranslationAugment(p = config.augment.prob_tran),
        ], p = config.augment.prob_geom),

        # Color transformations
        albu.OneOf([
            albu.Blur(blur_limit = (3, 3), p = config.augment.prob_blur),
            augmentation.SaltAndPepperNoiseAugment(p = config.augment.prob_salt),
            augmentation.GaussianNoiseAugment(p = config.augment.prob_gaus),
            augmentation.GhostingAugment(p = config.augment.prob_ghos),
            albu.OneOf([                                # half 'interpolation = 0', half 'interpolation = 4'
                albu.Downscale(scale_min = 0.25, 
                                scale_max = 0.75, 
                                interpolation = 0,      # (cv2.INTER_NEAREST)
                                p = 1.),
                albu.Downscale(scale_min = 0.25, 
                                scale_max = 0.75, 
                                interpolation = 4,      # (cv2.INTER_LANCZOS4)
                                p = 1.),
            ], p=config.augment.prob_down),
            augmentation.GammaNoiseAugment(p = config.augment.prob_gamm),
            augmentation.SliceRepetitionNeckNoiseAugment(p = config.augment.prob_neck),
            augmentation.ContrastNoiseAugment(p = config.augment.prob_cont),
            augmentation.SliceSpacingNoiseAugment(p = config.augment.prob_slic),
            augmentation.BiasNoiseAugment(p = config.augment.prob_bias),    
        ], p = config.augment.prob_colo),

    ], p = config.augment.prob_overall)
    