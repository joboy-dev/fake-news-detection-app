from uuid import uuid4
import streamlit as st
import pandas as pd
from db.database import load_db
import plotly.express as px
from services.auth import AuthService
from db.models.fake_news import FakeNewsDetectionRecord, BatchFakeNewsDetection


AuthService.protect_page()
db = load_db()

st.title('📊 Dashboard')

# Display sentiment history
_, data, _ = FakeNewsDetectionRecord.fetch_by_field(db, paginate=False, user_id=st.session_state.current_user.id)

if data:
    # _, batch_data, _ = BatchFakeNewsDetection.fetch_by_field(db, paginate=False, user_id=st.session_state.current_user.id)
    
    # Set up tab screens
    # tab1, tab2, tab3 = st.tabs(['Overall Analysis', 'Batch Analysis', 'History'])
    tab1, tab2 = st.tabs(['Overall Analysis', 'History'])
    
    with tab1: 
        data = [
            {
                "title": d.title,
                "text": d.text,
                "label": d.label_str,
                "label_id": d.label,
                "created_at": d.created_at
            } for d in data
        ]    
        # Group by sentiment and count occurrences
        df = pd.DataFrame(data)
        fake_news_counts = df["label"].value_counts().reset_index()
        
        col1, col2 = st.columns(2)

        with col1:
            st.subheader("Bar Chart")
            bar_chart = px.bar(fake_news_counts, x="label", y="count", color="label", title="Fake News Count")
            st.plotly_chart(bar_chart, use_container_width=True, key=uuid4().hex)

        # Pie Chart
        with col2:
            st.subheader("Pie Chart")
            pie_chart = px.pie(fake_news_counts, names="label", values="count", title="Fake News Distribution")
            st.plotly_chart(pie_chart, use_container_width=True, key=uuid4().hex)

    # with tab2:
    #     # Initialize session state if not set
    #     if "show_details" not in st.session_state:
    #         st.session_state.show_details = {}
            
    #     st.subheader("Batch Analysis History")

    #     for batch in batch_data:
    #         batch_id = batch.id
    #         clean_data = [
    #             {
    #                 "text": d["text"],
    #                 "label_str": d["label_str"],
    #                 "label": d["label"]
    #             } for d in batch.data
    #         ]
    #         df = pd.DataFrame(clean_data)

    #         with st.expander(f"Analysis of {len(batch.data)} news articles conducted on {batch.created_at}"):
    #             subtab1, subtab2 = st.tabs(['Chart', 'Table'])
    #             with subtab1:
    #                 st.write(f"**Visual Analysis**")
                    
    #                 # Group by sentiment and count occurrences
    #                 fake_news_counts = df["label"].value_counts().reset_index()
                    
    #                 col1, col2 = st.columns(2)

    #                 with col1:
    #                     st.subheader("Bar Chart")
    #                     bar_chart = px.bar(fake_news_counts, x="label", y="count", color="label", title="Fake News Count")
    #                     st.plotly_chart(bar_chart, use_container_width=True, key=uuid4().hex)

    #                 # Pie Chart
    #                 with col2:
    #                     st.subheader("Pie Chart")
    #                     pie_chart = px.pie(fake_news_counts, names="label", values="count", title="Fake News Distribution")
    #                     st.plotly_chart(pie_chart, use_container_width=True, key=uuid4().hex)
                
    #             with subtab2:
    #                 st.write(f"**Detailed Analysis**")
    #                 st.dataframe(df, use_container_width=True)

    with tab2:    
        st.subheader("Detection History")
        st.dataframe(data, use_container_width=True)
else:
    st.info("No detection history found.")