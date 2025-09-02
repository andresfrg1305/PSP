from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Count
from django.utils import timezone
from .models import Parqueadero, Residente, AsignacionParqueo, Vehiculo
from .forms import AsignacionForm

@login_required
def dashboard(request):
    # Estadísticas adicionales para el dashboard
    asignaciones_activas = AsignacionParqueo.objects.filter(
        estado_asignacion='activa',
        fecha_inicio_asignacion__lte=timezone.now().date(),
        fecha_fin_asignacion__gte=timezone.now().date()
    ).count()
    
    residentes_sin_parqueadero = Residente.objects.filter(
        estado='activo'
    ).exclude(
        id__in=AsignacionParqueo.objects.filter(
            estado_asignacion='activa',
            fecha_inicio_asignacion__lte=timezone.now().date(),
            fecha_fin_asignacion__gte=timezone.now().date()
        ).values('residente')
    ).count()
    
    context = {
        'active_tab': 'dashboard',
        'asignaciones_activas': asignaciones_activas,
        'residentes_sin_parqueadero': residentes_sin_parqueadero,
    }
    return render(request, 'parking/dashboard.html', context)

@login_required
def parking_assignment(request):
    if request.method == 'POST':
        form = AsignacionForm(request.POST)
        if form.is_valid():
            try:
                asignacion = form.save(commit=False)
                
                # Verificar solapamiento (ya se hace en el clean del modelo)
                asignacion.save()
                
                messages.success(request, 'Parqueadero asignado exitosamente!')
                return redirect('parking_assignment')
            except Exception as e:
                messages.error(request, f'Error al asignar parqueadero: {str(e)}')
    else:
        form = AsignacionForm()
    
    # Obtener asignaciones recientes para mostrar
    asignaciones = AsignacionParqueo.objects.filter(
        estado_asignacion='activa'
    ).order_by('-fecha_registro')[:5]
    
    context = {
        'form': form,
        'asignaciones': asignaciones,
        'active_tab': 'assignment'
    }
    return render(request, 'parking/parking_assignment.html', context)

from django.http import JsonResponse
from .models import Vehiculo

def residente_vehiculos_api(request, residente_id):
    vehiculos = Vehiculo.objects.filter(residente_id=residente_id).values('id', 'placa', 'marca', 'modelo')
    return JsonResponse(list(vehiculos), safe=False)