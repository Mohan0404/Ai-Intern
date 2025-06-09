from flask import Flask, render_template
import pandas as pd

app = Flask(__name__)

@app.route('/')
def index():
    # Read CSV
    df = pd.read_csv('emails_with_predictions.csv')

    # Convert to list of dicts
    emails = df.to_dict(orient='records')

    return render_template('index.html', emails=emails)

if __name__ == "__main__":
    app.run(debug=True)