#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Wednesday - February 17 2021, 16:40:14

@authors:
* Michele Svanera, University of Glasgow
* Mattia Savardi, University of Brescia

Functions to augment training data.
"""


import albumentations as albu
from albumentations.core.transforms_interface import ImageOnlyTransform, DualTransform
from LOD_Brain.config import Config
from brain.utilities import augmentation

from brain.utilities.config import *
from LOD_Brain.config import LODAugmentConfig

def get_augm_transforms(inho_vol, augment: LODAugmentConfig, volume_size: int = 256):
    """
    Get the transformations for volume (and mask) augmentation.

    :param inho_vol: inhomogeneity volume
    :param volume_size: size of the volume
    :param config: Config class (with all probabilities stored)
    :return: albumentation composition
    """

    return albu.Compose([

        # Default transformations
        albu.VerticalFlip(p = augment.prob_flip),  # sagittal plane
        augmentation.InhomogeneityNoiseAugment(inho_vol, p = augment.prob_inho),  # Inhomogeneity noise

        # Geometric transformations
        albu.OneOf([
            albu.GridDistortion(num_steps = 5,
                                distort_limit = (-0.10, +0.10),
                                interpolation = 4,
                                border_mode = 1,
                                p = augment.prob_grid),
            albu.RandomResizedCrop(height = volume_size,
                                   width = volume_size,
                                   scale = (0.9, 1.0),
                                   ratio = (0.8, 1.20),
                                   interpolation = 4,
                                   p = augment.prob_resi),
            augmentation.RotationAugment(p = augment.prob_rota),
            augmentation.FastTranslationAugment(p = augment.prob_tran),
        ], p = augment.prob_geom),

        # Color transformations
        albu.OneOf([
            albu.Blur(blur_limit = (3, 3), p = augment.prob_blur),
            augmentation.SaltAndPepperNoiseAugment(p = augment.prob_salt),
            augmentation.GaussianNoiseAugment(p = augment.prob_gaus),
            augmentation.GhostingAugment(p = augment.prob_ghos),
            albu.OneOf([                                # half 'interpolation = 0', half 'interpolation = 4'
                albu.Downscale(scale_min = 0.25, 
                                scale_max = 0.75, 
                                interpolation = 0,      # (cv2.INTER_NEAREST)
                                p = 1.),
                albu.Downscale(scale_min = 0.25, 
                                scale_max = 0.75, 
                                interpolation = 4,      # (cv2.INTER_LANCZOS4)
                                p = 1.),
            ], p=augment.prob_down),
            augmentation.GammaNoiseAugment(p = augment.prob_gamm),
            augmentation.SliceRepetitionNeckNoiseAugment(p = augment.prob_neck),
            augmentation.ContrastNoiseAugment(p = augment.prob_cont),
            augmentation.SliceSpacingNoiseAugment(p = augment.prob_slic),
            augmentation.FastBiasNoiseAugment(p = augment.prob_bias),    
        ], p = augment.prob_colo),

    ], p = augment.prob_overall)

def get_geometric_transforms(augment: LODAugmentConfig, volume_size: int = 256):
    """
    Get the transformations for volume (and mask) augmentation.

    :param inho_vol: inhomogeneity volume
    :param volume_size: size of the volume
    :param config: Config class (with all probabilities stored)
    :return: albumentation composition
    """

    return albu.Compose([
        # Default transformations
        albu.VerticalFlip(p = augment.prob_flip),  # sagittal plane

        # Geometric transformations
        albu.OneOf([
            albu.GridDistortion(num_steps = 5,
                                distort_limit = (-0.10, +0.10),
                                interpolation = 4,
                                border_mode = 1,
                                p = augment.prob_grid),
            albu.RandomResizedCrop(height = volume_size,
                                   width = volume_size,
                                   scale = (0.9, 1.0),
                                   ratio = (0.8, 1.20),
                                   interpolation = 4,
                                   p = augment.prob_resi),
            augmentation.RotationAugment(p = augment.prob_rota),
            augmentation.FastTranslationAugment(p = augment.prob_tran),
        ], p = augment.prob_geom)
    ], p = augment.prob_overall)

def get_intensity_transforms(inho_vol, augment: LODAugmentConfig):
    """
    Get the transformations for volume (and mask) augmentation.

    :param inho_vol: inhomogeneity volume
    :param volume_size: size of the volume
    :param config: Config class (with all probabilities stored)
    :return: albumentation composition
    """

    return albu.Compose([
        augmentation.InhomogeneityNoiseAugment(inho_vol, p = augment.prob_inho),  # Inhomogeneity noise
        # Color transformations
        albu.OneOf([
            albu.Blur(blur_limit = (3, 3), p = augment.prob_blur),
            augmentation.SaltAndPepperNoiseAugment(p = augment.prob_salt),
            augmentation.GaussianNoiseAugment(p = augment.prob_gaus),
            augmentation.GhostingAugment(p = augment.prob_ghos),
            albu.OneOf([                                # half 'interpolation = 0', half 'interpolation = 4'
                albu.Downscale(scale_min = 0.25, 
                                scale_max = 0.75, 
                                interpolation = 0,      # (cv2.INTER_NEAREST)
                                p = 1.),
                albu.Downscale(scale_min = 0.25, 
                                scale_max = 0.75, 
                                interpolation = 4,      # (cv2.INTER_LANCZOS4)
                                p = 1.),
            ], p=augment.prob_down),
            augmentation.GammaNoiseAugment(p = augment.prob_gamm),
            augmentation.SliceRepetitionNeckNoiseAugment(p = augment.prob_neck),
            augmentation.ContrastNoiseAugment(p = augment.prob_cont),
            augmentation.SliceSpacingNoiseAugment(p = augment.prob_slic),
            augmentation.FastBiasNoiseAugment(p = augment.prob_bias),    
        ], p = augment.prob_colo),
    ], p = augment.prob_overall)
    
class LODInfantAugmenter(augmentation.Augmenter):
    def __init__(self, inho_vol, augment: LODAugmentConfig, volume_size=256):
        super(LODInfantAugmenter, self).__init__(inho_vol, augment)
        self.aug = get_augm_transforms(inho_vol, augment, volume_size)
        self.geom = get_geometric_transforms(augment, volume_size) if augment.prob_geom > 0 else None
        self.intensity = get_intensity_transforms(inho_vol, augment) if augment.prob_colo > 0 else None

    def augment(self, image, mask=None):
        if self.aug is not None:
            return self.aug(image=image, mask=mask)
        
        return self.identity(image, mask)
    
    def geometric_augmentation(self, image, mask=None): # Returns a geometrically transformed volume, if specified. Otherwise, returns image without change
        if self.geom is not None: # Can be none in cases where 'single_type' doesn't include a geometric transform
            return self.geom(image=image, mask=mask)
        
        return self.identity(image, mask)
    
    def intensity_augmentation(self, image, mask=None): # Returns an intensity-transformed volume, if specified. Otherwise, returns image without change
        if self.intensity is not None: # Can be none in cases where 'single_type' doesn't include an intensity transform
            return self.intensity(image=image, mask=mask)
        
        return self.identity(image, mask)
