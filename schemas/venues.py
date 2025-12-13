from pydantic import BaseModel

class VenueBase(BaseModel):
    name: str
    city: str | None = None
    address: str | None = None
    capacity: int | None = None

class VenueCreate(VenueBase):
    pass

class VenueResponse(VenueBase):
    id: int


class Venue(VenueResponse):
    class Config:
        from_attributes = True