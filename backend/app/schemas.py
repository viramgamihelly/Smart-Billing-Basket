
from pydantic import BaseModel, Field


class ProductCreate(BaseModel):
    name: str = Field(min_length=1)
    brand: str = ""
    price: float = Field(gt=0)
    expected_weight_g: float = Field(gt=0)
    tolerance_g: float = Field(default=5, ge=0)


class TagCreate(BaseModel):
    uid: str = Field(min_length=1)


class ScanRequest(BaseModel):
    uid: str = Field(min_length=1)
    weight_before_g: float = Field(ge=0)
    weight_after_g: float = Field(ge=0)


# A technical note: This first version assumes one product is 
# physically added or removed between the two stable weight readings. 
# Later, we'll improve the sensor-event handling for multiple products and noisy readings. 
# The billing logic will remain separate from the hardware communication.