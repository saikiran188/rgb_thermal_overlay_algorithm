# streamlit run task3_code.py
import streamlit as st
import fitz  # PyMuPDF
from docx import Document
import os
import tempfile
import openai
from io import BytesIO
import json

# Use OpenRouter (replace with your own key or ask for user input if needed)
openai.api_base = "https://openrouter.ai/api/v1"
# openai.api_key = "your_openrouter_api_key"  # Replace with your actual key
openai.api_key = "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"

def extract_text_from_pdf(pdf_file):
    doc = fitz.open(stream=pdf_file.read(), filetype="pdf")
    text = ""
    for page in doc:
        text += page.get_text()
    return text

def parse_template_fields(docx_template):
    doc = Document(docx_template)
    fields = []
    for para in doc.paragraphs:
        if "{{" in para.text and "}}" in para.text:
            fields.extend(part.strip(" {}") for part in para.text.split() if part.startswith("{{"))
    return list(set(fields))

def call_llm_to_fill_fields(text, fields):
    prompt = f"""Extract the following fields from the given report text:
Fields: {fields}
Text: {text[:4000]}  # Truncated for token limit

Provide output as a JSON of field-value pairs. Fill only if confident.
"""
    response = openai.ChatCompletion.create(
        model="openai/gpt-3.5-turbo",  # Use a valid model from OpenRouter
        messages=[{"role": "user", "content": prompt}],
        temperature=0.3
    )
    # Use json.loads for safety
    content = response['choices'][0]['message']['content']
    try:
        return json.loads(content)
    except Exception:
        # fallback if model returns python dict style
        return eval(content)

def fill_docx_template(docx_template, values):
    doc = Document(docx_template)
    for para in doc.paragraphs:
        for key, val in values.items():
            if f"{{{{{key}}}}}" in para.text:
                para.text = para.text.replace(f"{{{{{key}}}}}", val)
    buffer = BytesIO()
    doc.save(buffer)
    buffer.seek(0)
    return buffer

# Streamlit UI
st.title("Insurance Report Auto-Filler")

docx_template = st.file_uploader("Upload Insurance Template (.docx)", type="docx")
pdf_files = st.file_uploader("Upload Photo Reports (.pdf)", type="pdf", accept_multiple_files=True)

if st.button("Generate Report") and docx_template and pdf_files:
    with st.spinner("Processing..."):
        all_text = ""
        for pdf in pdf_files:
            all_text += extract_text_from_pdf(pdf)

        fields = parse_template_fields(docx_template)
        st.write("Detected Fields in Template:", fields)

        filled_values = call_llm_to_fill_fields(all_text, fields)
        st.write("LLM Extracted Values:", filled_values)

        filled_docx = fill_docx_template(docx_template, filled_values)

        st.download_button("Download Filled Template", filled_docx, file_name="filled_report.docx")