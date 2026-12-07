from django.db import models


class Cultivos(models.Model):
    id_cultivos = models.AutoField(primary_key=True)
    usuario = models.ForeignKey('Usuarios', models.DO_NOTHING)
    nombre_tipo = models.CharField(max_length=100)
    ubicacion_torre = models.CharField(max_length=100)
    fecha_siembra = models.DateField()
    fecha_estimada_cosecha = models.DateField(blank=True, null=True)
    estado = models.CharField(max_length=30, blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'cultivos'


class RegistrosRiego(models.Model):
    id_riego = models.AutoField(primary_key=True)
    cultivos = models.ForeignKey(Cultivos, models.DO_NOTHING)
    fecha_hora = models.DateTimeField()
    litros_agua = models.DecimalField(max_digits=6, decimal_places=3)
    observaciones = models.TextField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'registros_riego'


class Usuarios(models.Model):
    id_usuario = models.AutoField(primary_key=True)
    username = models.CharField(unique=True, max_length=50)
    email = models.CharField(unique=True, max_length=100)
    password = models.CharField(max_length=128)
    rol = models.CharField(max_length=20, blank=True, null=True)
    fecha_registro = models.DateTimeField(auto_now_add=True)

    class Meta:
        managed = False
        db_table = 'usuario'

class Cosechas(models.Model):
    id_cosecha=models.AutoField(primary_key=True)
    cultivo=models.ForeignKey('Cultivos', on_delete=models.CASCADE, db_column='cultivo_id')
    fecha_cosecha=models.DateField()
    peso_total_kg=models.DecimalField(max_digits=6, decimal_places=2)
    calidad=models.CharField(max_length=50)
    observaciones=models.TextField(blank=True, null=True)

    class Meta:
        managed=False
        db_table='cosechas'

class Gasto(models.Model):
    id_gasto = models.AutoField(primary_key=True)
    cultivo = models.ForeignKey(Cultivos, on_delete=models.CASCADE, db_column='cultivo')
    fecha_gasto= models.DateField(max_length=100)
    categoria = models.CharField(max_length=100)
    monto = models.DecimalField(max_digits=10, decimal_places=2)
    observaciones = models.TextField(blank=True, null=True)

    class Meta:
        managed=False
        db_table='gastos'