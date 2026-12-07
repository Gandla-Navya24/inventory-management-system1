from fastapi import FastAPI, Request, Form, Depends
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session

from database import SessionLocal, engine
from models import Product
import models

models.Base.metadata.create_all(bind=engine)

app = FastAPI()

templates = Jinja2Templates(directory="templates")


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# Home Page
@app.get("/")
def home(request: Request, db: Session = Depends(get_db)):
    products = db.query(Product).all()

    return templates.TemplateResponse(
    request=request,
    name="index.html",
    context={
        "products": products
    }
)


# Add Product Page
@app.get("/add")
def add_product_page(request: Request):
    return templates.TemplateResponse(
    request=request,
    name="add_product.html",
    context={}
)


# Add Product
@app.post("/add")
def add_product(
    name: str = Form(...),
    category: str = Form(...),
    quantity: int = Form(...),
    price: float = Form(...),
    db: Session = Depends(get_db)
):
    product = Product(
        name=name,
        category=category,
        quantity=quantity,
        price=price
    )

    db.add(product)
    db.commit()

    return RedirectResponse(
        url="/",
        status_code=303
    )


# Edit Page
@app.get("/edit/{product_id}")
def edit_page(request: Request, product_id: int, db: Session = Depends(get_db)):
    product = db.query(Product).filter(Product.id == product_id).first()

    return templates.TemplateResponse(
    request=request,
    name="edit_product.html",
    context={
        "product": product
    }
)

# Update Product
@app.post("/edit/{product_id}")
def update_product(
    product_id: int,
    name: str = Form(...),
    category: str = Form(...),
    quantity: int = Form(...),
    price: float = Form(...),
    db: Session = Depends(get_db)
):
    product = db.query(Product).filter(
        Product.id == product_id
    ).first()

    product.name = name
    product.category = category
    product.quantity = quantity
    product.price = price

    db.commit()

    return RedirectResponse(
        url="/",
        status_code=303
    )


# Delete Product
@app.get("/delete/{product_id}")
def delete_product(
    product_id: int,
    db: Session = Depends(get_db)
):
    product = db.query(Product).filter(
        Product.id == product_id
    ).first()

    db.delete(product)
    db.commit()

    return RedirectResponse(
        url="/",
        status_code=303
    )