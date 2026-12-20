from sqlalchemy import Column,Integer,String,Boolean,ForeignKey
from sqlalchemy.orm import relationship
from app.database import Base

class User(Base):
    __tablename__="users"
    id=Column(Integer,primary_key=True,index=True)
    username=Column(String,unique=True,index=True)
    email=Column(String,unique=True,index=True)
    hashed_password= Column(String,nullable=False)
    
    tasks=relationship("Task",back_populates="owner")

class Task(Base):
    __tablename__="Tasks"
    id=Column(Integer,primary_key=True,index=True)
    title=Column(String,nullable=False)
    description=Column(String,nullable=False)
    completed=Column(Boolean,default=False)
    priority=Column(String,default="medium")
    user_id = Column(Integer, ForeignKey("users.id"))   
    
    owner = relationship("User", back_populates="tasks")


