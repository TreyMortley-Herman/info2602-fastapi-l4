from fastapi import APIRouter, Depends, HTTPException, status
from sqlmodel import select
from app.database import SessionDep
from app.models import Category, CategoryCreate, CategoryResponse, Todo, TodoResponse, RegularUser
from app.auth import AuthDep

category_router = APIRouter(tags=["Categories"])

@category_router.post("/category", response_model=CategoryResponse, status_code=status.HTTP_201_CREATED)
def create_category(payload: CategoryCreate, db: SessionDep, user: AuthDep):
    # only regular users can own categories in your model
    if getattr(user, "role", None) != "regular_user":
        raise HTTPException(status_code=403, detail="Only regular users can create categories")

    cat = Category(text=payload.text.strip(), user_id=user.id)
    db.add(cat)
    db.commit()
    db.refresh(cat)
    return cat


@category_router.get("/category/{cat_id}/todos", response_model=list[TodoResponse])
def get_todos_for_category(cat_id: int, db: SessionDep, user: AuthDep):
    # category must belong to current user
    cat = db.exec(select(Category).where(Category.id == cat_id, Category.user_id == user.id)).one_or_none()
    if not cat:
        raise HTTPException(status_code=404, detail="Category not found")

    todos = cat.todos
    for t in todos:
        _ = t.categories

    return todos