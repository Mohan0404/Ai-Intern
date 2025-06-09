import json
import re
import nltk
import pandas as pd
from nltk.tokenize import word_tokenize

# Download punkt tokenizer if not already present
nltk.download('punkt', quiet=True)

INPUT_FILE = 'email_bodies.jsonl'
OUTPUT_FILE = 'emails_preprocessed.csv'

def clean_text(text):
    # Lowercase
    text = text.lower()
    # Remove URLs
    text = re.sub(r'http\S+', '', text)
    # Remove HTML tags
    text = re.sub(r'<[^>]+>', '', text)
    # Remove special characters and digits
    text = re.sub(r'[^a-z\s]', '', text)
    # Remove extra spaces
    text = re.sub(r'\s+', ' ', text).strip()
    return text

preprocessed_emails = []

with open(INPUT_FILE, 'r', encoding='utf-8') as f:
    for line in f:
        email = json.loads(line)
        cleaned = clean_text(email['body'])
        tokens = word_tokenize(cleaned)
        preprocessed_emails.append({
            "email_number": email.get("email_number", ""),
            "sender": email.get("sender", ""),
            "cleaned_body": cleaned,
            "tokens": ' '.join(tokens) # Save as space-separated string for CSV
        })

# Save as CSV for easy further use
df = pd.DataFrame(preprocessed_emails)
df.to_csv(OUTPUT_FILE, index=False)

print(f"✅ Preprocessed emails saved to {OUTPUT_FILE}")