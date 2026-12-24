from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app import services
from app.database import get_db
from app.deps import current_user
from app.models import User
from app.schemas import ItemIn, ItemUpdateIn, OptionIn, OptionUpdateIn

router = APIRouter(prefix="/api", tags=["options"])


@router.post("/decisions/{decision_id}/options", status_code=201)
def add_option(decision_id: int, body: OptionIn,
               user: User = Depends(current_user), db: Session = Depends(get_db)):
    return services.add_option(db, user.id, decision_id, body.name, body.notes)


@router.patch("/options/{option_id}")
def update_option(option_id: int, body: OptionUpdateIn,
                  user: User = Depends(current_user), db: Session = Depends(get_db)):
    return services.update_option(db, user.id, option_id, body.name, body.notes)


@router.delete("/options/{option_id}")
def delete_option(option_id: int, user: User = Depends(current_user), db: Session = Depends(get_db)):
    return services.delete_option(db, user.id, option_id)


@router.post("/options/{option_id}/items", status_code=201)
def add_item(option_id: int, body: ItemIn,
             user: User = Depends(current_user), db: Session = Depends(get_db)):
    return services.add_item(db, user.id, option_id, body.type, body.text, body.weight)


@router.patch("/items/{item_id}")
def update_item(item_id: int, body: ItemUpdateIn,
                user: User = Depends(current_user), db: Session = Depends(get_db)):
    return services.update_item(db, user.id, item_id, body.type, body.text, body.weight)


@router.delete("/items/{item_id}")
def delete_item(item_id: int, user: User = Depends(current_user), db: Session = Depends(get_db)):
    return services.delete_item(db, user.id, item_id)
