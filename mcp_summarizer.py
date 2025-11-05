import argparse
import requests
from bs4 import BeautifulSoup
from transformers import pipeline

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--url', required=True)
    args = parser.parse_args()

    summarizer = pipeline("summarization", model="t5-small")

    try:
        response = requests.get(args.url)
        soup = BeautifulSoup(response.content, 'html.parser')
        paragraphs = soup.find_all('p')
        text = ' '.join([p.get_text() for p in paragraphs])
        summary = summarizer(text, max_length=150, min_length=30, do_sample=False)
        print(summary[0]['summary_text'])
    except Exception as e:
        print(f"Error: {e}")
