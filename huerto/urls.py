from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import *

router = DefaultRouter()
router.register(r'cultivos', CultivoViewSet, basename='cultivos')
router.register(r'riego', RegistrosRiegoViewSet, basename='riego')
router.register(r'gastos', GastoViewSet, basename='gastos')
router.register(r'cosechas', CosechasViewSet, basename='cosechas')

urlpatterns = [
    path('auth/registro/', RegistroUsuarioView.as_view(), name='registro_usuario'),
    path('auth/login/', LoginUsuarioView.as_view(), name='login_usuario'),
    path('api/resumen-cultivos/', ResumenCultivosAPIView.as_view(), name='resumen-cultivos'),
    path('api/reporte-resumen-pdf/', ReporteResumenPDFAPIView.as_view(), name='reporte-resumen-pdf'),
    path('', include(router.urls)),
]