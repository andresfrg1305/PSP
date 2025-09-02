from django.contrib import admin
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import Usuario

# Register your models here.

from django.contrib import admin
from .models import *

class ParqueaderoAdmin(admin.ModelAdmin):
    list_display = ('numero_parqueadero', 'tipo', 'ubicacion', 'estado')
    list_filter = ('tipo', 'estado')
    search_fields = ('numero_parqueadero', 'ubicacion')

class ResidenteAdmin(admin.ModelAdmin):
    list_display = ('persona', 'unidad_residencial', 'fecha_inicio_residencia', 'estado')
    list_filter = ('estado', 'unidad_residencial')
    search_fields = ('persona__nombre', 'persona__apellido', 'persona__numero_documento')

class AsignacionParqueoAdmin(admin.ModelAdmin):
    list_display = ('parqueadero', 'residente', 'fecha_inicio_asignacion', 'fecha_fin_asignacion', 'estado_asignacion')
    list_filter = ('estado_asignacion', 'parqueadero__tipo')
    search_fields = ('residente__persona__nombre', 'residente__persona__apellido', 'parqueadero__numero_parqueadero')
    date_hierarchy = 'fecha_inicio_asignacion'

admin.site.register(TipoDocumento)
admin.site.register(UnidadResidencial)
admin.site.register(Persona)
admin.site.register(Residente, ResidenteAdmin)
admin.site.register(TipoVehiculo)
admin.site.register(Vehiculo)
admin.site.register(Pago)
admin.site.register(Parqueadero, ParqueaderoAdmin)
admin.site.register(AsignacionParqueo, AsignacionParqueoAdmin)
admin.site.register(Usuario, UserAdmin)