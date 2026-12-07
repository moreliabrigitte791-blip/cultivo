from rest_framework import viewsets, status, generics
from rest_framework.views import APIView
from rest_framework.response import Response 
from rest_framework.permissions import IsAuthenticated
from rest_framework.exceptions import ValidationError
from django.contrib.auth.hashers import check_password
from.models import*
from.serializers import*
import io
from decimal import Decimal
from django.db.models import Sum
from django.db.models.functions import Coalesce
from django.http import FileResponse
from rest_framework.permissions import AllowAny
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors 

class RegistroUsuarioView(generics.CreateAPIView):
    queryset= Usuarios.objects.all()
    serializer_class = UsuariosSerializer

class LoginUsuarioView(APIView):
    def post(self ,request):
        username = request.data.get("username")
        password = request.data.get("password")
        try:
            user= Usuarios .objects.get(username = username )
            if check_password(password, user.password):
                serializer = UsuariosSerializer(user)
                return Response({ "message": "Inicio de sesion exitoso","user": serializer.data},status=status.HTTP_200_OK)
            else:
                return Response({"error":"Contraseña incorrecta"}, status=status.HTTP_400_BAD_REQUEST)
        except Usuarios.DoesNotExist:
            return Response({"error": "El usuario no existe"} , status = status.HTTP_404_NOT_FOUND)
class CultivoViewSet(viewsets.ModelViewSet):
    queryset = Cultivos.objects.all()
    serializer_class= CultivoSerializer

class RegistrosRiegoViewSet(viewsets.ModelViewSet):
    queryset = RegistrosRiego.objects.all()
    serializer_class = RegistrosRiegoSerializer

    def create(self, request):
        id_cultivo = request.data.get("cultivos")
        cultivo = Cultivos.objects.get(id_cultivos=id_cultivo)

        if cultivo.estado == "En Crecimiento" or cultivo.estado == "Listo para Cosecha":
            return super().create(request)
        else:
            return Response(
                {"error": "No se puede regar este cultivo por su estado actual."},status=status.HTTP_400_BAD_REQUEST)

    def destroy(self, request, pk=None):
        return Response(
            {"error": "Consola protegida, no puedes borrar nada"}, status=status.HTTP_400_BAD_REQUEST)

    def update(self, request, pk=None):
        return Response(
            {"error": "Consola protegida, no puedes modificar nada"}, status=status.HTTP_400_BAD_REQUEST)

    def partial_update(self, request, pk=None):
        return Response(
            {"error": "Consola protegida, no puedes modificar nada"}, status=status.HTTP_400_BAD_REQUEST)

class CosechasViewSet(viewsets.ModelViewSet):
    queryset = Cosechas.objects.all().order_by('-fecha_cosecha')
    serializer_class = CosechasSerializer

    def create(self, request):
        id_cultivo = request.data.get("cultivo")

        try:
            cultivo = Cultivos.objects.get(id_cultivos=id_cultivo)

            if cultivo.estado == "En Crecimiento" or cultivo.estado == "Listo para Cosecha":
                serializer = CosechasSerializer(data=request.data)
                if serializer.is_valid():
                    serializer.save()

                    return Response({"message": "Cosecha registrada correctamente"})

            else:
                return Response(
                    {"error": "No se puede cosechar este cultivo."}, status=status.HTTP_400_BAD_REQUEST)

        except Cultivos.DoesNotExist:
            return Response(
                {"error": "No se encontró el cultivo."}, status=status.HTTP_400_BAD_REQUEST)

    def destroy(self, request, pk=None):
        return Response(
            {"error": "Consola protegida, no puedes borrar nada"}, status=status.HTTP_400_BAD_REQUEST)

    def update(self, request, pk=None):
        return Response(
            {"error": "Consola protegida, no puedes modificar nada"}, status=status.HTTP_400_BAD_REQUEST)

    def partial_update(self, request, pk=None):
        return Response(
            {"error": "Consola protegida, no puedes modificar nada"}, status=status.HTTP_400_BAD_REQUEST)

class GastoViewSet(viewsets.ModelViewSet):
    queryset = Gasto.objects.all()
    serializer_class = GastoSerializer
    #permission_classes = [IsAuthenticated]

    def perform_create(self, serializer):
        cultivo_obj = serializer.validated_data.get('cultivo')
        if cultivo_obj.estado in ['Cosechado', 'Cancelado']:
            raise ValidationError({
                "cultivo": [f"Accion no permitida: El cultivo en la torre '{cultivo_obj.ubicacion_torre}' se encuentra '{cultivo_obj.estado}' y no puede recibir nuevos gastos"]
            })
        serializer.save()

    def perform_update(self,serializer):
        cultivo_obj = serializer.validated_data.get('cultivo')
        if cultivo_obj:
            if cultivo_obj.estado in ['Cosechado', 'Cancelado']:
                raise ValidationError({
                    "cultivo": [f"No se puede modificar gastos de un cultivo con estado '{cultivo_obj.estado}'."]
                })
        serializer.save()
    def perform_destroy(self, instance):
        if instance.cultivo and instance.cultivo.estado == 'Cosechado':
            raise ValidationError("Accion bloqueada: No se puede eliminar registros de gastos de torre que ya han sido cosechadas.")
        instance.delete()

def construir_resumen_cultivos(params):
    cultivo_id = params.get("cultivo")
    estado = params.get("estado")
    fecha_inicio = params.get("fecha_inicio")
    fecha_fin = params.get("fecha_fin")

    cultivos_qs = Cultivos.objects.all().order_by("-id_cultivos")

    if cultivo_id:
        cultivos_qs = cultivos_qs.filter(id_cultivos=cultivo_id)
    if estado:
        cultivos_qs = cultivos_qs.filter(estado=estado)

    filas = []
    totales = {
        "litros_agua" : Decimal("0.00"),
        "gastos": Decimal("0.00"),
        "produccion_kg": Decimal("0.00"),
    }    
    for c in cultivos_qs:
        riegos_qs = RegistrosRiego.objects.filter(cultivos=c)
        gastos_qs = Gasto.objects.filter(cultivo=c)
        cosechas_qs = Cosechas.objects.filter(cultivo=c)

        if fecha_inicio:
            riegos_qs = riegos_qs.filter(fecha_hora__date__gte=fecha_inicio)
            gastos_qs = gastos_qs.filter(fecha_gasto__gte=fecha_inicio)
            cosechas_qs = cosechas_qs.filter(fecha_cosecha__gte=fecha_inicio)

        if fecha_fin:
            riegos_qs = riegos_qs.filter(fecha_hora__date__lte=fecha_fin)
            gastos_qs = gastos_qs.filter(fecha_gasto__lte=fecha_fin)
            cosechas_qs = cosechas_qs.filter(fecha_cosecha__lte=fecha_fin)

        litros = riegos_qs.aggregate(
            total=Coalesce(Sum("litros_agua"), Decimal("0.00"))
        )["total"]
        gasto_total= gastos_qs.aggregate(
            total=Coalesce(Sum("monto"), Decimal("0.00"))
        )["total"]
        kilos = cosechas_qs.aggregate(
            total=Coalesce(Sum("peso_total_kg"), Decimal("0.00"))
        )["total"]

        costo_por_kg = (gasto_total / kilos).quantize(Decimal("0.01")) if kilos > 0 else None

        filas.append({
            "id_cultivos": c.id_cultivos,
            "nombre_tipo": c.nombre_tipo,
            "ubicacion_torre": c.ubicacion_torre,
            "estado": c.estado or "Sin estado",
            "fecha_siembra": str(c.fecha_siembra),
            "litros_agua": float(litros),
            "gastos": float(gasto_total),
            "produccion_kg": float(kilos),
            "costo_por_kg": float(costo_por_kg) if costo_por_kg is not None else None,
        })

        totales["litros_agua"]+= litros
        totales["gastos"]+= gasto_total
        totales["produccion_kg"]+= kilos

    return{
        "resumen": filas,
        "totales": {
        "litros_agua": float(totales["litros_agua"]),
        "gastos": float(totales["gastos"]),
        "produccion_kg": float(totales["produccion_kg"]),
        },
    }

class ResumenCultivosAPIView(APIView):
    permission_classes = [AllowAny]

    def get(self, request):
        data = construir_resumen_cultivos(request.GET)
        return Response(data, status=status.HTTP_200_OK)

class ReporteResumenPDFAPIView(APIView):
    permission_classes =[AllowAny]

    def get(self,request):
        data= construir_resumen_cultivos(request.GET)
        filas= data["resumen"]
        totales=data["totales"]

        buffer = io.BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize= letter)
        elementos = []

        styles = getSampleStyleSheet()
        titulo = ParagraphStyle(
            "TituloReporte",
            parent= styles["Heading1"],
            fontSize=16,
            textColor=colors.HexColor("#198754"),
            spaceAfter=6,
        )

        elementos.append(Paragraph("Reporte Integral de Cultivos (Riego, Gastos y Producción)", titulo))
        elementos.append(
            Paragraph(
                f"Filtros - Torre/Cultivo: {request.GET.get('cultivo') or 'Todos'} |"
                f"Estado: {request.GET.get('fecha_inicio') or 'Inicio'} a {request.GET.get('fecha_fin') or 'Hoy'}",
                styles["Normal"],
            )
        )
        elementos.append(Spacer(1,12))

        encabezados = ["Cultivo / Torre", "Estado", "Riego (L)", "Gastos ($)", "Cosecha (Kg)", "$ / Kg"]
        tabla_datos = [encabezados]

        for f in filas:
            costo_kg_txt = f"${f['costo_por_kg']:.2f}" if f["costo_por_kg"] is not None else "---"
            tabla_datos.append([
                f"{f['nombre_tipo']} ({f['ubicacion_torre']})",
                f["estado"],
                f"{f['litros_agua']:.2f} L",
                f"${f['gastos']:.2f}",
                f"{f['produccion_kg']:.2f} Kg",
                costo_kg_txt,
            ])
        tabla_datos.append([
                "TOTALES",
                "",
                f"{totales['litros_agua']:.2f} L",
                f"${totales['gastos']:.2f}",
                f"{totales['produccion_kg']:.2f} Kg",
                "",
            ])
        Tabla=Table(tabla_datos,colWidths=[155,75,70,75,75,60])
        Tabla.setStyle(TableStyle([
            ("BACKGROUND", (0,0), (-1,0), colors.HexColor("#198754")),
            ("TEXTCOLOR", (0,0),(-1,0), colors.whitesmoke),
            ("FONTNAME",(0,0), (-1,0), "Helvetica-Bold"),
            ("FONTSIZE",(0,0),(-1,-1), 8.5),
            ("ALIGN", (2,1),(-1,-1), "RIGHT"),
            ("ALIGN",(1,1), (1,-1), "CENTER"),
            ("GRID", (0,0),(-1,-1), 0.5,colors.gray),
            ("BACKGROUND",(0,-1), (-1,-1),colors.HexColor("#e9ecef")),
            ("FONTNAME", (0,-1),(-1,-1), "Helvetica-Bold"),
        ]))
        elementos.append(Tabla)
        doc.build(elementos)

        buffer.seek(0)
        return FileResponse(buffer, as_attachment=True, filename="reporte_resumen_cultivos.pdf")