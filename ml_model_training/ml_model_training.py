from flask import render_template, request
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor
from sklearn.metrics import accuracy_score, r2_score
from sklearn.preprocessing import LabelEncoder
import os

def app():
    if request.method == 'POST':
        if 'file' in request.files:
            uploaded_file = request.files['file']
            if uploaded_file.filename != '':
                file_path = os.path.join('static', uploaded_file.filename)
                uploaded_file.save(file_path)
                data = pd.read_csv(file_path)
                return render_template('ml_model_training.html', columns=data.columns, file_path=file_path)
        elif 'file_path' in request.form:
            file_path = request.form['file_path']
            data = pd.read_csv(file_path)
            target_column = request.form['target_column']
            feature_columns = request.form.getlist('feature_columns')
            model_type = request.form['model_type']

            trainable_data = data[feature_columns + [target_column]].copy()

            # Handle missing values (simple imputation for now)
            for column in trainable_data.columns:
                if trainable_data[column].dtype == 'object' or trainable_data[column].dtype == 'category':
                    trainable_data[column] = trainable_data[column].fillna(trainable_data[column].mode()[0])
                else:
                    trainable_data[column] = trainable_data[column].fillna(trainable_data[column].mean())

            # Separate features and target
            X = trainable_data[feature_columns]
            y = trainable_data[target_column]

            # Apply one-hot encoding to categorical features
            X = pd.get_dummies(X, drop_first=True)

            # If classification and target is categorical, apply Label Encoding
            if model_type == "Classification" and (y.dtype == 'object' or y.dtype == 'category'):
                le = LabelEncoder()
                y = le.fit_transform(y)

            X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

            if model_type == "Classification":
                model = RandomForestClassifier()
                model.fit(X_train, y_train)
                y_pred = model.predict(X_test)
                accuracy = accuracy_score(y_test, y_pred)
                return render_template('ml_model_training.html', accuracy=accuracy)

            elif model_type == "Regression":
                model = RandomForestRegressor()
                model.fit(X_train, y_train)
                y_pred = model.predict(X_test)
                r2 = r2_score(y_test, y_pred)
                return render_template('ml_model_training.html', r2_score=r2)

    return render_template('ml_model_training.html')

