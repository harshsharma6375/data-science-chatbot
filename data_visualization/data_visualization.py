

from flask import render_template, request
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import os

def app():
    if request.method == 'POST':
        if 'file' in request.files:
            uploaded_file = request.files['file']
            if uploaded_file.filename != '':
                file_path = os.path.join('static', uploaded_file.filename)
                uploaded_file.save(file_path)
                data = pd.read_csv(file_path)
                return render_template('data_visualization.html', columns=data.columns, file_path=file_path)
        elif 'file_path' in request.form:
            file_path = request.form['file_path']
            data = pd.read_csv(file_path)
            plot_type = request.form['plot_type']
            plot_path = os.path.join('static', 'plot.png')

            plt.figure()
            if plot_type == 'Histogram':
                column = request.form['column']
                sns.histplot(data[column])
            elif plot_type == 'Bar Chart':
                x_column = request.form['x_column']
                y_column = request.form['y_column']
                sns.barplot(x=data[x_column], y=data[y_column])
            elif plot_type == 'Scatter Plot':
                x_column = request.form['x_column']
                y_column = request.form['y_column']
                sns.scatterplot(x=data[x_column], y=data[y_column])
            
            plt.savefig(plot_path)
            plt.close()

            return render_template('data_visualization.html', plot_path=plot_path)

    return render_template('data_visualization.html')
