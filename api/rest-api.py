from typing import Optional, List
import logging

import os
from dotenv import load_dotenv

from fastapi import FastAPI, HTTPException, Query, Depends, status
from pydantic import BaseModel, Field, field_validator

from sqlalchemy import create_engine, Column, Integer, String, Float
from sqlalchemy.orm import sessionmaker, declarative_base, Session
from sqlalchemy.exc import IntegrityError

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


app = FastAPI(title="Group08 Food & Health Analysis API", version="1.0.0", description="REST API for the Country entity after normalization")

load_dotenv()
#Passwort in .env
DATABASE_URL = os.getenv("DATABASE_URL")
if not DATABASE_URL:
    raise RuntimeError("DATABASE_URL is not set!")


engine = create_engine(DATABASE_URL, pool_pre_ping=True)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


# SQLAlchemy ORM Model (Table Mapping) 
class CountryORM(Base):
    __tablename__ = "country"

    country_name = Column(String, primary_key=True)
    country_en = Column(String, nullable=True)
    country_code = Column(String, nullable=True)
    region_name = Column(String, nullable=True)
    m49_code = Column(Integer, nullable=True )
  




#  Pydantic Models 
class Country(BaseModel):
    country_name: str = Field(..., min_length=1, max_length=100, description="Primary key: country name")
    country_en: Optional[str] = Field(None, max_length=100, description="English country name")
    country_code: Optional[str] = Field(None, max_length=50, description="ISO country code") 
    region_name: Optional[str] = Field(None, max_length=200, description="Geographic region")
    m49_code: Optional[int] = Field(None, ge=1, le=999, description="UN M49 code")


    class Config:
        from_attributes = True
    
    @field_validator('country_name')
    @classmethod
    def country_name_not_empty(cls, v):
        if not v or v.strip() == "":
            raise ValueError('country_name cannot be empty or whitespace')
        return v.strip()


class UpdateCountry(BaseModel):
    country_en: Optional[str] = Field(None, max_length=100)
    country_code: Optional[str] = Field(None, max_length=50)
    region_name: Optional[str] = Field(None, max_length=200)
    m49_code: Optional[int] = Field(None, ge=1, le=999)
    


class ReplaceCountry(BaseModel):
    country_en: str = Field(..., max_length=100)
    country_code: str = Field(..., max_length=50)
    region_name: str = Field(..., max_length=200)
    m49_code: int = Field(..., ge=1, le=999)
    #dim_geo_code_type: str = Field(..., max_length=50)


def db_session():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@app.get("/", tags=["root"])
def root():
    return {
        "message": "Group08 Food & Health Analysis API",
        "version": "1.0.0",
        "endpoints": {
            "docs": "/docs",
            "countries": "/v1/countries/"
        }
    }



@app.get("/v1/countries/", response_model=List[Country],
          summary="Get countries",
          description= '''
          Retrieve countries with optional filters.

          Example request:
            GET /v1/countries/?country_name=Switzerland&limit=10
         
         Example response:
         [
           {
             "country_name": "Switzerland",
             "country_en": "Switzerland",
             "country_code": "CHE",
             "region_name": "Europe",
             "m49_code": 756
             
           }
         ]

         Filters support partial matching for text fields.

          ''')
def get_country(
    country_name: Optional[str] = Query(None, description="Filter by country name (partial match)"),
    country_en: Optional[str] = Query(None, description="Filter by country_en (partial match)"),
    country_code: Optional[str] = Query(None, description="Filter by country code (partial match)"),
    region_name: Optional[str] = Query(None, description="Filter by region name (partial match)"),
    m49_code: Optional[int] = Query(None, description="Filter by m49 code (exact match)"),
    limit: int = Query(100, ge=1, le=500, description="Max number of rows to return"),
    db: Session = Depends(db_session),
):
    logger.info(f"GET request with filters: country_name={country_name}, region={region_name}")

    if all(param is None for param in [country_name, country_en, country_code, region_name, m49_code]):
        raise HTTPException(
            status_code=400,
            detail={
                "error": "BadRequest",
                "message": "At least one query parameter must be provided",
                "available_filters": ["country_name", "country_en", "country_code", "region_name", "m49_code"]
            }
        )

    q = db.query(CountryORM)

    if country_name is not None:
        #q = q.filter(CountryORM.country_name == country_name)
        q = q.filter(CountryORM.country_name.ilike(f"%{country_name}%"))
    if country_en is not None:
        q = q.filter(CountryORM.country_en.ilike(f"%{country_en}%"))
    if country_code is not None:
        q = q.filter(CountryORM.country_code.ilike(f"%{country_code}%"))
    if region_name is not None:
        q = q.filter(CountryORM.region_name.ilike(f"%{region_name}%"))
    if m49_code is not None:
        q = q.filter(CountryORM.m49_code == m49_code)


    rows = q.order_by(CountryORM.country_name).limit(limit).all()

    if not rows:
        raise HTTPException(status_code=404, detail={
                "error": "NotFound",
                "message": "No countries found matching the provided filters"
            })
    logger.info(f"Returning {len(rows)} countries")
    return rows


#create new Country
@app.post("/v1/countries",
           response_model=Country,
             status_code=status.HTTP_201_CREATED,
             tags=["countries"],
             summary="Create countries",
             description="""
    Create a new country record.
    
    POST /v1/countries
    {
      "country_name": "Switzerland",
      "country_en": "Switzerland",
      "country_code": "CH",
      "region_name": "Europe",
      "m49_code": 756,
      
    }
    ```
    
    Returns: New country with status 201 Created.
    
    Constraints:
    - country_name is required and must be unique (Primary Key)
    - m49_code must be between 1-999
    """)
def create_country(payload: Country, db: Session = Depends(db_session)):
    logger.info(f"POST request to create country: {payload.country_name}")
    
    existing = (
        db.query(CountryORM)
        .filter(CountryORM.country_name == payload.country_name)
        .first()
    )

    if existing:
        logger.warning(f"Country '{payload.country_name}' already exists")
        raise HTTPException(status_code=409, detail={
                "error": "Conflict",
                "message": f"Country '{payload.country_name}' already exists",
                "existing_country": Country.model_validate(existing).model_dump()
            }
        )
    
    row = CountryORM(
        country_name=payload.country_name,
        country_en=payload.country_en,
        country_code=payload.country_code,
        region_name=payload.region_name,
        m49_code=payload.m49_code,
        
    )

    db.add(row)
    try:
        db.commit()
        db.refresh(row)
        logger.info(f"Country '{payload.country_name}' created successfully")
        return row
    except IntegrityError as e:
        db.rollback()
        logger.error(f"IntegrityError creating country: {str(e)}")
        raise HTTPException(
            status_code=409, 
            detail={
                "error": "IntegrityConstraintViolation",
                "message": "Failed to create country due to constraint violation"
            }
        )


#Delete Country
@app.delete("/v1/countries/{country_name}",
             status_code=status.HTTP_204_NO_CONTENT,
             tags=["countries"],
             summary="Delete country",
             description="""
    Delete a country from the database.
    
    Example request:
    
    DELETE /v1/countries/TestCountry
    
    Returns:204 No Content 

    
    Foreign key constraints with CASCADE DELETE on:
      - productcountry.country_name
      - productcountrytag.country_name
      Related records in productcountry and productcountrytag tables 
      will be automatically deleted.
    """)
def delete_country(country_name: str, db: Session = Depends(db_session)):
    logger.info(f"DELETE request for country: {country_name}")
    

    existing = (db.query(CountryORM).filter(CountryORM.country_name == country_name).first())

    if not existing:
         logger.warning(f"Country '{country_name}' not found for deletion")
         raise HTTPException(status_code=404, detail={
                "error": "NotFound",
                "message": f"Country '{country_name}' not found"
            })
    
    try:
        db.delete(existing)
        db.commit()
        logger.info(f"Country '{country_name}' deleted successfully (CASCADE)")
       
        return None
    except IntegrityError as e:
        db.rollback()
        logger.error(f"IntegrityError deleting country: {str(e)}")

        raise HTTPException(
            status_code=409, 
            detail={
                "error": "IntegrityConstraintViolation",
                "message": f"Cannot delete country '{country_name}': referenced by other records",
                "hint": "Some tables may have RESTRICT constraints. Check foreign key relationships.",
                "cascade_info": "productcountry and productcountrytag are deleted automatically"
            }
        )

#Update Country
@app.put("/v1/countries/{country_name}",
         status_code=status.HTTP_200_OK,
         tags=["countries"],
         summary="Update countries",
         description="""
    Completely update a country record. All fields must be provided.
    
   
    PUT /v1/countries/Switzerland
    {
      "country_en": "Swiss Confederation",
      "country_code": "CHE",
      "region_name": "Western Europe",
      "m49_code": 756,
      
    }
    
    """)

def replace_country(
    country_name: str,
    replacement: ReplaceCountry,
    db: Session = Depends(db_session),
):
    logger.info(f"PUT request to update country: {country_name}")
    existing = db.query(CountryORM).filter(
        CountryORM.country_name == country_name
    ).first()
    
    if not existing:
        logger.warning(f"Country '{country_name}' not found for replacement")
        raise HTTPException(status_code=404,  detail={
                "error": "NotFound",
                "message": f"Country '{country_name}' not found"
            })
    

    existing.country_en = replacement.country_en
    existing.country_code = replacement.country_code
    existing.region_name = replacement.region_name
    existing.m49_code = replacement.m49_code
    

    try:
        db.commit()
        db.refresh(existing)
        logger.info(f"Country '{country_name}' replaced successfully")
        return existing
    except IntegrityError as e:
        db.rollback()
        logger.error(f"IntegrityError replacing country: {str(e)}")
        raise HTTPException(
            status_code=409, 
            detail={
                "error": "IntegrityConstraintViolation",
                "message": "Failed to update country due to constraint violation"
            }
        )





