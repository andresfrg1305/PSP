from django.db import models
from django.contrib.auth.models import AbstractUser, Group, Permission
from django.core.validators import MinValueValidator
from django.utils import timezone

class TipoDocumento(models.Model):
    nombre = models.CharField(max_length=50, unique=True)

    def __str__(self):
        return self.nombre

class UnidadResidencial(models.Model):
    numero_unidad = models.CharField(max_length=20, unique=True)
    bloque_torre = models.CharField(max_length=20, blank=True, null=True)
    area_m2 = models.DecimalField(max_digits=8, decimal_places=2, blank=True, null=True)
    observaciones = models.TextField(blank=True, null=True)

    def __str__(self):
        return f"Unidad {self.numero_unidad}"

class Persona(models.Model):
    tipo_documento = models.ForeignKey(TipoDocumento, on_delete=models.PROTECT)
    numero_documento = models.CharField(max_length=25, unique=True)
    nombre = models.CharField(max_length=50)
    apellido = models.CharField(max_length=50)
    telefono = models.CharField(max_length=20, blank=True, null=True)
    email = models.EmailField(max_length=100, unique=True, blank=True, null=True)

    class Meta:
        
        unique_together = ('tipo_documento', 'numero_documento')
        verbose_name_plural = "Personas"

    def __str__(self):
        return f"{self.nombre} {self.apellido}"

    @property
    def nombre_completo(self):
        return f"{self.nombre} {self.apellido}"

class Usuario(AbstractUser):
    persona = models.OneToOneField('Persona', on_delete=models.CASCADE, related_name='usuario', null=True, blank=True)
    rol = models.CharField(max_length=20, choices=[('administrador', 'Administrador'), ('residente', 'Residente')], default='administrador')
    
    # Agrega estos related_name para evitar conflictos
    groups = models.ManyToManyField(
        Group,
        verbose_name='groups',
        blank=True,
        help_text='The groups this user belongs to. A user will get all permissions granted to each of their groups.',
        related_name="usuario_groups",  # Nombre único
        related_query_name="usuario",
    )
    user_permissions = models.ManyToManyField(
        Permission,
        verbose_name='user permissions',
        blank=True,
        help_text='Specific permissions for this user.',
        related_name="usuario_permissions",  # Nombre único
        related_query_name="usuario",
    )

    def __str__(self):
        return self.username

class Residente(models.Model):
    ESTADOS = [('activo', 'Activo'), ('inactivo', 'Inactivo')]
    
    persona = models.OneToOneField(Persona, on_delete=models.CASCADE, related_name='residente')
    unidad_residencial = models.ForeignKey(UnidadResidencial, on_delete=models.CASCADE)
    fecha_inicio_residencia = models.DateField(default=timezone.now)
    estado = models.CharField(max_length=20, choices=ESTADOS, default='activo')

    def __str__(self):
        return f"{self.persona} - {self.unidad_residencial}"

class TipoVehiculo(models.Model):
    nombre = models.CharField(max_length=50, unique=True)

    def __str__(self):
        return self.nombre

class Vehiculo(models.Model):
    tipo_vehiculo = models.ForeignKey(TipoVehiculo, on_delete=models.PROTECT)
    placa = models.CharField(max_length=10, unique=True)
    marca = models.CharField(max_length=50, blank=True, null=True)
    modelo = models.CharField(max_length=50, blank=True, null=True)
    color = models.CharField(max_length=30, blank=True, null=True)
    residente = models.ForeignKey(Residente, on_delete=models.SET_NULL, null=True, blank=True, related_name='vehiculos')

    def __str__(self):
        return f"{self.placa} - {self.marca} {self.modelo}"

class Pago(models.Model):
    ESTADOS_PAGO = [
        ('pagado', 'Pagado'),
        ('pendiente', 'Pendiente'),
        ('atrasado', 'Atrasado'),
        ('exonerado', 'Exonerado')
    ]
    
    unidad_residencial = models.ForeignKey(UnidadResidencial, on_delete=models.CASCADE)
    fecha_pago = models.DateField(default=timezone.now)
    valor = models.DecimalField(max_digits=10, decimal_places=2, validators=[MinValueValidator(0)])
    periodo = models.CharField(max_length=7)  # Formato: YYYY-MM
    estado_pago = models.CharField(max_length=20, choices=ESTADOS_PAGO, default='pagado')

    class Meta:
        unique_together = ('unidad_residencial', 'periodo')
        verbose_name_plural = "Pagos"

    def __str__(self):
        return f"Pago {self.periodo} - {self.unidad_residencial}"

class Parqueadero(models.Model):
    TIPOS = [
        ('carro', 'Carro'),
        ('moto', 'Moto'),
        ('visitante', 'Visitante'),
        ('discapacitado', 'Discapacitado')
    ]
    ESTADOS = [
        ('disponible', 'Disponible'),
        ('ocupado', 'Ocupado'),
        ('mantenimiento', 'Mantenimiento'),
        ('no disponible', 'No disponible')
    ]
    
    numero_parqueadero = models.CharField(max_length=10, unique=True)
    tipo = models.CharField(max_length=20, choices=TIPOS, default='carro')
    ubicacion = models.CharField(max_length=50, blank=True, null=True)
    estado = models.CharField(max_length=20, choices=ESTADOS, default='disponible')

    def __str__(self):
        return f"Parqueadero {self.numero_parqueadero} ({self.get_tipo_display()})"

class AsignacionParqueo(models.Model):
    ESTADOS_ASIGNACION = [
        ('activa', 'Activa'),
        ('finalizada', 'Finalizada'),
        ('cancelada', 'Cancelada')
    ]
    
    parqueadero = models.ForeignKey(Parqueadero, on_delete=models.CASCADE)
    residente = models.ForeignKey(Residente, on_delete=models.CASCADE)
    vehiculo = models.ForeignKey(Vehiculo, on_delete=models.SET_NULL, null=True, blank=True)
    fecha_inicio_asignacion = models.DateField()
    fecha_fin_asignacion = models.DateField()
    fecha_registro = models.DateTimeField(auto_now_add=True)
    estado_asignacion = models.CharField(max_length=20, choices=ESTADOS_ASIGNACION, default='activa')
    observaciones = models.TextField(blank=True, null=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['parqueadero', 'fecha_inicio_asignacion', 'fecha_fin_asignacion'],
                name='unique_parqueadero_asignacion'
            )
        ]
        verbose_name_plural = "Asignaciones de Parqueo"

    def __str__(self):
        return f"Asignación {self.parqueadero} a {self.residente}"

    def clean(self):
        from django.core.exceptions import ValidationError
        
        # Validar que las fechas sean correctas
        if self.fecha_fin_asignacion < self.fecha_inicio_asignacion:
            raise ValidationError("La fecha de fin no puede ser anterior a la fecha de inicio")
        
        # Validar que el parqueadero esté disponible
        if self.parqueadero.estado != 'disponible' and not self.pk:
            raise ValidationError("El parqueadero seleccionado no está disponible")
        
        # Validar que no haya solapamiento de fechas
        if not self.pk:  # Solo para nuevas asignaciones
            solapamiento = AsignacionParqueo.objects.filter(
                parqueadero=self.parqueadero,
                estado_asignacion='activa',
                fecha_inicio_asignacion__lte=self.fecha_fin_asignacion,
                fecha_fin_asignacion__gte=self.fecha_inicio_asignacion
            ).exists()
            
            if solapamiento:
                raise ValidationError("El parqueadero ya está asignado en ese periodo")

    def save(self, *args, **kwargs):
        self.clean()
        super().save(*args, **kwargs)
        
        # Actualizar estado del parqueadero si es una nueva asignación
        if not self.pk:
            self.parqueadero.estado = 'ocupado'
            self.parqueadero.save()