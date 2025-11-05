from flask import render_template, request
import google.generativeai as genai
import os
from dotenv import load_dotenv

load_dotenv()

def app():
    if request.method == 'POST':
        concept = request.form['concept']
        api_key = os.getenv("GOOGLE_API_KEY")
        if api_key:
            try:
                genai.configure(api_key=api_key)
                model = genai.GenerativeModel('gemini-pro')
                response = model.generate_content(f"Explain the following machine learning concept in simple terms: {concept}")
                return render_template('ml_concepts_explanation.html', explanation=response.text)
            except Exception as e:
                return render_template('ml_concepts_explanation.html', explanation=f"An error occurred: {e}")
        else:
            return render_template('ml_concepts_explanation.html', explanation="Please add your Google AI API Key to the .env file.")
    return render_template('ml_concepts_explanation.html')
