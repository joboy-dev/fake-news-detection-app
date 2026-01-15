import sys
import pathlib

ROOT_DIR = pathlib.Path(__file__).parent.parent

# ADD PROJECT ROOT TO IMPORT SEARCH SCOPE
sys.path.append(str(ROOT_DIR))

import pandas as pd
import numpy as np
import re
import joblib
import emoji
from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, classification_report, precision_score, recall_score, f1_score
import nltk
from nltk.corpus import stopwords
from nltk.tokenize import word_tokenize
from nltk.stem import WordNetLemmatizer
from sklearn.svm import SVC


# Load dataset
print('Loading datasets and combining them')
csv_files = [
    'data/csv/news.csv',
    'data/csv/news3.csv',
    'data/csv/news4.csv'
]
dfs = [
    pd.read_csv(
        file,
        sep=";",                    # files are semicolon-delimited
        engine="python",            # more tolerant tokenizer
        on_bad_lines="skip",         # skip malformed rows with extra fields
        skipinitialspace=True,
        index_col=0,                 # first column is an index
    )
    for file in csv_files
]
df = pd.concat(dfs, ignore_index=True)

# Clean data
print('Removing duplicate data')
df.drop_duplicates(inplace=True)

print('Downloading nltk data')
nltk.download('punkt_tab')
nltk.download('wordnet')
nltk.download('stopwords')
nltk.download('punkt')

print('Lemmatizing process begun')
english_stopwords = stopwords.words('english')
other_stopwords = [
    "na", "onye", "gi", "ka", "ya", "m", "ndi", "a", "o", "nke",
    "di", "ihe", "i", "no", "bu", "anyi", "ga", "igbo", "gị", "ike",
    "chukwu", "ọ", "biko", "e", "ma", "nwanne", "oma", "aka", "mma", "nna",
    "nwa", "ndị", "ha", "egwu", "the", "unu", "kwa", "ebe", "nne", "eme",
    "isi", "bụ", "dị", "maka", "nwoke", "si", "anyị", "okwu", "ji", "ego",
    "obi", "anya", "otu", "mgbe", "oge", "ị", "onwe", "ala", "mana", "eji",
    "da", "allah", "ya", "a", "ba", "ta", "na", "wannan", "ne", "kuma",
    "su", "sai", "mu", "yan", "ko", "mai", "dai", "shi", "ka", "yayi",
    "to", "amma", "ga", "haka", "yi", "daga", "ma", "duk", "kai", "masu",
    "wani", "sun", "zai", "sa", "ina", "nan", "idan", "wanda", "an", "ce",
    "ke", "suka", "cikin", "wa", "daya", "kasa", "iya", "yake", "domin",
    "in", "kan", "yana", "aka", "za", "me", "don", "har", "ake", "gaba",
    "akwai", "yadda", "abin", "di", "abeg", "wetin", "sef", "abi", "wahala",
    "comot", "shey", "pikin", "pesin", "sey", "deh", "weda", "pipo", "kon",
    "tok", "dis", "im", "bin", "wit", "fit", "de", "oda", "don", "e",
    "dat", "wen", "d", "kain", "tins", "na", "wia", "dey", "tó", "àwọn",
    "ń", "pé", "tí", "ṣe", "máa", "ní", "wọ́n", "ó", "ni", "kí",
    "sì", "sí", "jẹ́", "ti", "bá", "a", "fi", "lè", "náà", "kan",
    "fún", "láti", "rẹ̀", "sọ", "wọn", "ohun", "àti", "bí", "nínú", "wà",
    "kò", "wa", "wá", "yìí", "ló", "rí", "kó", "ká", "lọ", "o",
    "mi", "mo", "gbogbo", "ọmọ", "ò", "í", "ẹ", "á", "ọ̀rọ̀", "ẹni",
    "ara", "fẹ́", "i", "wo", "gbé", "pa", "ọdún", "di", "kì", "yóò"
]
stopwords = set(english_stopwords + other_stopwords)
print(stopwords)
lemmatizer = WordNetLemmatizer()  # to convert plural to singular or picks the shortest version of a word

def clean_text(text: str):
    text = text.lower()  # Convert to lowercase
    text = re.sub(r'\W+', ' ', text)  # Remove non-word characters
    text = re.sub(r'\d+', '', text)  # Remove numbers
    text = re.sub(r'\s+', ' ', text).strip()  # Remove extra spaces
    text = re.sub(r"http\S+|www\S+", "", text)  # Remove URLs
    text = re.sub(r"#\w+", "", text)  # Remove hashtags
    text = re.sub(r"@\w+", "", text)  # Remove mentions
    text = re.sub(r"[^\w\s]", "", text)  # Remove special characters
    text = emoji.replace_emoji(text, replace="")  # Remove emojis
    tokens = word_tokenize(text)  # Tokenize text
    tokens = [lemmatizer.lemmatize(word) for word in tokens if word not in stopwords]  # Lemmatization and stopword removal
    return ' '.join(tokens)


print('Cleaning text')
# Ensure required columns exist and drop rows with missing values
required_columns = ["title", "text", "label"]
missing_columns = [c for c in required_columns if c not in df.columns]
if missing_columns:
    raise KeyError(f"Missing expected columns: {missing_columns}. Available: {list(df.columns)}")

df = df.dropna(subset=required_columns)
df["title"] = df["title"].astype(str).apply(clean_text)
df["text"] = df["text"].astype(str).apply(clean_text)
print(df.tail())

# Model training
print('Train test split')
# We want to train on the concatenated text = title + text, not just splits of the columns.
df["combined_text"] = df["title"] + "\n\n" + df["text"]
X = df["combined_text"]
y = df["label"]
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.35, random_state=42)

# Vectorize text
print('Vectorizing text')
vectorizer = TfidfVectorizer(max_features=8000)
X_train_tfidf = vectorizer.fit_transform(X_train)
X_test_tfidf = vectorizer.transform(X_test)

# Train the model
print('Training the model')
model = RandomForestClassifier(n_estimators=100, random_state=42)
# model = LogisticRegression()
# model = SVC(kernel="linear")  # Using linear kernel for text data
model.fit(X_train_tfidf, y_train)
y_pred = model.predict(X_test_tfidf)

# Calculate evaluation metrics
print('Calculating metrics')
accuracy = accuracy_score(y_test, y_pred)
precision = precision_score(y_test, y_pred, average="weighted")
recall = recall_score(y_test, y_pred, average="weighted")
f1 = f1_score(y_test, y_pred, average="weighted")

# Print results
print(f"Model Accuracy: {accuracy:.4f}")
print(f"Precision: {precision:.4f}")
print(f"Recall: {recall:.4f}")
print(f"F1 Score: {f1:.4f}")

# Classification report (still useful for a breakdown)
print("\nDetailed Classification Report:")
print(classification_report(y_test, y_pred))

# Save model and vectorizer
print('Saving model and vectorizer')
joblib.dump(model, "models/fake_news_detection_model.pkl")
joblib.dump(vectorizer, "models/fake_news_detection_tfidf_vectorizer.pkl")

print('Training completed successfully!')

# Logistic regression
# Model Accuracy: 0.9682
# Precision: 0.9682
# Recall: 0.9682
# F1 Score: 0.9682

# Detailed Classification Report:
#               precision    recall  f1-score   support

#            0       0.96      0.97      0.97      6547
#            1       0.97      0.97      0.97      7658

#     accuracy                           0.97     14205
#    macro avg       0.97      0.97      0.97     14205
# weighted avg       0.97      0.97      0.97     14205


# Random Forest 
# Model Accuracy: 0.9793
# Precision: 0.9795
# Recall: 0.9793
# F1 Score: 0.9793

# Detailed Classification Report:
#               precision    recall  f1-score   support

#            0       0.97      0.99      0.98      6547
#            1       0.99      0.97      0.98      7658

#     accuracy                           0.98     14205
#    macro avg       0.98      0.98      0.98     14205
# weighted avg       0.98      0.98      0.98     14205