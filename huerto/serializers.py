from rest_framework import serializers
from.models import *
from django.contrib.auth.hashers import make_password

class UsuariosSerializer(serializers.ModelSerializer):
    class Meta:
        model= Usuarios
        fields=["id_usuario","username","email", "password", "rol", "fecha_registro"]
        extra_kwargs={"password": {"write_only": True}}

    def create(self, validated_data):
        validated_data["password"]= make_password(validated_data["password"])
        return super().create(validated_data)

class RegistrosRiegoSerializer(serializers.ModelSerializer):
    class Meta:
        model= RegistrosRiego
        fields= "__all__"

class CultivoSerializer(serializers.ModelSerializer):
    registroriego_set= RegistrosRiegoSerializer(many=True,read_only=True)
    class Meta:
        model= Cultivos
        fields= "__all__"     

class CosechasSerializer(serializers.ModelSerializer):
    class Meta:
        model=Cosechas
        fields= '__all__'

class GastoSerializer(serializers.ModelSerializer):
    class Meta:
        model = Gasto
        fields = '__all__'