from fastapi import FastAPI,HTTPException,Depends,status
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError

from app.schema import TaskCreate,TaskResponse,TaskUpdate,UserCreate,UserResponse,UserLogin
from app.database import SessionLocal,engine, Base,get_db
from app.models import Task as taskModel,User
from app.security import hash_password,verify_password,get_current_user,create_access_token

import logging

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(name)s - %(message)s"
)

logger = logging.getLogger(__name__)

app=FastAPI(
    title="Task Tracker API",
    description="A REST API for managing tasks",
    version="1.0.0"
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5500",
        "http://74.225.236.102:5500"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Base.metadata.create_all(bind=engine)


@app.get("/")
def home():
    return {
        "message": "Welcome to Task Tracker API"
    }
    
@app.get("/health")
def health_check():
    return {
        "status": "Healthy"
    }

@app.post("/task",status_code=201,response_model=TaskResponse)
def create_task(task: TaskCreate,db:Session=Depends(get_db),current_user:User=Depends(get_current_user)):
    new_task=taskModel(**task.model_dump(),user_id=current_user.id)
    
    try:
        db.add(new_task)
        db.commit()
        db.refresh(new_task)
        
        logger.info("Task Created Successfully with ID:%s",new_task.id)
        return new_task
    
    except SQLAlchemyError:
        db.rollback()
        logger.exception("Database error while creating")
        raise HTTPException(
            status_code=500,
            detail="Failed to create the task"
        )
        
    



@app.post("/register",response_model=UserResponse,status_code=status.HTTP_201_CREATED)
def register_user(user: UserCreate, db: Session = Depends(get_db)):
    existing_username=db.query(User).filter(
        User.username==user.username
    ).first()
    
    if existing_username:
        raise HTTPException(
            status_code=409,
            detail="Username already Exists"
        )
    
    existing_mail=db.query(User).filter(
        User.email==user.email
    ).first()
    
    if existing_mail:
        raise HTTPException(
            status_code=409,
            detail="Email already exists"
        )
        
    hashed_password=hash_password(user.password)
    
    new_user=User(
        username=user.username,
        email=user.email,
        hashed_password=hashed_password
    )
    
    db.add(new_user)
    try:
        db.commit()
        db.refresh(new_user)
    except Exception:
        db.rollback()
        raise

    return new_user

@app.post("/login")
def login_user(user:UserLogin,db:Session=Depends(get_db)):
    existing_user=db.query(User).filter(
        User.username==user.username
    ).first()
    
    if not existing_user:
        raise HTTPException(
            status_code=401,
            detail="Invalid username"
        )
        
    if not verify_password(user.password,existing_user.hashed_password):
        raise HTTPException(
            status_code=401,
            detail="Password is wrong"
        )
    
    access_token = create_access_token(
        data={"sub": str(existing_user.id)}
    )
    
    return {
        "access_token":access_token,
        "token_type":"bearer"
    }

@app.get("/task",response_model=list[TaskResponse])
def get_all_tasks(
    skip:int=0,
    limit:int=10,
    completed:bool=None,
    priority:str=None,
    search:str=None,
    db:Session=Depends(get_db),
    current_user: User = Depends(get_current_user)    
    ):
    
    logger.info("Fetching tasks for user ID:%s",current_user.id)
    query=db.query(taskModel).filter(
        taskModel.user_id==current_user.id
    )
    
    if completed is not None:
        query=query.filter(taskModel.completed==completed)
        
    if priority is not None:
        query=query.filter(taskModel.priority==priority)
        
    if search is not None:
        query=query.filter(
            taskModel.title.ilike(f"%{search}%") | taskModel.description.ilike(f"%{search}%")
        )
        
    tasks=query.offset(skip).limit(limit).all()
    
    logger.info("Successfully fetched %s Tasks",len(tasks))
    return tasks



@app.get("/task/{task_id}",response_model=TaskResponse)
def get_task(task_id:int,db:Session=Depends(get_db),current_user: User = Depends(get_current_user)):
    
    tasks=db.query(taskModel).filter(
        taskModel.id==task_id,
        taskModel.user_id == current_user.id
    ).first()
    
    if not tasks:
        raise HTTPException(
            status_code=404,
            detail="Task Not Found"
        )
    
    return tasks
        
        

@app.put("/task/{task_id}")
def update_task(
    task_id:int,
    updated_task:TaskCreate,
    db:Session=Depends(get_db),
    current_user=Depends(get_current_user)
    ):
    try:
        task=db.query(taskModel).filter(
            taskModel.id==task_id,
            taskModel.user_id==current_user.id
        ).first()
    
        if not task:   
            raise HTTPException(
                status_code=404,
                detail="Task not found"
            )
        
        updated_data=updated_task.model_dump(exclude_unset=True)
        
        for key,value in updated_data.items():
            setattr(task,key,value)
            
        db.commit()
        db.refresh(task)

        logger.info("Task updated Successfuly:ID %s",task_id)
        return task

    except SQLAlchemyError:
        db.rollback()
        logger.exception("Database Error while updating the task")
        
        raise HTTPException(
            status_code=505,
            detail="Database Error"
        )

@app.delete("/task/{task_id}")
def delete_task(task_id:int,db:Session=Depends(get_db),current_user=Depends(get_current_user)):
    task=db.query(taskModel).filter(
        taskModel.id==task_id,
        taskModel.user_id==current_user.id
    ).first()
    
    if not task:
        raise HTTPException(
            status_code=404,
            detail="Task not found"
        )
    
    db.delete(task)
    db.commit()
    
    return{
        "message":"Task Deleted successfully",
        "deleted_task": task
    }
    
@app.patch("/task/{task_id}", response_model=TaskResponse)
def partial_update_task(
    task_id: int,
    updated_task: TaskUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
    ):
    task = db.query(taskModel).filter(
        taskModel.id == task_id,
        taskModel.user_id==current_user.id
    ).first()

    if not task:
        raise HTTPException(
            status_code=404,
            detail="Task Not Found"
        )

    update_data = updated_task.model_dump(exclude_unset=True)

    for key, value in update_data.items():
        setattr(task, key, value)

    db.commit()
    db.refresh(task)

    return task