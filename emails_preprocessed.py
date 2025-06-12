import json
import re
import nltk
import pandas as pd
from nltk.tokenize import word_tokenize

# Download punkt and stopwords if not already present
nltk.download('punkt', quiet=True)
nltk.download('stopwords', quiet=True)
from nltk.corpus import stopwords

INPUT_FILE = 'email_bodies.jsonl'
OUTPUT_FILE = 'emails_preprocessed.csv'

stop_words = set(stopwords.words('english'))

def clean_text(text):
    if not text or text.strip().lower() == 'no content found':
        return ""

    # Lowercase
    text = text.lower()

    # Remove HTML tags
    text = re.sub(r'<[^>]+>', ' ', text)

    # Remove URLs
    text = re.sub(r'https?://\S+|www\.\S+', ' ', text)

    # Remove non-letter characters
    text = re.sub(r'[^a-z\s]', ' ', text)

    # Tokenize
    tokens = word_tokenize(text)

    # Remove stopwords and short tokens
    tokens = [word for word in tokens if word not in stop_words and len(word) > 2]

    return ' '.join(tokens)

preprocessed_emails = []

with open(INPUT_FILE, 'r', encoding='utf-8') as f:
    for line in f:
        email = json.loads(line)
        raw_body = email.get("body", "")
        cleaned_body = clean_text(raw_body)

        preprocessed_emails.append({
            "email_number": email.get("email_number", ""),
            "sender": email.get("sender", ""),
            "cleaned_body": cleaned_body,
            "link": email.get("link", "")
        })

# Save to CSV without the token column
df = pd.DataFrame(preprocessed_emails)
df.to_csv(OUTPUT_FILE, index=False)

print(f"✅ Preprocessed emails saved to {OUTPUT_FILE}")
