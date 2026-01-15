import re
from typing import List
import emoji
import joblib
from sqlalchemy.orm import Session

from db.models.fake_news import BatchFakeNewsDetection, FakeNewsDetectionRecord


class FakeNewsDetectionService:
    def __init__(self):
        # Load the model and vectorizer
        self.model = joblib.load("models/fake_news_detection_model.pkl")
        self.vectorizer = joblib.load("models/fake_news_detection_tfidf_vectorizer.pkl")

    def detect_fake_news(self, title: str, text: str):
        def clean_text(text: str):
            text = text.lower()  # Lowercase
            text = re.sub(r'\W+', ' ', text)  # Remove non-word characters
            text = re.sub(r'\d+', '', text)  # Remove numbers
            text = re.sub(r'\s+', ' ', text).strip()  # Remove extra spaces
            text = re.sub(r"http\S+|www\S+", "", text)  # Remove URLs
            text = re.sub(r"#\w+", "", text)  # Remove hashtags
            text = re.sub(r"@\w+", "", text)  # Remove mentions
            text = re.sub(r"[^\w\s]", "", text)  # Remove special characters
            text = emoji.replace_emoji(text, replace="")  # Remove emojis
            return text
        
        # Apply the same preprocessing to the input text to match the model's input format (TF-IDF)
        full_text = f"{title}\n\n{text}"
        text = clean_text(full_text)  # Apply the same preprocessing
        text_tfidf = self.vectorizer.transform([full_text])
        prediction = int(self.model.predict(text_tfidf)[0]) 
        
        prediction_str = ""
        if prediction == 1:
            prediction_str = "Fake"
        elif prediction == 0:
            prediction_str = "Real"
        else:
            prediction_str="Unknown"
            
        return prediction_str, prediction
    
    
    def batch_detection(self, db: Session, document: str | List[str], user_id: str):
        
        data = []
        doc_list = document.split('\n') if isinstance(document, str) else document
        
        for text in doc_list:
            if text.strip() != "" and text.strip() is not None:
                prediction_str, prediction = self.detect_fake_news(text)
                
                # Save prediction to database
                fake_news_detection_record = FakeNewsDetectionRecord.create(
                    db=db,
                    user_id=user_id,
                    text=text,
                    label_str=prediction_str,
                    label=prediction,
                )
                
                data.append({
                    'id': fake_news_detection_record.id,
                    'text': text,
                    'label_str': prediction_str,
                    'label': prediction
                })
                
        
        # Save batch prediction
        BatchFakeNewsDetection.create(db=db, data=data, user_id=user_id)
        

fake_news_detection_service = FakeNewsDetectionService()