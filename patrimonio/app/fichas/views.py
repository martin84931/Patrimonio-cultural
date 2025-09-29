# fichas/views.py
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.urls import reverse
from django.db import transaction
from django.db.models import Max
from django.db.models.fields import NOT_PROVIDED

from .forms import FichaForm, ActaIngresoForm, ProtocoloDenunciasForm
from .models import Ficha
from django.shortcuts import get_object_or_404, redirect, render




def formulario_madre(request, ficha_id=None):
    # Obtener o crear ficha madre
    if ficha_id:
        ficha = Ficha.objects.filter(id=ficha_id).first()
        if not ficha:
            messages.error(request, "Ficha madre no encontrada.")
            return redirect('fichas:lista_fichas')
    else:
        # Crear borrador mínimo con campos por defecto
        ficha = crear_ficha_borrador_con_defaults()
        ficha_id = ficha.id
        messages.info(request, f"✅ Se creó un borrador automáticamente (ID {ficha.id})")

    # Procesar POST
    if request.method == "POST":
        accion = request.POST.get("action")

        # Guardar temporal
        if accion == "guardar_temporal":
            form = FichaForm(request.POST, request.FILES, instance=ficha)
            if form.is_valid():
                ficha = form.save(commit=False)
                ficha.estado = "borrador"
                ficha.save()
                messages.success(request, f"Borrador guardado correctamente (ID {ficha.id})")
            else:
                # Guardar parcialmente aunque haya errores
                ficha = form.save(commit=False)
                ficha.estado = "borrador"
                ficha.save()
                messages.warning(request, "Borrador parcialmente guardado (corrige campos inválidos).")
            return redirect('fichas:formulario_madre', ficha_id=ficha.id)

        # Guardar definitivo
        elif accion == "guardar_definitivo":
            form = FichaForm(request.POST, request.FILES, instance=ficha)
            if form.is_valid():
                ficha = form.save(commit=False)
                ficha.estado = "definitivo"
                ficha.save()
                messages.success(request, "Ficha guardada definitivamente")
                return redirect('fichas:lista_fichas')
            else:
                messages.error(request, "Complete los campos obligatorios para guardar definitivamente")
                return redirect('fichas:formulario_madre', ficha_id=ficha.id)

        # Añadir subficha
        elif accion == "anadir_ficha":
            # Solo redirige de momento
            messages.info(request, "Funcionalidad de subficha aún no implementada")
            return redirect('fichas:formulario_madre', ficha_id=ficha.id)

    else:
        form = FichaForm(instance=ficha)

    return render(request, "fichas/formulario_madre.html", {"form": form, "ficha_madre": ficha})

# ==================== 1️⃣ Listado principal ====================
def lista_fichas(request):
    fichas = Ficha.objects.filter(estado='definitivo')  # solo fichas guardadas
    return render(request, 'fichas/lista_fichas.html', {'fichas': fichas})


# ==================== 2️⃣ Formulario madre vacío ====================
def formulario_madre_sin_id(request):
    """
    Vista para mostrar el formulario vacío desde 'Nueva Ficha'.
    """
    return render(request, 'fichas/formulario_madre.html', {'ficha': None})


# ==================== 4️⃣ Crear borrador ====================
def crear_borrador(request):
    """
    Crea un borrador directo desde el botón 'Añadir Ficha'
    y redirige a selección de tipo de subficha.
    """
    ficha = crear_ficha_borrador_con_defaults()
    return redirect('fichas:seleccionar_tipo_ficha', ficha_id=ficha.id)


def crear_ficha_borrador_con_defaults():
    """
    Crea una ficha en borrador con valores mínimos para los campos obligatorios,
    permitiendo que se guarde sin necesidad de completar nada en el formulario.
    """
    with transaction.atomic():
        # Obtener el siguiente nro_id
        ultimo_id = Ficha.objects.aggregate(Max('nro_id'))['nro_id__max'] or 0
        siguiente_id = ultimo_id + 1

        # Valores por defecto mínimos para obligatorios
        defaults = {
            'estado': 'borrador',
            'nro_id': siguiente_id,
            'sigla_cicpse': 0,                # valor temporal
            'nombre_descriptivo': 'Sin nombre',  # valor temporal
            'tipo_material': 'Sin material'      # valor temporal
        }

        # Revisar todos los campos del modelo
        campos = {f.name: f for f in Ficha._meta.fields}

        for nombre, campo in campos.items():
            if nombre in defaults or getattr(campo, 'primary_key', False):
                continue
            # Si el campo no puede ser null y no tiene default, asignamos temporal
            if (not campo.null and campo.default is NOT_PROVIDED and not getattr(campo, 'blank', False)):
                tipo = campo.get_internal_type()
                if tipo in ['CharField', 'TextField']:
                    defaults[nombre] = ''
                elif tipo in ['IntegerField', 'BigIntegerField', 'SmallIntegerField', 'PositiveIntegerField']:
                    defaults[nombre] = 0
                elif tipo == 'BooleanField':
                    defaults[nombre] = False

        # Crear la ficha con los defaults completos
        ficha = Ficha.objects.create(**defaults)
        return ficha



# ==================== 5️⃣ Seleccionar tipo de subficha ====================
def seleccionar_tipo_ficha(request, ficha_id):
    ficha = get_object_or_404(Ficha, id=ficha_id)

    if request.method == 'POST':
        tipo = request.POST.get('tipo_subficha')
        ficha.tipo_subficha = tipo
        ficha.save()
        return redirect('fichas:formulario_madre', ficha_id=ficha.id)

    # 👇 aquí enviamos ficha y el id que usa el template
    return render(
        request,
        'fichas/seleccionar_tipo_ficha.html',
        {
            'ficha': ficha,
            'ficha_madre_id': ficha.id,   # ← clave para los enlaces
        }
    )


# ==================== 6️⃣ Subfichas ====================
def cargar_subficha_generica(request, form_class, template_name, mensaje_guardado):
    ficha_id = request.POST.get("ficha_id") or request.GET.get("madre")
    if not ficha_id:
        messages.error(request, "No se proporcionó la ficha madre.")
        return redirect('fichas:lista_fichas')

    ficha_madre = get_object_or_404(Ficha, id=ficha_id)

    if request.method == "POST":
        form = form_class(request.POST, request.FILES)
        if form.is_valid():
            nueva_subficha = form.save(commit=False)
            nueva_subficha.parent = ficha_madre
            nueva_subficha.save()
            messages.success(request, mensaje_guardado)
            return redirect('fichas:formulario_madre', ficha_id=ficha_madre.id)
        else:
            messages.error(request, "Hay errores en el formulario.")
    else:
        form = form_class()

    return render(request, template_name, {"form": form, "ficha_madre": ficha_madre})


def cargar_ficha_arqueologia(request):
    return cargar_subficha_generica(request, FichaForm,
                                    "fichas/formulario.html",
                                    "Ficha Arqueología guardada correctamente")


def cargar_ficha_restos_humanos(request):
    return cargar_subficha_generica(request, FichaForm,
                                    "fichas/formulario_resto_humano.html",
                                    "Ficha Restos Humanos guardada correctamente")


def cargar_ficha_yacimiento(request):
    return cargar_subficha_generica(request, FichaForm,
                                    "fichas/formulario_yacimiento.html",
                                    "Ficha Yacimiento guardada correctamente")


def cargar_ficha_biblioteca(request):
    return cargar_subficha_generica(request, FichaForm,
                                    "fichas/formulario_biblioteca.html",
                                    "Ficha Biblioteca guardada correctamente")


def cargar_acta_ingreso(request):
    return cargar_subficha_generica(request, ActaIngresoForm,
                                    "fichas/formulario_acta_ingreso.html",
                                    "Acta de Ingreso guardada correctamente")


def cargar_ficha_protocolo_denuncias(request):
    return cargar_subficha_generica(request, ProtocoloDenunciasForm,
                                    "fichas/formulario_protocolo_denuncias.html",
                                    "Protocolo de Denuncias guardado correctamente")


# ==================== 7️⃣ Detalle de ficha ====================
def ficha_detalle(request, ficha_id):
    ficha = get_object_or_404(Ficha, id=ficha_id)
    form = FichaForm(instance=ficha)
    return render(request, 'fichas/ficha_detalle.html', {'form': form, 'ficha': ficha})


# ==================== 8️⃣ Eliminar fichas ====================
def eliminar_fichas(request):
    if request.method == "POST":
        ids = request.POST.getlist("fichas_seleccionadas")
        Ficha.objects.filter(id__in=ids).delete()
        messages.success(request, "Ficha(s) eliminada(s) correctamente.")
    return redirect('fichas:lista_fichas')
