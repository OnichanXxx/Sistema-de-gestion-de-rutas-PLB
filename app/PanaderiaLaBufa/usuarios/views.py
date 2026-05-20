from django.shortcuts import render, redirect, get_object_or_404

# Create your views here.
from django.contrib.auth.views import LoginView
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.contrib.auth import get_user_model
from .models import Tienda
from django.db.models import Sum
from .models import Finiquito
from django.utils.timezone import now
from django.contrib import messages
from django.utils import timezone


class VistaLogin(LoginView):

    template_name = 'login.html'

    def get_success_url(self):

        user = self.request.user

        if user.rol == 'admin':
            return '/panel_admin/'

        elif user.rol == 'repartidor':
            return '/repartidor/'

        return '/'

@login_required
def inicio(request):

    return render(
        request,
        'blank.html'
    )


Usuario = get_user_model()

@login_required
def panel_admin(request):

    if request.user.rol != 'admin':
        raise PermissionDenied

    if request.method == 'POST':

        if 'crear_usuario' in request.POST:
            print(request.POST)
            Usuario.objects.create_user(
                username=request.POST.get('username'),
                password=request.POST.get('password'),
                rol=request.POST.get('rol')
            )
            print("USUARIO CREADO")

        elif 'crear_tienda' in request.POST:

            Tienda.objects.create(
                nombre_tienda=request.POST.get('nombre_tienda'),
                calle=request.POST.get('calle'),
                numero_ext=request.POST.get('numero_ext'),
                numero_interior=request.POST.get('numero_interior'),
                colonia=request.POST.get('colonia'),
                municipio=request.POST.get('municipio'),
                estado=request.POST.get('estado'),
                ubicacion_google_maps=request.POST.get('ubicacion_google_maps'),
                nombre_encargado=request.POST.get('nombre_encargado'),
                numero_telefonico=request.POST.get('numero_telefonico')
            )

        elif 'asignar_tiendas' in request.POST:

            repartidor_id = request.POST.get('repartidor')
            tiendas_ids = request.POST.getlist('tiendas')

            repartidor = Usuario.objects.get(id=repartidor_id)

            tiendas = Tienda.objects.filter(id__in=tiendas_ids)

            for tienda in tiendas:
                tienda.repartidores.add(repartidor)

        return redirect('panel_admin')

    repartidores = Usuario.objects.filter(rol='repartidor')
    tiendas = Tienda.objects.all()

    datos_repartidores = []
    hoy = now().date()
    for r in repartidores:

        total = Finiquito.objects.filter(
            repartidor=r,
            fecha_operacion=hoy
        ).aggregate(total=Sum('monto'))['total'] or 0

        tiendas_info = []

        for tienda in r.tiendas.all():

            total_tienda = Finiquito.objects.filter(
                repartidor=r,
                tienda=tienda,
                fecha_operacion=hoy
            ).aggregate(total=Sum('monto'))['total'] or 0

            tiendas_info.append({
                'tienda': tienda,
                'total': total_tienda
            })

        datos_repartidores.append({
            'repartidor': r,
            'total': total,
            'tiendas': tiendas_info
        })

    return render(request, 'panel_admin.html', {
        'repartidores': repartidores,
        'tiendas': tiendas,
        'datos_repartidores': datos_repartidores
    })
@login_required
def inicio_repartidor(request):

    if request.user.rol != 'repartidor':
        raise PermissionDenied

    hoy = now().date()

    if request.method == 'POST':

        tienda_id = request.POST.get('tienda_id')
        monto = request.POST.get('monto')

        tienda = Tienda.objects.get(id=tienda_id)

        existe = Finiquito.objects.filter(
            repartidor=request.user,
            tienda=tienda,
            fecha_operacion=hoy
        ).exists()

        if existe:
            messages.error(request, "Ya registraste el finiquito de esta tienda hoy.")
            return redirect('inicio_repartidor')

        Finiquito.objects.create(
            repartidor=request.user,
            tienda=tienda,
            monto=monto,
            fecha_operacion=hoy
        )

        messages.success(request, "Finiquito registrado correctamente.")
        return redirect('inicio_repartidor')

    # SOLO TIENDAS ASIGNADAS (sin histórico aquí)
    tiendas = request.user.tiendas.all()

    # FINIQUITOS SOLO DEL DÍA ACTUAL
    finiquitos_hoy = Finiquito.objects.filter(
        repartidor=request.user,
        fecha_operacion=hoy
    )

    return render(request, 'repartidor.html', {
        'tiendas': tiendas,
        'finiquitos': finiquitos_hoy
    })


@login_required
def marcar_entregado(request, finiquito_id):

    if request.user.rol != 'admin':
        raise PermissionDenied

    finiquito = get_object_or_404(Finiquito, id=finiquito_id)

    finiquito.estado = 'entregado'
    finiquito.save()

    return redirect('panel_admin')

@login_required
def cerrar_ruta(request, repartidor_id):

    if request.user.rol != 'admin':
        raise PermissionDenied

    hoy = timezone.now().date()

    Finiquito.objects.filter(
        repartidor_id=repartidor_id,
        fecha_operacion=hoy
    ).update(estado='entregado')

    return redirect('panel_admin')

@login_required
def editar_tienda(request, tienda_id):

    if request.user.rol != 'admin':
        raise PermissionDenied

    tienda = get_object_or_404(
        Tienda,
        id=tienda_id
    )

    if request.method == 'POST':

        tienda.nombre_tienda = request.POST.get('nombre_tienda')
        tienda.calle = request.POST.get('calle')
        tienda.numero_ext = request.POST.get('numero_ext')
        tienda.numero_interior = request.POST.get('numero_interior')
        tienda.colonia = request.POST.get('colonia')
        tienda.municipio = request.POST.get('municipio')
        tienda.estado = request.POST.get('estado')
        tienda.ubicacion_google_maps = request.POST.get('ubicacion_google_maps')
        tienda.nombre_encargado = request.POST.get('nombre_encargado')
        tienda.numero_telefonico = request.POST.get('numero_telefonico')

        tienda.save()

        return redirect('panel_admin')

    return render(request, 'editar_tienda.html', {
        'tienda': tienda
    })