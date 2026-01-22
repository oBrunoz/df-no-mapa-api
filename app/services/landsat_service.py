"""Serviço para processamento de imagens Landsat 9 usando Google Earth Engine."""

import ee

def _apply_scale_factors(image):
    """Aplica fatores de escala para bandas ópticas e termais do Landsat 9."""
    optical_bands = image.select('SR_B.').multiply(0.0000275).add(-0.2)
    thermal_bands = image.select('ST_B.*').multiply(0.00341802).add(149.0)
    return image.addBands(optical_bands, None, True) \
                .addBands(thermal_bands, None, True)

def _cloud_mask(image):
    """Masca nuvens e sombras usando QA_PIXEL."""
    cloud_shadow_bitmask = (1 << 3)
    cloud_bitmask = (1 << 5)
    qa = image.select('QA_PIXEL')
    mask = qa.bitwiseAnd(cloud_shadow_bitmask).eq(0) \
             .And(qa.bitwiseAnd(cloud_bitmask).eq(0))
    return image.updateMask(mask)

def _get_annual_median_image(year: int):
    """
    Retorna a imagem mediana do Landsat 9 para o ano e região do DF.
    Centraliza a lógica de busca e pré-processamento.
    """
    start_date = f'{year}-01-01'
    end_date = f'{year}-12-31'
    
    # Geometria (Pode ser otimizado futuramente com asset ID)
    region = ee.FeatureCollection('FAO/GAUL/2015/level1') \
        .filter(ee.Filter.eq('ADM1_NAME', 'Distrito Federal'))

    collection = ee.ImageCollection("LANDSAT/LC09/C02/T1_L2") \
        .filterBounds(region) \
        .filterDate(start_date, end_date) \
        .map(_apply_scale_factors) \
        .map(_cloud_mask)
    
    return collection.median().clip(region), region

# --- Funções Públicas (Layers) ---

def get_ndvi_map_id(year: int):
    """Gera o MapID para o Índice de Vegetação (NDVI)."""
    image, _ = _get_annual_median_image(year)
    
    # Cálculo NDVI
    ndvi = image.normalizedDifference(['SR_B5', 'SR_B4']).rename('NDVI')
    
    # Parâmetros de visualização (Baseado no seu script)
    vis_params = {
        'min': -1,
        'max': 1,
        'palette': ['blue', 'white', 'green']
    }
    
    return ndvi.getMapId(vis_params)

def get_lst_map_id(year: int):
    """Gera o MapID para Temperatura de Superfície (LST)."""
    image, region = _get_annual_median_image(year)
    
    # 1. NDVI (Necessário para cálculo de emissividade)
    ndvi = image.normalizedDifference(['SR_B5', 'SR_B4']).rename('NDVI')
    
    # 2. Min/Max NDVI (Custo computacional aqui: reduceRegion)
    # Nota: Usar scale=100 ou maior para acelerar a resposta da API se necessário
    ndvi_min = ee.Number(ndvi.reduceRegion(
        reducer=ee.Reducer.min(),
        geometry=region,
        scale=100, 
        maxPixels=1e9
    ).values().get(0))

    ndvi_max = ee.Number(ndvi.reduceRegion(
        reducer=ee.Reducer.max(),
        geometry=region,
        scale=100,
        maxPixels=1e9
    ).values().get(0))

    # 3. Fraction of Vegetation (FV)
    fv = ((ndvi.subtract(ndvi_min)).divide(ndvi_max.subtract(ndvi_min))) \
          .pow(ee.Number(2)) \
          .rename('FV')

    # 4. Emissivity (EM)
    em = fv.multiply(ee.Number(0.004)).add(ee.Number(0.986)).rename('EM')

    # 5. LST Calculation
    thermal = image.select('ST_B10').rename('thermal')
    lst = thermal.expression(
        '(TB / (1 + (0.00115 * (TB / 1.438)) * log(em))) - 273.15', {
            'TB': thermal.select('thermal'),
            'em': em
        }
    ).rename('LST')

    # 6. Visualização
    lst_palette = [
        '040274', '040281', '0502a3', '0502b8', '0502ce', '0502e6',
        '0602ff', '235cb1', '307ef3', '269db1', '30c8e2', '32d3ef',
        '3be285', '3ff38f', '86e26f', '3ae237', 'b5e22e', 'd6e21f',
        'fff705', 'ffd611', 'ffb613', 'ff8b13', 'ff6e08', 'ff500d',
        'ff0000', 'de0101', 'c21301', 'a71001', '911003'
    ]
    
    vis_params = {
        'min': 18.47, 
        'max': 42.86,
        'palette': lst_palette
    }

    return lst.getMapId(vis_params)

