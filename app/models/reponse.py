
from pydantic import BaseModel

class MapResponse(BaseModel):
    url_template: str
    map_id: str
    attribution: str = "Map data © Google Earth Engine"