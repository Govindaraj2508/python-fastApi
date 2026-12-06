from fastapi import FastAPI, Depends, HTTPException
from schemas import ToDo as ToDoSchema, ToDoCreate
from sqlalchemy.orm import Session
from database import SessionLocal, Base, engine
from models import Todo
Base.metadata.create_all(bind=engine)
app = FastAPI()

def get_db():
    db= SessionLocal()
    try:
        yield db
    finally:
        db.close()

#post - create ToDo
@app.post("/createTodo", response_model=ToDoSchema)
def create(todo: ToDoCreate, db: Session = Depends(get_db)):
    db_todo = Todo(**todo.dict())
    db.add(db_todo)
    db.commit()
    db.refresh(db_todo)
    return db_todo

@app.get("/todos", response_model=list[ToDoSchema])
def get_all_todos(db: Session = Depends(get_db)):
    return db.query(Todo).all()


@app.get("/get_todo/{todo_id}", response_model=ToDoSchema)
def get_one_todo(todo_id: int, db: Session = Depends(get_db)):
    todo = db.query(Todo).filter(Todo.id == todo_id).first()
    if not todo:
        raise HTTPException(status_code=404, detail="to do not found")
    return todo

@app.put("/update_todo/{todo_id}", response_model=ToDoSchema)
def update_todo(todo_id: int, updated:ToDoCreate, db: Session = Depends(get_db) ):
    todo = db.query(Todo).filter(Todo.id == todo_id).first()
    if not todo:
        raise HTTPException(status_code=404, detail="to do not found")
    for key, value in updated.dict().items():
        setattr(todo, key, value)
    db.commit()
    db.refresh(todo)
    return todo

@app.delete("/delete_todo/{todo_id}")
def delete_todo(todo_id: int, db: Session = Depends(get_db)):
    todo = db.query(Todo).filter(Todo.id == todo_id).first()
    if not todo:
        raise HTTPException(status_code=404, detail="to do not found")
    db.delete(todo)
    db.commit()
    return {"deleted id": todo_id, "message":"deleted successfully"}