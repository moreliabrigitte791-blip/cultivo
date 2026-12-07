import uuid
from django.test import TransactionTestCase
from .models import Usuarios, Cultivos, RegistroRiego, Cosechas
from datetime import date, datetime
from decimal import Decimal
from django.db import connection, IntegrityError
from .models import *

class CultivoCompletoModelsTest(TransactionTestCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        prev_autocommit = connection.get_autocommit()
        connection.set_autocommit(True)
        try:
            with connection.cursor() as cursor:
                cursor.execute("""
                    CREATE TABLE IF NOT EXISTS usuarios(
                    id_usuarios INT AUTO_INCREMENT PRIMARY KEY,
                    username VARCHAR(50) NOT NULL UNIQUE,
                    email VARCHAR(100) NOT NULL UNIQUE,
                    password VARCHAR(128) NOT NULL,
                    rol VARCHAR(20) NULL,
                    fecha_registro DATETIME(6) NOT NULL
                    );
                """)
                cursor.execute("""
                    CREATE TABLE IF NOT EXISTS cultivos(
                    id_cultivos INT AUTO_INCREMENT PRIMARY KEY,
                    usuario_id INT NOT NULL,
                    nombre_tipo VARCHAR(100) NOT NULL,
                    ubicacion_torre VARCHAR(100) NOT NULL,
                    fecha_siembra DATE NOT NULL,
                    fecha_estimada_cosecha DATE NULL,
                    estado VARCHAR(50) NULL,
                    CONSTRAINT fk_cultivos_usuario
                    FOREIGN KEY (usuario_id) REFERENCES usuarios (id_usuarios)
                    );
                """)
                cursor.execute("""
                    CREATE TABLE IF NOT EXISTS registros_riego(
                    id_riego INT AUTO_INCREMENT PRIMARY KEY,
                    cultivos_id INT NOT NULL,
                    fecha_hora DATETIME(6) NOT NULL,
                    litros_agua DECIMAL(6,3) NOT NULL,
                    observaciones TEXT NULL,
                    CONSTRAINT fk_riego_cultivo
                    FOREIGN KEY (cultivos_id) REFERENCES cultivos (id_cultivos)
                    );
                """)
                cursor.execute("""
                    CREATE TABLE IF NOT EXISTS cosechas(
                    id_cosecha INT AUTO_INCREMENT PRIMARY KEY,
                    cultivo_id INT NOT NULL,
                    fecha_cosecha DATE NOT NULL,
                    peso_total_kg DECIMAL(6,2) NOT NULL,
                    calidad VARCHAR(50) NOT NULL,
                    observaciones TEXT NULL,
                    CONSTRAINT fk_cosecha_cultivo
                    FOREIGN KEY (cultivo_id) REFERENCES cultivos (id_cultivos)
                    );
                """)
        finally:
            connection.set_autocommit(prev_autocommit)

    def setUp(self):
        sufijo = uuid.uuid4().hex[:8]
        self.username_esperado = f"yawi1429_{sufijo}"

        self.usuario = Usuarios.objects.create(
            username=self.username_esperado,
            email=f"x_{sufijo}yawo@er.com",
            password="1152",
            rol="productor"
        )
        self.cultivo = Cultivos.objects.create(
            usuario=self.usuario,
            nombre_tipo="Uva",
            ubicacion_torre="Torre a- Nivel 3",
            fecha_siembra=date(2026, 11, 11),
            fecha_estimada_cosecha=date(2026, 11, 20),
            estado="Activo"
        )

    def test_creacion_usuario(self):
        self.assertEqual(self.usuario.username, self.username_esperado)
        self.assertIsNotNone(self.usuario.id_usuarios)

    def test_creacion_cultivo(self):
        self.assertEqual(self.cultivo.usuario, self.usuario)
        self.assertEqual(self.cultivo.estado, "Activo")
        self.assertIsNotNone(self.cultivo.id_cultivos)

    def test_creacion_riego(self):
        self.riego = RegistrosRiego.objects.create(
            cultivos=self.cultivo,
            fecha_hora=datetime(2026, 10, 15, 10, 0, 0),
            litros_agua=Decimal("12.000"),
            observaciones="nada"
        )
        self.assertEqual(self.riego.cultivos, self.cultivo)
        self.assertEqual(self.riego.litros_agua, Decimal("12.000"))
        self.assertIsNotNone(self.riego.id_riego)

    def test_creacion_cosecha(self):
        self.cosecha = Cosechas.objects.create(
            cultivo=self.cultivo,
            fecha_cosecha=date(2026, 10, 28),
            peso_total_kg=Decimal("12.00"),
            calidad="Exelente",
            observaciones=" "
        )
        self.assertEqual(self.cosecha.cultivo, self.cultivo)
        self.assertEqual(self.cosecha.peso_total_kg, Decimal("12.00"))
        self.assertEqual(self.cosecha.calidad, "Exelente")
        self.assertIsNotNone(self.cosecha.id_cosecha)

    def test_error_username_duplicado(self):
        with self.assertRaises(IntegrityError):
            Usuarios.objects.create(
                username=self.usuario.username,
                email=f"otro_{uuid.uuid4().hex[:6]}@gmail.com",
                password="otro_password",
                rol="Empleado",
            )