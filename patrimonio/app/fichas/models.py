from django.db import models
from django.core.validators import FileExtensionValidator

class Ficha(models.Model):
    nro_id = models.IntegerField()                    # obligatorio
    sigla_cicpse = models.IntegerField()              # obligatorio
    sigla_renicoa = models.CharField(max_length=100, blank=True)
    otros_nros = models.CharField(max_length=200, blank=True)
    nombre_coleccion = models.CharField(max_length=200, blank=True)  # ← ahora opcional
    nombre_descriptivo = models.CharField(max_length=200)            # obligatorio
    tipo_material = models.CharField(max_length=100)                 # obligatorio
    anio_coleccion = models.CharField(max_length=20, blank=True)
    forma_ingreso = models.CharField(max_length=100, blank=True)
    ubicacion = models.CharField(max_length=200, blank=True)
    otros_datos = models.TextField(blank=True)
    # … resto igual …


    # --- Datos de Procedencia ---
    pais = models.CharField(max_length=100, blank=True)
    pais_region = models.CharField(max_length=100, blank=True)
    departamento = models.CharField(max_length=100, blank=True)
    localidad = models.CharField(max_length=100, blank=True)
    sitio_arqueologico = models.CharField(max_length=200, blank=True)
    datos_contextuales = models.TextField(blank=True)

       #-----Datos del Registro-----
    fecha_registro = models.DateField(blank=True, null=True)
    nombre_apellido = models.CharField(max_length=200, blank=True)
    dni = models.IntegerField(blank=True, null=True)
    designacion = models.CharField(max_length=200, blank=True)
    contacto = models.CharField(max_length=50, blank=True)

     # --- Descripcion del Objeto ---
    forma = models.CharField(max_length=100, blank=True)
    tecnica = models.CharField(max_length=100, blank=True)
    descripcion = models.CharField(max_length=100, blank=True)
    adscripcion_cultural_temporal = models.CharField(max_length=100, blank=True)

        # --- Medidas del Objeto (en cm.) ---
    altura_largo = models.DecimalField(max_digits=6, decimal_places=2, blank=True, null=True)
    ancho_diametro_maximo = models.DecimalField(max_digits=6, decimal_places=2, blank=True, null=True)
    espesor = models.DecimalField(max_digits=6, decimal_places=2, blank=True, null=True)
    otras_alturas = models.DecimalField(max_digits=6, decimal_places=2, blank=True, null=True)
    diametro_minimo = models.DecimalField(max_digits=6, decimal_places=2, blank=True, null=True)
    otras_medidas = models.CharField(max_length=200, blank=True)

        # --- ESTADO DE CONSERVACIÓN ---
    estado_conservacion = models.CharField(max_length=50, blank=True)
    estado_estructural = models.CharField(max_length=50, blank=True)
    estado_superficie = models.CharField(max_length=50, blank=True)

    deterioro_quimico = models.CharField(max_length=50, blank=True)
    deterioro_mecanico = models.CharField(max_length=50, blank=True)
    deterioro_biologico = models.CharField(max_length=50, blank=True)

    intervenciones = models.TextField(blank=True)
    observaciones = models.TextField(blank=True)


        # --- DATOS ADICIONALES ---
    intervenciones_investigacion = models.TextField(blank=True)
    prestamos_exposiciones = models.TextField(blank=True)
    ubicaciones_anteriores = models.TextField(blank=True)
    documentacion_asociada = models.TextField(blank=True)
    asociacion_otros_lotes_objetos = models.TextField(blank=True)
    historia_objeto = models.TextField(blank=True)
    otra_informacion = models.TextField(blank=True)

   

    # --- FOTOGRAFÍAS ---
#---ImageField: permite subir una imagen y guarda su ruta---
#---upload_to='fotos/': guarda la imagen en media/fotos/---
#---blank=True, null=True: permite dejarla vacía---
#---FileExtensionValidator: valida que sea .jpg, .jpeg o .png---

    foto_sin_intervencion = models.ImageField(
        upload_to='fotos/', blank=True, null=True,
        validators=[FileExtensionValidator(allowed_extensions=['jpg', 'jpeg', 'png'])]
    )
    foto_intervenido = models.ImageField(
        upload_to='fotos/', blank=True, null=True
    )
    foto_rotulos = models.ImageField(
        upload_to='fotos/', blank=True, null=True
    )
    otras_fotografias = models.ImageField(
        upload_to='fotos/', blank=True, null=True
    )

    parent = models.ForeignKey('self', on_delete=models.CASCADE,
                               related_name='subfichas', blank=True, null=True)

    estado = models.CharField(
        max_length=20,
        choices=[('borrador', 'Borrador'), ('definitivo', 'Definitivo')],
        default='borrador'
    )

    def __str__(self):
        return f"{self.nro_id} - {self.nombre_descriptivo}"


class ProtocoloDenuncias(models.Model):
    # Información personal del denunciante
    nombre_apellido = models.CharField(max_length=255)
    domicilio = models.CharField(max_length=255)
    email = models.EmailField(blank=True, null=True)
    telefono_contacto = models.CharField(max_length=50)
    fecha_denuncia = models.DateField()

    # Información del material encontrado
    lugar_hallazgo = models.TextField()
    ubicacion_geo = models.CharField(max_length=255, blank=True, null=True)
    descripcion_hechos = models.TextField(blank=True, null=True)
    fotografia = models.ImageField(upload_to='denuncias_fotos/')
    otra_informacion = models.TextField(blank=True, null=True)

    # Declaración
    firma_denunciante = models.BooleanField(default=False)

    fecha_registro = models.DateTimeField(auto_now_add=True)




    def __str__(self):
        return f"Protocolo de Denuncia - {self.nombre_apellido} - {self.fecha_denuncia}"




class ActaIngreso(models.Model):
    ficha_madre = models.ForeignKey(
        'Ficha',
        on_delete=models.CASCADE,
        related_name='actas_ingreso',
        null=True,
        blank=True
    )
    numero_acta = models.CharField("Nº de acta", max_length=20)
    fecha = models.DateField("Fecha de ingreso")

    tipo_ingreso = models.CharField(
        "Tipo de ingreso",
        max_length=50,
        choices=[
            ("donacion", "Donación"),
            ("excavacion", "Excavación arqueológica"),
            ("legado", "Legado"),
            ("recoleccion", "Recolección"),
            ("transferencia", "Transferencia"),
            ("otro", "Otro"),
        ]
    )

    documentacion_respaldo = models.BooleanField(
        "Documentación respaldante", default=False
    )

    tipo_objeto = models.CharField(
        "Tipo de objeto",
        max_length=50,
        choices=[
            ("ceramico", "Cerámico"),
            ("litico", "Lítico"),
            ("madera", "Madera"),
            ("malacologico", "Malacológico"),
            ("metal", "Metal"),
            ("oseo", "Óseo"),
            ("paleontologico", "Paleontológico"),
            ("restos_humanos", "Restos humanos"),
            ("textil", "Textil"),
            ("otro", "Otro"),
        ]
    )

    descripcion_procedencia = models.TextField("Descripción y procedencia", blank=True)

    # Datos de la persona que entrega
    nombre_entrega = models.CharField("Nombre y apellido (entrega)", max_length=200)
    dni_entrega = models.CharField("DNI (entrega)", max_length=20, blank=True)
    direccion_entrega = models.CharField("Dirección (entrega)", max_length=200, blank=True)
    contacto_entrega = models.CharField("Tel./e-mail (entrega)", max_length=100, blank=True)

    # Datos del funcionario que recibe
    nombre_recibe = models.CharField("Nombre y apellido (recibe)", max_length=200)
    cargo_recibe = models.CharField("Cargo (recibe)", max_length=100)

    def __str__(self):
        return f"Acta {self.numero_acta} - {self.fecha}"


   



