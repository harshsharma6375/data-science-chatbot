from flask import render_template, request
from PyPDF2 import PdfReader
import google.generativeai as genai
import os
from dotenv import load_dotenv

load_dotenv()

def app():
    if request.method == 'POST':
        uploaded_file = request.files['file']
        if uploaded_file.filename != '':
            try:
                pdf_reader = PdfReader(uploaded_file)
                text = ""
                for page in pdf_reader.pages:
                    text += page.extract_text()
                
                api_key = os.getenv("GOOGLE_API_KEY")
                if api_key:
                    genai.configure(api_key=api_key)
                    model = genai.GenerativeModel('gemini-pro')
                    response = model.generate_content(f"Summarize the following research paper:\n{text}")
                    return render_template('research_paper_summarization.html', summary=response.text)
                else:
                    return render_template('research_paper_summarization.html', summary="Please add your Google AI API Key to the .env file.")
            except Exception as e:
                return render_template('research_paper_summarization.html', summary=f"An error occurred: {e}")
    return render_template('research_paper_summarization.html')

