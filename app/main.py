from fastapi import FastAPI, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List
import logging

from .database import engine, get_db, Base
from . import models, schemas
from .utils import calculate_distance

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Create database tables
Base.metadata.create_all(bind=engine)
logger.info("Database tables created")

# Initialize FastAPI app
app = FastAPI(
    title="Address Book API",
    description="API for managing addresses with geolocation",
    version="1.0.0"
)

@app.get("/")
def read_root():
    logger.info("Root endpoint accessed")
    return {
        "message": "Address Book API",
        "version": "1.0.0",
        "docs": "/docs"
    }
    
@app.post("/addresses/", response_model=schemas.AddressResponse, status_code=201)
def create_address(address: schemas.AddressCreate, db: Session = Depends(get_db)):
    logger.info(f"Creating new address in {address.city}")
    
    db_address = models.Address(**address.dict())
    db.add(db_address)
    db.commit()
    db.refresh(db_address)
    
    logger.info(f"Address created with ID: {db_address.id}")
    return db_address

@app.get("/addresses/", response_model=List[schemas.AddressResponse])
def get_addresses(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    logger.info(f"Fetching addresses (skip={skip}, limit={limit})")
    addresses = db.query(models.Address).offset(skip).limit(limit).all()
    logger.info(f"Found {len(addresses)} addresses")
    return addresses

@app.get("/addresses/{address_id}", response_model=schemas.AddressResponse)
def get_address(address_id: int, db: Session = Depends(get_db)):
    logger.info(f"Fetching address with ID: {address_id}")
    address = db.query(models.Address).filter(models.Address.id == address_id).first()
    
    if address is None:
        logger.warning(f"Address with ID {address_id} not found")
        raise HTTPException(status_code=404, detail="Address not found")
    
    return address

@app.put("/addresses/{address_id}", response_model=schemas.AddressResponse)
def update_address(
    address_id: int,
    address_update: schemas.AddressUpdate,
    db: Session = Depends(get_db)
):
    logger.info(f"Updating address with ID: {address_id}")
    
    db_address = db.query(models.Address).filter(models.Address.id == address_id).first()
    
    if db_address is None:
        logger.warning(f"Address with ID {address_id} not found")
        raise HTTPException(status_code=404, detail="Address not found")
    
    # Update only provided fields
    update_data = address_update.dict(exclude_unset=True)
    for key, value in update_data.items():
        setattr(db_address, key, value)
    
    db.commit()
    db.refresh(db_address)
    
    logger.info(f"Address {address_id} updated successfully")
    return db_address

@app.delete("/addresses/{address_id}", status_code=204)
def delete_address(address_id: int, db: Session = Depends(get_db)):
    logger.info(f"Deleting address with ID: {address_id}")
    
    db_address = db.query(models.Address).filter(models.Address.id == address_id).first()
    
    if db_address is None:
        logger.warning(f"Address with ID {address_id} not found")
        raise HTTPException(status_code=404, detail="Address not found")
    
    db.delete(db_address)
    db.commit()
    
    logger.info(f"Address {address_id} deleted successfully")
    return None

@app.get("/addresses/nearby/", response_model=List[schemas.AddressDistance])
def get_nearby_addresses(
    latitude: float = Query(..., ge=-90, le=90, description="Latitude coordinate"),
    longitude: float = Query(..., ge=-180, le=180, description="Longitude coordinate"),
    distance_km: float = Query(..., gt=0, description="Maximum distance in kilometers"),
    db: Session = Depends(get_db)
):
    logger.info(f"Searching for addresses within {distance_km}km of ({latitude}, {longitude})")
    
    # Get all addresses
    all_addresses = db.query(models.Address).all()
    nearby_addresses = []
    
    # Calculate distance for each address
    for address in all_addresses:
        dist = calculate_distance(latitude, longitude, address.latitude, address.longitude)
        
        if dist <= distance_km:
            # Convert to dict and add distance
            address_dict = {
                "id": address.id,
                "street": address.street,
                "city": address.city,
                "state": address.state,
                "country": address.country,
                "postal_code": address.postal_code,
                "latitude": address.latitude,
                "longitude": address.longitude,
                "created_at": address.created_at,
                "updated_at": address.updated_at,
                "distance_km": round(dist, 2)
            }
            nearby_addresses.append(address_dict)
    
    # Sort by distance
    nearby_addresses.sort(key=lambda x: x["distance_km"])
    
    logger.info(f"Found {len(nearby_addresses)} addresses within range")
    return nearby_addresses