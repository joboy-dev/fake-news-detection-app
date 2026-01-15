import streamlit as st
import threading

from db.database import load_db
from db.models.fake_news import FakeNewsDetectionRecord
from services.auth import AuthService
from services.fake_news_detection import fake_news_detection_service
from utils.messages import generate_message


AuthService.protect_page()
db = load_db()
user = st.session_state['current_user']

st.title('📈 Fake News Detection')

# tab1, tab2 = st.tabs(['Single', 'Batch'])
    
# with tab1:
# Prediction form
st.subheader("Enter text to detect fake news")
with st.form("detection_form"):
    title = st.text_input("Title")
    text = st.text_area('News Text', height=200)     
    submit = st.form_submit_button("Check News Validity", type='primary')

# Handle form submission
if submit:
    detection_result, detection_id = fake_news_detection_service.detect_fake_news(title, text)
    
    # Save prediction to database
    FakeNewsDetectionRecord.create(
        db,
        label_str=detection_result,
        label=detection_id,
        title=title,
        text=text,
        user_id=user.id
    )
    
    # Display prediction
    if detection_result == 'Real':
        st.success(generate_message(f"Detection Result: {detection_result}", "success"))
    elif detection_result == 'Fake':
        st.error(generate_message(f"Detection Result: {detection_result}", "error"))
    else:
        st.info(generate_message(f"Detection Result: {detection_result}", "info"))

# with tab2:
#     # def add_text_to_doc_list(doc: List, test: str):
#     #     doc.append(test)

#     st.subheader('Conduct batch detection')
#     st.write('All text should be put on a separate line')
    
#     with st.form('batch_detection_form'):
        
#         doc = st.text_area('Text (separated by a new line)', height=200)
        
#         submit_batch_text_button = st.form_submit_button("Batch Detection", type='primary')
        
#         if submit_batch_text_button:
#             threading.Thread(target=lambda: fake_news_detection_service.batch_detection(db=db, document=doc, user_id=user.id)).start()
#             st.success(generate_message("Batch detection started"))
            
        
#     st.divider()
    
#     # Batch detection form
#     st.subheader('Upload file to do batch fake news detection all at once')
#     st.write('The file should contain text each separated by a new line')
    
#     file = st.file_uploader("Upload CSV file", type=["txt", "pdf"])
#     doc = None
    
#     if file is not None:
#         if file.type == "text/plain":
#             content = file.read().decode("utf-8")
#             doc = st.text_area("📜 File Content", content, height=200, disabled=True)
        
#         elif file.type == "application/pdf":
#             import PyPDF2
#             reader = PyPDF2.PdfReader(file)
#             text = "\n".join([page.extract_text() for page in reader.pages if page.extract_text()])
#             doc = st.text_area("📜 Extracted PDF Text", text, height=200, disabled=True)
        
#     else:
#         st.warning(generate_message("Please upload a file.", "warning"))
        
#     with st.form('file_batch_detection_form'):
#         submit_batch_button = st.form_submit_button("Batch Detection", type='primary')
        
#         if submit_batch_button:
#             threading.Thread(target=lambda: fake_news_detection_service.batch_detection(db=db, document=doc, user_id=user.id)).start()
#             st.success(generate_message("Batch detection started"))