from flask import Flask, render_template, request, jsonify
from health_ai_model import get_precautions, speak_precautions

app = Flask(__name__)

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/get_precautions', methods=['POST'])
def show_precautions():
    try:
        # Get disease name from user input
        disease_name = request.form['disease']

        # Get precautions (either from dataset or AI)
        disease, precautions = get_precautions(disease_name)

        # Speak the precautions aloud
        speak_precautions(disease,precautions)

        # Return result to frontend
        result_html = f"""
        <h2>Precautions for {disease}:</h2>
        <ul>
            {''.join(f'<li>{p}</li>' for p in precautions)}
        </ul>
        """
        return render_template('index.html', result=result_html)

    except Exception as e:
        print("Error in /get_precautions:", e)
        return render_template('index.html', result="An error occurred. Please try again.")

if __name__ == '__main__':
    app.run(debug=True)
