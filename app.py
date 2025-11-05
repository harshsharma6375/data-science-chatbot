import json
import subprocess
from flask import Flask, render_template, request, session, redirect, url_for
import pandas as pd
import os
import joblib

app = Flask(__name__)
app.secret_key = 'super secret key' # Required for Flask sessions

# Read MCP servers configuration
with open('.gemini-mcp.json') as f:
    mcp_servers = json.load(f)['mcpServers']

# Read database configuration from settings.js
try:
    with open('settings.js') as f:
        config = json.load(f)
    db_config = config['mysql']
    db_available = True
except (FileNotFoundError, json.JSONDecodeError):
    db_config = {}
    db_available = False

# Function to create a database connection
def get_db_connection():
    if not db_available:
        return None
    try:
        # Use sql-manager MCP server to connect to the database
        sql_manager_cmd = mcp_servers['sql-manager']['command']
        sql_manager_args = mcp_servers['sql-manager']['args']
        # This is a placeholder for how you might use the sql-manager
        # You would need to implement the logic in mcp_sql_handler.py to handle the connection
        # For now, we will continue to use the direct connection
        import mysql.connector
        conn = mysql.connector.connect(
            host=db_config.get('host'),
            user=db_config.get('user'),
            password=db_config.get('password'),
            database=db_config.get('database')
        )
        return conn
    except Exception as err:
        print(f"Error: {err}")
        return None

# Create table if it doesn't exist
def create_table():
    conn = get_db_connection()
    if conn:
        cursor = conn.cursor()
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS datasets (
                id INT AUTO_INCREMENT PRIMARY KEY,
                filename VARCHAR(255) NOT NULL,
                upload_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        conn.commit()
        cursor.close()
        conn.close()

if db_available:
    create_table()

@app.route('/')
def index():
    return render_template('index.html', db_available=db_available)

@app.route('/data-analysis', methods=['GET', 'POST'])
def data_analysis():
    if request.method == 'POST':
        file = request.files['file']
        if file:
            # Save file to a temporary location
            filepath = os.path.join('static', 'tmp', file.filename)
            file.save(filepath)

            # Use data-visualizer MCP server
            viz_cmd = mcp_servers['data-visualizer']['command']
            viz_args = mcp_servers['data-visualizer']['args']
            subprocess.run([viz_cmd] + viz_args + ['--file', filepath, '--chart', 'correlation'])

            corr_img_path = '/static/img/corr_matrix.png'
            df = pd.read_csv(filepath)

            return render_template('data_analysis_result.html', table=df.to_html(), corr_img_path=corr_img_path)
    return render_template('data_analysis.html')

from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor
from sklearn.metrics import accuracy_score, r2_score
from sklearn.preprocessing import LabelEncoder, StandardScaler

@app.route('/ml-model-training', methods=['GET', 'POST'])
def ml_model_training():
    if request.method == 'POST':
        if 'file' in request.files:
            file = request.files['file']
            if file:
                df = pd.read_csv(file)
                session['df'] = df.to_json()
                return render_template('ml_model_training_columns.html', columns=df.columns)
        elif 'target_column' in request.form:
            if 'df' not in session:
                return redirect(url_for('ml_model_training'))
            df = pd.read_json(session['df'])
            target_column = request.form['target_column']
            feature_columns = request.form.getlist('feature_columns')
            session['feature_columns'] = feature_columns
            model_type = request.form['model_type']

            trainable_data = df[feature_columns + [target_column]].copy()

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
            session['dummy_columns'] = X.columns.tolist()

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
                model_path = os.path.join('static', 'tmp', 'model.joblib')
                joblib.dump(model, model_path)
                session['model_path'] = model_path
                return render_template('ml_model_training_result.html', accuracy=accuracy)

            elif model_type == "Regression":
                model = RandomForestRegressor()
                model.fit(X_train, y_train)
                y_pred = model.predict(X_test)
                r2 = r2_score(y_test, y_pred)
                model_path = os.path.join('static', 'tmp', 'model.joblib')
                joblib.dump(model, model_path)
                session['model_path'] = model_path
                return render_template('ml_model_training_result.html', r2_score=r2)

    return render_template('ml_model_training.html')

@app.route('/predict', methods=['GET', 'POST'])
def predict():
    if 'model_path' not in session or 'feature_columns' not in session:
        return redirect(url_for('ml_model_training'))

    model_path = session['model_path']
    feature_columns = session['feature_columns']
    model = joblib.load(model_path)

    if request.method == 'POST':
        input_data = [request.form[col] for col in feature_columns]
        input_df = pd.DataFrame([input_data], columns=feature_columns)
        
        # Align columns of input_df with the training columns
        input_df = pd.get_dummies(input_df)
        input_df = input_df.reindex(columns = session['dummy_columns'], fill_value=0)

        prediction = model.predict(input_df)
        return render_template('ml_model_training_result.html', prediction=prediction[0])

    return render_template('predict.html', columns=feature_columns)


# ... (the rest of the routes will be updated similarly)

@app.route('/ml-concepts-explanation', methods=['GET', 'POST'])
def ml_concepts_explanation():
    if request.method == 'POST':
        concept = request.form['concept']
        # This could potentially use a generic text-based MCP server if one existed
        explanation = ml_concepts.get(concept, "Concept not found.")
        return render_template('ml_concepts_explanation_result.html', concept=concept, explanation=explanation)
    return render_template('ml_concepts_explanation.html')

@app.route('/data-visualization', methods=['GET', 'POST'])
def data_visualization():
    if request.method == 'POST':
        if 'file' in request.files:
            file = request.files['file']
            if file:
                df = pd.read_csv(file)
                session['df'] = df.to_json()
                return render_template('data_visualization_columns.html', columns=df.columns)
        elif 'chart_type' in request.form:
            print(session)
            if 'df' not in session:
                return redirect(url_for('data_visualization'))
            df = pd.read_json(session['df'])
            chart_type = request.form['chart_type']
            x_column = request.form['x_column']
            y_column = request.form['y_column']

            # Use data-visualizer MCP server
            viz_cmd = mcp_servers['data-visualizer']['command']
            viz_args = mcp_servers['data-visualizer']['args']
            
            # Create a temporary file for the dataframe
            filepath = os.path.join('static', 'tmp', 'data.csv')
            df.to_csv(filepath, index=False)

            subprocess.run([viz_cmd] + viz_args + ['--file', filepath, '--chart', chart_type, '--x_column', x_column, '--y_column', y_column])

            img_path = f'/static/img/{chart_type}.png'
            return render_template('data_visualization_result.html', img_path=img_path)
    return render_template('data_visualization.html')

@app.route('/research-paper-summarization', methods=['GET', 'POST'])
def research_paper_summarization():
    if request.method == 'POST':
        url = request.form['url']
        if url:
            # Use paper-summarizer MCP server
            summarizer_cmd = mcp_servers['paper-summarizer']['command']
            summarizer_args = mcp_servers['paper-summarizer']['args']
            result = subprocess.run([summarizer_cmd] + summarizer_args + ['--url', url], capture_output=True, text=True)
            summary = result.stdout
            return render_template('research_paper_summarization_result.html', summary=summary)
    return render_template('research_paper_summarization.html')

@app.route('/cloud-task-automation', methods=['GET', 'POST'])
def cloud_task_automation():
    if request.method == 'POST':
        task = request.form['task']
        if task:
            # Use cloud-automation MCP server
            cloud_cmd = mcp_servers['cloud-automation']['command']
            cloud_args = mcp_servers['cloud-automation']['args']
            subprocess.run([cloud_cmd] + cloud_args + ['--task', task])
            return render_template('cloud_task_automation_result.html', task=task)
    return render_template('cloud_task_automation.html')

if __name__ == '__main__':
    # Create a temporary directory for file uploads if it doesn't exist
    if not os.path.exists(os.path.join('static', 'tmp')):
        os.makedirs(os.path.join('static', 'tmp'))
    app.run(debug=True)
