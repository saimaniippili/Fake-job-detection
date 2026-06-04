import pandas as pd
import joblib
import re
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.ensemble import RandomForestClassifier

print("Loading dataset...")
df = pd.read_csv('fake_job_postings.csv')
df.fillna('', inplace=True)
df['text'] = df['title'] + ' ' + df['company_profile'] + ' ' + df['description'] + ' ' + df['requirements'] + ' ' + df['benefits']
df = df[['text', 'fraudulent']]

print("Cleaning text (fast regex mode)...")
def fast_clean(text):
    text = str(text).lower()
    text = re.sub(r'[^a-z\s]', '', text)
    return text

df['clean_text'] = df['text'].apply(fast_clean)

print("Vectorizing...")
tfidf = TfidfVectorizer(max_features=5000, stop_words='english')
X = tfidf.fit_transform(df['clean_text'])
y = df['fraudulent']

print("Training Random Forest model...")
rf_model = RandomForestClassifier(n_estimators=50, random_state=42, n_jobs=-1)
rf_model.fit(X, y)

print("Exporting model and vectorizer...")
joblib.dump(tfidf, 'vectorizer.pkl')
joblib.dump(rf_model, 'model.pkl')

print("Export complete!")
