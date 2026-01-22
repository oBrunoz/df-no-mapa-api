from fastapi import APIRouter, HTTPException, Query
from app.models.reponse import MapResponse

router = APIRouter()

@router.get("/")
def read_root():
    return {"status": "online", "service": "DF no Mapa API"}

""" Retorna o Tile URL para a camada de Temperatura de Superfície (LST). """
@router.get("/api/layers/lst", response_model=MapResponse)
def get_land_surface_temperature(
    year: int = Query(..., description="Ano da análise (ex: 2024)")
):
    try:
        from app.services.landsat_service import get_lst_map_id
        
        result = get_lst_map_id(year)
        return MapResponse(
            url_template=result['tile_fetcher'].url_format,
            map_id=result['mapid']
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    
""" Retorna o Tile URL para a camada de Índice de Vegetação (NDVI). """
@router.get("/api/layers/ndvi", response_model=MapResponse)
def get_ndvi(
    year: int = Query(..., description="Ano da análise (ex: 2024)")
):
    try:
        from app.services.landsat_service import get_ndvi_map_id
        
        result = get_ndvi_map_id(year)
        return MapResponse(
            url_template=result['tile_fetcher'].url_format,
            map_id=result['mapid']
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
