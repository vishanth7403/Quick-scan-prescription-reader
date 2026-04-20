import os
from flask import Flask, request, jsonify
from flask_cors import CORS
import pytesseract
from PIL import Image
import io
import google.generativeai as genai

app = Flask(__name__)
CORS(app)

# 1. PASTE YOUR KEY HERE
GEMINI_API_KEY = "AIzaSyCResbFfiBLiuawT7VQQRnRqmfoug-Y_s0"
genai.configure(api_key=GEMINI_API_KEY)

# 2. ENSURE TESSERACT PATH IS CORRECT
pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'

def interpret_with_gemini(raw_text):
    """Uses Gemini to clean up OCR errors and simplify medical terms."""
    if not raw_text.strip():
        return "No text detected in the image."

    model = genai.GenerativeModel('gemini-1.5-flash-latest')
    
    prompt = f"""
    You are a medical report assistant. Analyze this messy OCR text from a prescription:
    '{raw_text}'
    
    Format the output exactly like this:
    - Detected Medicines: (List them)
    - Suggested Dosage: (e.g., 1-0-1)
    - Purpose: (What is this for in simple words?)
    - Patient Note: (A friendly 1-sentence explanation)
    
    Disclaimer: Always consult a doctor before taking medication.
    """
    
    try:
        response = model.generate_content(prompt)
        return response.text
    except Exception as e:
        return f"AI Error: {str(e)}"

@app.route('/scan', methods=['POST'])
def scan_file():
    try:
        if 'file' not in request.files:
            return jsonify({"success": False, "error": "No file"}), 400
        
        file = request.files['file']
        img = Image.open(io.BytesIO(file.read()))
        
        # Step 1: Extract Text
        extracted_text = pytesseract.image_to_string(img)
        
        # Step 2: Interpret with AI
        ai_result = interpret_with_gemini(extracted_text)
        
        return jsonify({
            "success": True,
            "raw_text": extracted_text,
            "interpretation": ai_result
        })
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500

if __name__ == '__main__':
    app.run(port=5000, debug=True)