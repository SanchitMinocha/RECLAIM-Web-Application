from django.conf import settings


def basemap_settings(request):
    return {"carto_basemaps_api_key": settings.CARTO_BASEMAPS_API_KEY}
