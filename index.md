---
layout: page
title: <a href="https://rocknroll87q.github.io/LOD_infant/">LODi</a>
---

# Abstract

Accurate segmentation of infant brain MRI is critical for studying early neurodevelopment and diagnosing neurological disorders.
Yet, it remains a fundamental challenge due to continuously evolving anatomy of the subjects, motion artifacts, and the scarcity of high-quality labeled data. 
In this work, we present LODi, a novel framework that utilizes prior knowledge from an adult brain MRI segmentation model to enhance the segmentation performance of infant scans. 
Given the abundance of publicly available adult brain MRI data, we pre-train a segmentation model on a large adult dataset as a starting point. 
Through transfer learning and domain adaptation strategies, we progressively adapt the model to the 0-2 year-old population, enabling it to account for the anatomical and imaging variability typical of infant scans.
The adaptation of the adult model is carried out using weakly supervised learning on infant brain scans, leveraging silver-standard ground truth labels obtained with FreeSurfer. 
By introducing a novel training strategy that integrates hierarchical feature refinement and multi-level consistency constraints, our method enables fast, accurate, age-adaptive segmentation, while mitigating scanner and site-specific biases. 
Extensive experiments on both internal and external datasets demonstrate the superiority of our approach over traditional supervised learning and domain-specific models. 
Our findings highlight the advantage of leveraging adult brain priors as a foundation for age-flexible neuroimaging analysis, paving the way for more reliable and generalizable brain MRI segmentation across the lifespan.
Code, model, and demo are available on the [project website](https://rocknroll87q.github.io/LOD_infant/).

<p align="center">
<img src="./misc/fig2.png" width="80%" />  
<figcaption>Figure: Proposed hierarchical 3D convolutional network for infant brain segmentation. The model follows a two-stage bottom-up training strategy: the lower-level
network (grey) learns a generalised anatomical prior from adult MRIs, while the upper-level network refines segmentation on infant brain images, adapting to
age-specific anatomical variations.</figcaption>
</p>


<hr>
# Results

Visit the result [page](https://rocknroll87q.github.io/LOD_infant/results#top) for more results.


<hr>
# Usage

Visit the relative [page](https://rocknroll87q.github.io/LOD_infant/usage) to learn how to use `LOD-Brain` from source code, docker, or singularity.

<hr>
# Citation

If you find this work useful, please consider citing our paper:

<!--```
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
```-->




<hr>

