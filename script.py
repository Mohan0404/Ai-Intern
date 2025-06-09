import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.ensemble import RandomForestClassifier
from sklearn.svm import SVC
from sklearn.metrics import classification_report
import joblib
import sys
import os

# --- USER CONFIGURATION ---
MODE = 'train'   # set to 'train' for training, 'predict' for prediction
MODEL_TYPE = 'random_forest'   # 'random_forest' or 'svc'

LABELED_DATA = 'training_data.csv'          # <-- Updated to match your filename
UNLABELED_DATA = 'emails_preprocessed.csv'     # uses for prediction
MODEL_FILENAME = f'email_classifier_{MODEL_TYPE}.pkl'
PREDICTION_OUTPUT = 'emails_with_predictions.csv'

def build_pipeline(model_type):
    if model_type == 'random_forest':
        return Pipeline([
            ('tfidf', TfidfVectorizer()),
            ('clf', RandomForestClassifier(n_estimators=100, random_state=42))
        ])
    elif model_type == 'svc':
        return Pipeline([
            ('tfidf', TfidfVectorizer()),
            ('clf', SVC(kernel='linear', C=1.0, probability=True, random_state=42))
        ])
    else:
        raise ValueError("MODEL_TYPE must be either 'random_forest' or 'svc'")

def train():
    df = pd.read_csv(LABELED_DATA)
    if 'cleaned_body' not in df or 'category' not in df:
        print("ERROR: Labeled data must have columns 'cleaned_body' and 'category'")
        return

    # REMOVE rows with missing data!
    df = df.dropna(subset=['cleaned_body', 'category'])

    X = df['cleaned_body']
    y = df['category']

    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

    pipeline = build_pipeline(MODEL_TYPE)
    pipeline.fit(X_train, y_train)

    # Evaluate
    y_pred = pipeline.predict(X_test)
    print("\n=== Classification Report ===")
    print(classification_report(y_test, y_pred))

    # Save
    joblib.dump(pipeline, MODEL_FILENAME)
    print(f"✅ Model saved as {MODEL_FILENAME}")
def predict():
    if not os.path.exists(MODEL_FILENAME):
        print(f"ERROR: Model file {MODEL_FILENAME} not found. Please train the model first.")
        return

    pipeline = joblib.load(MODEL_FILENAME)
    new_df = pd.read_csv(UNLABELED_DATA)
    if 'cleaned_body' not in new_df:
        print("ERROR: Unlabeled data must have a column 'cleaned_body'")
        return

    # Drop empty rows
    new_df = new_df.dropna(subset=['cleaned_body'])

    # Predict
    new_df['predicted_category'] = pipeline.predict(new_df['cleaned_body'])

    # Drop 'tokens' column if exists
    if 'tokens' in new_df.columns:
        new_df = new_df.drop(columns=['tokens'])

    # Save results
    new_df.to_csv(PREDICTION_OUTPUT, index=False)
    print(f"✅ Predictions saved to {PREDICTION_OUTPUT}")

if __name__ == '__main__':
    # Optional: allow mode override as CLI arg (python script.py train or python script.py predict)
    if len(sys.argv) > 1:
        MODE = sys.argv[1].strip().lower()

    if MODE == 'train':
        train()
    elif MODE == 'predict':
        predict()
    else:
        print("ERROR: MODE must be either 'train' or 'predict'")