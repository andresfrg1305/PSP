from django import forms
from .models import AsignacionParqueo, Parqueadero, Residente, Vehiculo
from django.core.exceptions import ValidationError
from django.utils import timezone

class AsignacionForm(forms.ModelForm):
    vehiculo = forms.ModelChoiceField(
        queryset=Vehiculo.objects.none(),
        required=False,
        label="Vehículo (opcional)"
    )
    
    class Meta:
        model = AsignacionParqueo
        fields = ['parqueadero', 'residente', 'vehiculo', 'fecha_inicio_asignacion', 'fecha_fin_asignacion', 'observaciones']
        widgets = {
            'fecha_inicio_asignacion': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'fecha_fin_asignacion': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'observaciones': forms.Textarea(attrs={'rows': 3, 'class': 'form-control'}),
        }
        labels = {
            'parqueadero': 'Parqueadero',
            'residente': 'Residente',
            'fecha_inicio_asignacion': 'Fecha de inicio',
            'fecha_fin_asignacion': 'Fecha de fin',
            'observaciones': 'Observaciones',
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        
        # Filtramos parqueaderos disponibles
        self.fields['parqueadero'].queryset = Parqueadero.objects.filter(estado='disponible')
        
        # Filtramos residentes activos
        self.fields['residente'].queryset = Residente.objects.filter(estado='activo')
        
        # Configuramos el formato de visualización
        self.fields['parqueadero'].label_from_instance = lambda obj: f"{obj.numero_parqueadero} ({obj.get_tipo_display()}) - {obj.ubicacion or 'Sin ubicación'}"
        self.fields['residente'].label_from_instance = lambda obj: f"{obj.persona.nombre_completo} - {obj.unidad_residencial.numero_unidad}"
        
        # Si se ha seleccionado un residente, actualizar los vehículos
        if 'residente' in self.data:
            try:
                residente_id = int(self.data.get('residente'))
                self.fields['vehiculo'].queryset = Vehiculo.objects.filter(residente_id=residente_id)
            except (ValueError, TypeError):
                pass
        elif self.instance.pk:
            self.fields['vehiculo'].queryset = self.instance.residente.vehiculos.all()

    def clean(self):
        cleaned_data = super().clean()
        fecha_inicio = cleaned_data.get('fecha_inicio_asignacion')
        fecha_fin = cleaned_data.get('fecha_fin_asignacion')
        parqueadero = cleaned_data.get('parqueadero')
        residente = cleaned_data.get('residente')
        vehiculo = cleaned_data.get('vehiculo')

        # Validaciones adicionales
        if fecha_inicio and fecha_fin:
            if fecha_fin < fecha_inicio:
                raise ValidationError("La fecha de fin no puede ser anterior a la fecha de inicio")
            
            if fecha_inicio < timezone.now().date():
                raise ValidationError("No se pueden asignar parqueaderos con fechas pasadas")

        if parqueadero and parqueadero.estado != 'disponible':
            raise ValidationError("El parqueadero seleccionado ya no está disponible")

        if vehiculo and vehiculo.residente != residente:
            raise ValidationError("El vehículo seleccionado no pertenece al residente")

        return cleaned_data