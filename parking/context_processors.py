from .models import Parqueadero, Residente, AsignacionParqueo
from django.utils import timezone

def parking_stats(request):
    if not request.user.is_authenticated:
        return {}
    
    total_parqueaderos = Parqueadero.objects.count()
    disponibles_count = Parqueadero.objects.filter(estado='disponible').count()
    ocupados_count = total_parqueaderos - disponibles_count
    
    total_residentes = Residente.objects.filter(estado='activo').count()
    residentes_con_parqueadero = AsignacionParqueo.objects.filter(
        estado_asignacion='activa',
        fecha_inicio_asignacion__lte=timezone.now().date(),
        fecha_fin_asignacion__gte=timezone.now().date()
    ).values('residente').distinct().count()
    
    asignaciones_hoy = AsignacionParqueo.objects.filter(
        fecha_registro__date=timezone.now().date()
    ).count()
    
    asignaciones_mes = AsignacionParqueo.objects.filter(
        fecha_registro__month=timezone.now().month,
        fecha_registro__year=timezone.now().year
    ).count()
    
    return {
        'total_parqueaderos': total_parqueaderos,
        'disponibles_count': disponibles_count,
        'ocupados_count': ocupados_count,
        'porcentaje_disponibles': (disponibles_count / total_parqueaderos * 100) if total_parqueaderos > 0 else 0,
        'porcentaje_ocupados': (ocupados_count / total_parqueaderos * 100) if total_parqueaderos > 0 else 0,
        'total_residentes': total_residentes,
        'residentes_con_parqueadero': residentes_con_parqueadero,
        'porcentaje_con_parqueadero': (residentes_con_parqueadero / total_residentes * 100) if total_residentes > 0 else 0,
        'asignaciones_hoy': asignaciones_hoy,
        'asignaciones_mes': asignaciones_mes,
        'ultimos_parqueaderos': Parqueadero.objects.order_by('-id')[:5],
        'ultimos_residentes': Residente.objects.filter(estado='activo').order_by('-fecha_inicio_residencia')[:5],
    }