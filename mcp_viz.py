import argparse
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import os

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--file', required=True)
    parser.add_argument('--chart', required=True)
    parser.add_argument('--x_column', required=False)
    parser.add_argument('--y_column', required=False)
    args = parser.parse_args()

    df = pd.read_csv(args.file)

    if args.chart == 'correlation':
        corr = df.corr(numeric_only=True)
        plt.figure(figsize=(10, 8))
        sns.heatmap(corr, annot=True, cmap='coolwarm')
        img_path = os.path.join('static', 'img', 'corr_matrix.png')
        plt.savefig(img_path)
    else:
        x = args.x_column
        y = args.y_column

        plt.figure()
        if args.chart == 'bar':
            df.plot(kind='bar', x=x, y=y)
        elif args.chart == 'scatter':
            df.plot(kind='scatter', x=x, y=y)
        elif args.chart == 'line':
            df.plot(kind='line', x=x, y=y)
        elif args.chart == 'histogram':
            df[x].plot(kind='hist')

        img_path = os.path.join('static', 'img', f'{args.chart}.png')
        plt.savefig(img_path)
