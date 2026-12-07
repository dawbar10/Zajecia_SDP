_layer = None
_raster = None
_raster_profile = None

def set_layer(layer_to_remember):
    global _layer
    _layer = layer_to_remember

def get_layer():
    return _layer

def set_raster(raster_data, profile=None):
    global _raster, _raster_profile
    _raster = raster_data
    _raster_profile = profile

def get_raster():
    return _raster

def get_raster_profile():
    return _raster_profile
