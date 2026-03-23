from fastapi import FastAPI, HTTPException, Depends
from sqlalchemy import create_engine, Column, Integer, String
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, Session
from pydantic import BaseModel

DATABASE_URL = "postgresql://pavel_admin:wms_password_2026@db:5432/wms_warehouse"
engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

class Product(Base):
    __tablename__ = "products"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String)
    sku = Column(String)
    barcode = Column(String, unique=True)
    stock_quantity = Column(Integer)

class StockUpdate(BaseModel):
    barcode: str
    quantity: int

app = FastAPI()

def get_db():
    db = SessionLocal()
    try: yield db
    finally: db.close()

@app.get("/product/{barcode}")
def get_product(barcode: str, db: Session = Depends(get_db)):
    product = db.query(Product).filter(Product.barcode == barcode).first()
    if not product:
        raise HTTPException(status_code=404, detail="Товар не найден")
    return product

@app.post("/stock/update")
def update_stock(data: StockUpdate, db: Session = Depends(get_db)):
    product = db.query(Product).filter(Product.barcode == data.barcode).first()
    if not product:
        raise HTTPException(status_code=404, detail="Товар не найден")
    
    product.stock_quantity += data.quantity
    db.commit()
    db.refresh(product)
    # Возвращаем ID, чтобы вы нашли его в Adminer
    return {"status": "success", "id": product.id, "new_quantity": product.stock_quantity}
