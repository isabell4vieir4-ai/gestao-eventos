from django.contrib import admin
from django.urls import include, path

# Importações necessárias para o login JWT (Passo 10)
from rest_framework_simplejwt.views import (
    TokenObtainPairView,
    TokenRefreshView,
)

urlpatterns = [
    path("admin/", admin.site.urls),
    
    # Aponta para as rotas da API que você criou no arquivo eventos/urls.py
    path("api/", include("eventos.urls")),
    
    # Rotas de autenticação (JWT) que já vêm prontas
    path("api/token/", TokenObtainPairView.as_view(), name="token_obtain_pair"),
    path("api/token/refresh/", TokenRefreshView.as_view(), name="token_refresh"),
    path("", include("web.urls")), #rotas da interface (telas do site)
]
