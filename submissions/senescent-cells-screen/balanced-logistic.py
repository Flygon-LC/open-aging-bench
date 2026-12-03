"""Call a compound senolytic with a class-balanced logistic regression on its descriptors.

The descriptors are the RDKit columns in the Smer-Barreto et al. training table (Nature
Communications, 2023, doi:10.1038/s41467-023-39120-1). Missing and infinite values are filled
with the training median, columns without training variance are dropped, and the rest are
standardized on the training rows. The SMILES string is ignored. Class weights keep the 37
training senolytics from disappearing into the negatives. A probability of 0.5 or above is a
positive call. This is a baseline for a compound screen, not a treatment and not medical advice.
"""
import numpy
import pandas
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler


def forecast(train_x, train_y, test_x):
    columns = [c for c in train_x.columns if pandas.api.types.is_numeric_dtype(train_x[c])]
    train = train_x[columns].apply(pandas.to_numeric, errors="coerce")
    test = test_x[columns].apply(pandas.to_numeric, errors="coerce")
    median = train.median(numeric_only=True)
    train = train.fillna(median).replace([numpy.inf, -numpy.inf], numpy.nan).fillna(median)
    test = test.fillna(median).replace([numpy.inf, -numpy.inf], numpy.nan).fillna(median)
    keep = [c for c in columns if float(train[c].std()) > 0]
    scaler = StandardScaler().fit(train[keep])
    model = LogisticRegression(class_weight="balanced", max_iter=200, random_state=0)
    model.fit(scaler.transform(train[keep]), train_y["senolytic"].to_numpy(dtype=float))
    scores = model.predict_proba(scaler.transform(test[keep]))
    positive = list(model.classes_).index(1.0)
    return pandas.DataFrame({"senolytic": scores[:, positive]}, index=test_x.index)
