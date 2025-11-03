import pandas as pd
from fuzzywuzzy import process
import google.generativeai as genai 
import pyttsx3

# --- Load your dataset safely ---
# NOTE: Ensure 'disease_precautions.csv' is in the same directory.
try:
    data = pd.read_csv("disease_precautions.csv")
except FileNotFoundError:
    print("WARNING: 'disease_precautions.csv' not found. Using empty DataFrame.")
    data = pd.DataFrame(columns=["Disease", "Precaution_1", "Precaution_2", "Precaution_3", "Precaution_4"])

# --- Configure Gemini API ---
# IMPORTANT: Replace "YOUR_API_KEY_HERE" with your actual key.
genai.configure(api_key="AIzaSyDjI7m92GhPmmHMCUd7CUKKnaQV_fDAwck") 

# --- Configure Text-to-Speech Engine ---
engine = pyttsx3.init()
engine.setProperty('rate', 160)
engine.setProperty('volume', 1.0)

# --- Function to get precautions (from CSV or AI) ---
def get_precautions(user_input):
    """
    Retrieves precautions for a given disease, first checking the local CSV 
    and then falling back to the Gemini AI model.
    """
    if data.empty:
        # Fallback if the dataset file is missing
        ai_precautions = generate_ai_precautions(user_input)
        return user_input.title(), ai_precautions

    user_input = user_input.strip().lower()
    best_match_data = process.extractOne(user_input, data["Disease"])

    if best_match_data:
        best_match, confidence, *_ = best_match_data
        
        # Use local CSV data if confidence is high
        if confidence > 80:
            disease_row = data[data["Disease"] == best_match].iloc[0]
            precautions = [
                str(disease_row.get(f"Precaution_{i}", "")).strip() 
                for i in range(1, 5)
            ]
            precautions = [p for p in precautions if p] # Remove empty strings
            return best_match.title(), precautions

    # If not found or low confidence → use AI
    print(f"Falling back to AI for: {user_input}")
    ai_precautions = generate_ai_precautions(user_input)
    return user_input.title(), ai_precautions


# --- Function to generate AI-based precautions ---
def generate_ai_precautions(disease_name):
    """Generates precautions using the Gemini API."""
    try:
        prompt = f"List 4 simple and clear health precautions for someone with {disease_name}. Respond briefly as a numbered or bulleted list."
        
        model = genai.GenerativeModel("gemini-2.0-flash")
        response = model.generate_content(prompt)

        text = response.text.strip()
        
        # Clean and split into lines, removing list markers
        precautions = [line.strip("•- 1234. ") for line in text.split("\n") if line.strip()]
        return precautions[:4] if precautions else ["Consult a doctor for proper guidance."]

    except Exception as e:
        print("AI generation error:", e)
        return ["AI precaution service unavailable. Please check your API key and connection."]

# --- Function to speak the precautions ---
def speak_precautions(disease, precautions):
    """Speaks the disease name and its precautions aloud."""
    try:
        if not precautions:
            text_to_speak = f"No precautions available for {disease}."
        else:
            text_to_speak = f"Precautions for {disease} are: " + ", ".join(precautions)
        
        print("Speaking:", text_to_speak)
        engine.say(text_to_speak)
        engine.runAndWait() # This is the blocking call that must be run in a separate thread!
        
    except Exception as e:
        print("Speech error:", e)