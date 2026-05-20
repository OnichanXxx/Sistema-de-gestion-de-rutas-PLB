"""
URL configuration for PanaderiaLaBufa project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path
from django.conf import settings
from django.conf.urls.static import static
from usuarios import views as usuarios_views
from usuarios.views import VistaLogin


urlpatterns = [
    path('admin/', admin.site.urls),

    path('login/', VistaLogin.as_view(), name='login'),

    path('panel_admin/', usuarios_views.panel_admin, name='panel_admin'),

    path('', usuarios_views.panel_admin),

    path('repartidor/', usuarios_views.inicio_repartidor, name='inicio_repartidor'),

    path('finiquito/entregado/<int:finiquito_id>/', usuarios_views.marcar_entregado, name='marcar_entregado'),

    path('ruta/cerrar/<int:repartidor_id>/', usuarios_views.cerrar_ruta, name='cerrar_ruta'),

    path('editar_tienda/<int:tienda_id>/', usuarios_views.editar_tienda, name='editar_tienda'),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)