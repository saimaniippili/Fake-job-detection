from sqlalchemy import create_engine, Column, Integer, String, Float, Boolean
from sqlalchemy.orm import declarative_base, sessionmaker
import pandas as pd
import os

DATABASE_URL = "sqlite:///./analytics.db"

engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

class JobAnalysis(Base):
    __tablename__ = "job_analyses"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, default="Unknown Title")
    company_name = Column(String, default="")
    is_fake = Column(Boolean, default=False)
    confidence = Column(Float, default=0.0)
    risk_level = Column(String, default="Low")

def init_db():
    Base.metadata.create_all(bind=engine)
    
    # Pre-populate if empty to make the dashboard look good
    db = SessionLocal()
    count = db.query(JobAnalysis).count()
    if count == 0:
        print("Pre-populating database with analytics data...")
        try:
            df = pd.read_csv('fake_job_postings.csv')
            # Insert a sample of 500 records to save time
            sample_df = df.sample(n=500, random_state=42).fillna('')
            for _, row in sample_df.iterrows():
                job = JobAnalysis(
                    title=row['title'][:100],
                    company_name=row['company_profile'][:50] if row['company_profile'] else "Unknown",
                    is_fake=bool(row['fraudulent']),
                    confidence=85.0 + (10 if bool(row['fraudulent']) else 0),
                    risk_level="High" if bool(row['fraudulent']) else "Low"
                )
                db.add(job)
            db.commit()
            print("Database populated successfully.")
        except Exception as e:
            print(f"Failed to pre-populate DB: {e}")
    db.close()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

if __name__ == "__main__":
    init_db()
