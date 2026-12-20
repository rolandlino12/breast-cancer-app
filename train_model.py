from pathlib import Path
import pickle
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, confusion_matrix
from xgboost import XGBClassifier

ROOT = Path(__file__).resolve().parent
FEATURES = ['Clump_Thickness', 'Uniformity_Cell_Size', 'Uniformity_Cell_Shape', 'Marginal_Adhesion', 'Single_Epithelial_Cell_Size', 'Bare_Nuclei', 'Bland_Chromatin', 'Normal_Nucleoli', 'Mitoses']

def train():
    data = pd.read_csv(ROOT / 'Breast_Cancer_Data.csv', header=None, names=['ID', *FEATURES, 'Class'], na_values='?').dropna()
    X = data[FEATURES].astype(int)
    y = data['Class'].astype(int).map({2: 0, 4: 1})
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=.25, random_state=42, stratify=y)
    model = XGBClassifier(random_state=42, n_jobs=1, eval_metric='logloss')
    model.fit(X_train, y_train)
    pred = model.predict(X_test)
    print(f'Training: {len(X_train)}; Testing: {len(X_test)}')
    print(f'Accuracy: {accuracy_score(y_test, pred):.2%}')
    print(confusion_matrix(y_test, pred, labels=[0, 1]))
    with (ROOT / 'model.pkl').open('wb') as f:
        pickle.dump(model, f)

if __name__ == '__main__':
    train()
