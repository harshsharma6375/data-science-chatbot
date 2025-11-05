from flask import render_template, request
import pandas as pd
import io
import matplotlib.pyplot as plt
import seaborn as sns

def app():
    if request.method == 'POST':
        uploaded_file = request.files['file']
        if uploaded_file.filename != '':
            data = pd.read_csv(uploaded_file)
            buffer = io.StringIO()
            data.info(buf=buffer)
            s = buffer.getvalue()

            # Generate correlation heatmap
            plt.figure(figsize=(10, 8))
            sns.heatmap(data.corr(), annot=True, cmap='coolwarm')
            heatmap_path = 'static/correlation_heatmap.png'
            plt.savefig(heatmap_path)
            plt.close()

            # Generate pairplot
            sns.pairplot(data)
            pairplot_path = 'static/pairplot.png'
            plt.savefig(pairplot_path)
            plt.close()

            return render_template('data_analysis.html', 
                                   data_preview=data.head().to_html(), 
                                   data_description=data.describe().to_html(),
                                   data_info=s,
                                   missing_values=data.isnull().sum().to_frame('missing_values').to_html(),
                                   correlation_heatmap=heatmap_path,
                                   pairplot=pairplot_path)
    return render_template('data_analysis.html')