# fichas/urls.py
from django.urls import path
from . import views

app_name = 'fichas'

urlpatterns = [
    # 1️⃣ Listado principal de fichas (solo las guardadas de forma definitiva)
    path('', views.lista_fichas, name='lista_fichas'),

    # 2️⃣ Nueva ficha madre
    # a) Formulario vacío (botón "Nueva Ficha")
    path("nueva-ficha/", views.formulario_madre_sin_id, name="formulario_madre_sin_id"),
    # b) Formulario con ficha existente (después de seleccionar subficha)
    path("nueva-ficha/<int:ficha_id>/", views.formulario_madre, name="formulario_madre"),

    # 3️⃣ Crear borrador (botón "Añadir Ficha" dentro del formulario madre)
    path("crear-borrador/", views.crear_borrador, name="crear_borrador"),

    # 4️⃣ Selección de tipo de subficha
    path('seleccionar-tipo/<int:ficha_id>/', views.seleccionar_tipo_ficha, name='seleccionar_tipo_ficha'),

    # 5️⃣ Previsualización / edición final de ficha
    path('detalle/<int:ficha_id>/', views.ficha_detalle, name='ficha_detalle'),

    # 6️⃣ Eliminación de fichas
    path('eliminar/', views.eliminar_fichas, name='eliminar_fichas'),

    # 7️⃣ Subfichas específicas (cada tipo tiene su propio view)
    path('cargar/restos_humanos/', views.cargar_ficha_restos_humanos, name='cargar_ficha_restos_humanos'),
    path('cargar/yacimiento/', views.cargar_ficha_yacimiento, name='cargar_ficha_yacimiento'),
    path('cargar/biblioteca/', views.cargar_ficha_biblioteca, name='cargar_ficha_biblioteca'),
    path('cargar/arqueologia/', views.cargar_ficha_arqueologia, name='cargar_ficha_arqueologia'),
    path('cargar/acta-ingreso/', views.cargar_acta_ingreso, name='acta_ingreso'),
    path('cargar/protocolo-denuncias/', views.cargar_ficha_protocolo_denuncias, name='cargar_ficha_protocolo_denuncias'),
]
