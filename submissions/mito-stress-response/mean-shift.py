"""Mean shift: predict the average response of every training model (other donors, both stresses),
ignoring which stress the held-out model received. It is the reference every other method has to beat and
the baseline CellGemma's model card reports against (Google DeepMind, 2026). It captures what chronic
oligomycin and mitochondrial nutrient-uptake inhibition have in common in fibroblasts (Sturm et al.,
Commun. Biol. 2023) and nothing else, so it scores exactly 0 on the residual measure."""
import numpy as np


def predict(train, target):
    return train.lfc.mean(axis=0)
