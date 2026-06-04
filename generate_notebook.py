import nbformat as nbf

nb = nbf.v4.new_notebook()

cells = []

# Cell 0: Markdown intro
cells.append(nbf.v4.new_markdown_cell("""# Fake Job Posting Detection
This notebook trains machine learning models to detect fraudulent job postings.
We will:
1. Load the dataset.
2. Clean the text (remove punctuation, stopwords, and apply lemmatization).
3. Extract features using TF-IDF.
4. Train and compare two models: Random Forest and Support Vector Machine (SVM).
5. Evaluate their performance using accuracy and confusion matrices.
6. Provide a section to predict new job descriptions.
"""))

# Cell 1: Imports
cells.append(nbf.v4.new_code_cell("""# Import necessary libraries
import pandas as pd
import numpy as np
import re
import string
import matplotlib.pyplot as plt
import seaborn as sns

# Sklearn for modeling
from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.ensemble import RandomForestClassifier
from sklearn.svm import SVC
from sklearn.metrics import accuracy_score, classification_report, ConfusionMatrixDisplay

# SpaCy for text processing
import spacy
from spacy.lang.en.stop_words import STOP_WORDS

# Load SpaCy English model (make sure to run `python -m spacy download en_core_web_sm` in your environment)
try:
    nlp = spacy.load("en_core_web_sm")
except:
    import spacy.cli
    spacy.cli.download("en_core_web_sm")
    nlp = spacy.load("en_core_web_sm")

stop_words = STOP_WORDS
punctuations = string.punctuation
"""))

# Cell 2: Data Loading
cells.append(nbf.v4.new_markdown_cell("""## 1. Load the Dataset
We load the dataset and combine relevant text columns (title, company profile, description, requirements, benefits) into a single text feature.
"""))

cells.append(nbf.v4.new_code_cell("""# Load the dataset
df = pd.read_csv('fake_job_postings.csv')

# Fill missing values with empty strings
df.fillna('', inplace=True)

# Combine text columns to form a single text feature
df['text'] = df['title'] + ' ' + df['company_profile'] + ' ' + df['description'] + ' ' + df['requirements'] + ' ' + df['benefits']

# Select only the text and the target variable
df = df[['text', 'fraudulent']]
df.head()
"""))

# Cell 3: Text Cleaning
cells.append(nbf.v4.new_markdown_cell("""## 2. Text Cleaning
We process the text by:
- Converting to lowercase
- Removing punctuation
- Removing stop words (common words like 'the', 'is', 'in')
- Lemmatizing (converting words to their base form, e.g., 'running' -> 'run')
"""))

cells.append(nbf.v4.new_code_cell("""def clean_text(text):
    # Convert to lowercase and strip whitespace
    text = text.lower().strip()
    
    # Process text with SpaCy
    doc = nlp(text)
    
    # Lemmatize, remove stop words, and remove punctuation
    tokens = [
        word.lemma_ for word in doc
        if word.lemma_ != "-PRON-" and word.text not in stop_words and word.text not in punctuations
    ]
    
    # Rejoin tokens into a string
    return " ".join(tokens)

# Apply cleaning to a subset or the whole dataset (this may take a few minutes for 17k rows)
# To speed up demonstration, let's process the text using pandas apply
df['clean_text'] = df['text'].apply(clean_text)
df[['text', 'clean_text', 'fraudulent']].head()
"""))

# Cell 4: Feature Extraction
cells.append(nbf.v4.new_markdown_cell("""## 3. Feature Extraction (TF-IDF)
We convert the cleaned text into numerical features using Term Frequency-Inverse Document Frequency (TF-IDF). TF-IDF gives higher weight to words that are unique and relevant to specific documents.
"""))

cells.append(nbf.v4.new_code_cell("""# Initialize TF-IDF Vectorizer
# Using max_features to limit the vocabulary size and speed up training
tfidf = TfidfVectorizer(max_features=5000)

# Fit and transform the clean text
X = tfidf.fit_transform(df['clean_text'])
y = df['fraudulent']

# Split the data into training (70%) and testing (30%) sets
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.3, random_state=42, stratify=y)

print(f"Training data shape: {X_train.shape}")
print(f"Testing data shape: {X_test.shape}")
"""))

# Cell 5: Model Training (Random Forest)
cells.append(nbf.v4.new_markdown_cell("""## 4a. Train Random Forest Classifier
Random Forest is an ensemble learning method that constructs multiple decision trees and outputs the mode of the classes.
"""))

cells.append(nbf.v4.new_code_cell("""# Initialize and train Random Forest
rf_model = RandomForestClassifier(n_estimators=100, random_state=42, n_jobs=-1)
rf_model.fit(X_train, y_train)

# Predict on test set
rf_preds = rf_model.predict(X_test)

# Evaluate
print("Random Forest Accuracy:", accuracy_score(y_test, rf_preds))
print("\\nClassification Report:\\n", classification_report(y_test, rf_preds))

# Confusion Matrix
fig, ax = plt.subplots(figsize=(6, 4))
ConfusionMatrixDisplay.from_predictions(y_test, rf_preds, ax=ax, cmap='Blues', display_labels=['Real', 'Fake'])
plt.title("Random Forest Confusion Matrix")
plt.show()
"""))

# Cell 6: Model Training (SVM)
cells.append(nbf.v4.new_markdown_cell("""## 4b. Train Support Vector Machine (SVM)
SVM is a powerful classifier that works well on high-dimensional spaces like text data by finding the hyperplane that best separates the classes.
"""))

cells.append(nbf.v4.new_code_cell("""# Initialize and train SVM
svm_model = SVC(kernel='linear', probability=True, random_state=42)
svm_model.fit(X_train, y_train)

# Predict on test set
svm_preds = svm_model.predict(X_test)

# Evaluate
print("SVM Accuracy:", accuracy_score(y_test, svm_preds))
print("\\nClassification Report:\\n", classification_report(y_test, svm_preds))

# Confusion Matrix
fig, ax = plt.subplots(figsize=(6, 4))
ConfusionMatrixDisplay.from_predictions(y_test, svm_preds, ax=ax, cmap='Greens', display_labels=['Real', 'Fake'])
plt.title("SVM Confusion Matrix")
plt.show()
"""))

# Cell 7: Conclusion
cells.append(nbf.v4.new_markdown_cell("""## 5. Model Comparison
Compare the accuracy and the confusion matrices above. Typically, SVM with a linear kernel performs very well on TF-IDF text features, while Random Forest handles non-linear relationships well. We will use the best performing model for our interactive prediction section below.
"""))

cells.append(nbf.v4.new_code_cell("""# Automatically select the better model based on accuracy
rf_acc = accuracy_score(y_test, rf_preds)
svm_acc = accuracy_score(y_test, svm_preds)

best_model = rf_model if rf_acc > svm_acc else svm_model
best_model_name = "Random Forest" if rf_acc > svm_acc else "SVM"

print(f"The best performing model is: {best_model_name}")
"""))

# Cell 8: Prediction Section
cells.append(nbf.v4.new_markdown_cell("""## 6. Test on a New Job Description
Paste a new job description below to predict whether it is Real or Fake.
"""))

cells.append(nbf.v4.new_code_cell("""# Function to predict a new job posting
def predict_job_posting(job_text):
    # 1. Clean the text
    cleaned = clean_text(job_text)
    
    # 2. Vectorize the text using our fitted TF-IDF
    features = tfidf.transform([cleaned])
    
    # 3. Predict
    prediction = best_model.predict(features)[0]
    
    # 4. Get confidence score (probability)
    probs = best_model.predict_proba(features)[0]
    confidence = max(probs) * 100
    
    result = "FAKE" if prediction == 1 else "REAL"
    print(f"Prediction: This job posting looks {result}.")
    print(f"Confidence Score: {confidence:.2f}%")

# Example usage (You can replace this text with any job posting)
sample_job = \"\"\"
Data Entry Clerk Needed Urgently!
We are looking for a data entry clerk to work from home. 
You will earn $50/hr for 2 hours of work a day. No experience needed!
Please send your bank details to process your starting bonus of $1000.
\"\"\"

print("Evaluating Sample Job:\\n")
print(sample_job)
print("-" * 30)
predict_job_posting(sample_job)
"""))

nb['cells'] = cells

with open('fake_job_detection_clean.ipynb', 'w', encoding='utf-8') as f:
    nbf.write(nb, f)
print("Notebook generated successfully!")
