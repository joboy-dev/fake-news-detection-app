import sqlalchemy as sa
from sqlalchemy import event, update
from sqlalchemy.orm import relationship, Session

from db.models.base import BaseTableModel


class FakeNewsDetectionRecord(BaseTableModel):
    __tablename__ = "fake_news_detection_records"
    
    title = sa.Column(sa.String(255), nullable=False)
    text = sa.Column(sa.Text, nullable=False)
    label_str = sa.Column(sa.String(255), nullable=False)
    label = sa.Column(sa.Integer, nullable=False)
    user_id = sa.Column(sa.String(255), nullable=False)
    

class BatchFakeNewsDetection(BaseTableModel):
    __tablename__ = "batch_fake_news_detections"
    
    data = sa.Column(sa.JSON, nullable=False)    
    user_id = sa.Column(sa.String, sa.ForeignKey("users.id"), nullable=False)
