from django.contrib.auth.models import AbstractUser
from django.conf import settings
from django.db import models
from django.utils import timezone

class Usuario(AbstractUser):

    ROLES = (
        ('admin', 'Administrador'),
        ('repartidor', 'Repartidor'),
    )

    rol = models.CharField(
        max_length=20,
        choices=ROLES
    )

class Tienda(models.Model):

    nombre_tienda = models.CharField(max_length=100)
    calle = models.CharField(max_length=255)
    numero_ext = models.CharField(max_length=255)
    numero_interior = models.CharField(max_length=255)
    colonia = models.CharField(max_length=255)
    municipio = models.CharField(max_length=255)
    estado = models.CharField(max_length=255)

    ubicacion_google_maps = models.TextField(blank=True, null=True)

    nombre_encargado = models.CharField(max_length=255)
    # Valor max en un Positive Integer = 2147483647, se sustituye por CharField
    numero_telefonico = models.CharField(max_length=10)

    repartidores = models.ManyToManyField(
        settings.AUTH_USER_MODEL,
        blank=True,
        related_name='tiendas'
    )

    def __str__(self):
        return self.nombre_tienda
    
class Finiquito(models.Model):

    repartidor = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        limit_choices_to={'rol': 'repartidor'}
    )

    tienda = models.ForeignKey('Tienda', on_delete=models.CASCADE)

    monto = models.DecimalField(max_digits=10, decimal_places=2)

    fecha = models.DateTimeField(auto_now_add=True)

    fecha_operacion = models.DateField(default=timezone.now)

    ESTADOS = (
        ('pendiente', 'Pendiente'),
        ('entregado', 'Entregado'),
    )

    estado = models.CharField(
        max_length=20,
        choices=ESTADOS,
        default='pendiente'
    )

    def __str__(self):
        return f"{self.repartidor} - {self.tienda} - {self.monto}"