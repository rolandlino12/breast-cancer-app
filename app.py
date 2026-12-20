from pathlib import Path
import pickle
import pandas as pd
from flask import Flask, render_template, request
from train_model import FEATURES

app = Flask(__name__)
with (Path(__file__).resolve().parent / 'model.pkl').open('rb') as f:
    model = pickle.load(f)

@app.get('/')
def index():
    return render_template('index.html', features=FEATURES)

@app.post('/predict')
def predict():
    try:
        values = [int(request.form.get(name, '')) for name in FEATURES]
        if any(not 1 <= value <= 10 for value in values):
            raise ValueError('Out of range')
    except ValueError:
        return render_template('index.html', features=FEATURES, error='Enter an integer from 1 to 10 for every feature.'), 400
    row = pd.DataFrame([values], columns=FEATURES)
    result = 'Malignant' if int(model.predict(row)[0]) == 1 else 'Benign'
    return render_template('index.html', features=FEATURES, result=result, values=request.form)

@app.get('/health')
def health():
    return {'status': 'ok'}

if __name__ == '__main__':
    app.run()
