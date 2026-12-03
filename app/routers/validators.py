from fastapi import HTTPException

from app.models.users import User


def check_object(object, name: str):
    if object is None:
        raise HTTPException(
            status_code=404,
            detail=f'{name} not found or inactive'
        )


def check_review_grade(grade: int):
    if grade < 1 or grade > 5:
        raise HTTPException(
            status_code=422,
            detail="Grade should be beetween 1 and 5"
        )


def buyer_check(role: str):
    if role != 'buyer':
        raise HTTPException(
            status_code=403,
            detail='Only buyers can create reviews'
        )


def check_author_or_admin(user: User, author_id: int):
    if user.id != author_id:
        if user.role != 'admin':
            raise HTTPException(
                status_code=403,
                detail="User can't modify object"
            )