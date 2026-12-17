import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "03_codigo"))

from sensores import (
    CatalogoSensores, Sensor, SensorRed, SensorFisico,
    Tecnico, Formateador
)


class PruebasSensoresPriorizados(unittest.TestCase):
    def crear_catalogo_base(self):
        catalogo = CatalogoSensores()
        catalogo.registrar(Sensor(101, "Media", gravedad="Media"))
        catalogo.registrar(Sensor(102, "Alta cerrada", gravedad="Alta",
                                  estado_atencion="Atendido"))
        catalogo.registrar(Sensor(103, "Critica", gravedad="Critica"))
        catalogo.registrar(Sensor(104, "Alta uno", gravedad="Alta"))
        catalogo.registrar(Sensor(105, "Alta dos", gravedad="Alta"))
        catalogo.registrar(Sensor(106, "Baja atendida", gravedad="Baja",
                                  estado_atencion="Atendido"))
        return catalogo

    def test_T1_orden_de_prioridad(self):
        catalogo = self.crear_catalogo_base()
        resultado = catalogo.pendientes_priorizados()
        self.assertEqual(
            [sensor.identificador for sensor in resultado],
            [103, 104, 105, 101]
        )

    def test_T2_exclusion_de_atendidos(self):
        catalogo = self.crear_catalogo_base()
        resultado = catalogo.pendientes_priorizados()
        self.assertNotIn(102, [sensor.identificador for sensor in resultado])
        self.assertNotIn(106, [sensor.identificador for sensor in resultado])

    def test_T3_catalogo_vacio(self):
        self.assertEqual(CatalogoSensores().pendientes_priorizados(), [])

    def test_T4_empate_estable(self):
        catalogo = CatalogoSensores()
        catalogo.registrar(Sensor(201, "Alta primero", gravedad="Alta"))
        catalogo.registrar(Sensor(202, "Alta segundo", gravedad="Alta"))
        resultado = catalogo.pendientes_priorizados()
        self.assertEqual([s.identificador for s in resultado], [201, 202])

    def test_T5_no_mutacion_de_coleccion(self):
        catalogo = self.crear_catalogo_base()
        original = catalogo.listar()
        orden_original = [id(sensor) for sensor in catalogo.sensores]
        resultado = catalogo.pendientes_priorizados()
        self.assertIsNot(resultado, catalogo.sensores)
        self.assertEqual([id(s) for s in catalogo.sensores], orden_original)
        self.assertEqual(catalogo.sensores, original)

    def test_T6_gravedad_invalida_al_crear(self):
        with self.assertRaises(ValueError):
            Sensor(301, "Sensor inválido", gravedad="Urgente")

    def test_estado_atencion_invalido(self):
        with self.assertRaises(ValueError):
            Sensor(302, "Sensor inválido", estado_atencion="En espera")

    def test_no_cambia_referencias_de_objetos(self):
        catalogo = self.crear_catalogo_base()
        original = catalogo.listar()
        resultado = catalogo.pendientes_priorizados()
        for sensor in resultado:
            self.assertTrue(any(sensor is existente for existente in original))

    def test_compatibilidad_con_subclases_y_polimorfismo(self):
        red = SensorRed(401, "Red", "192.0.2.20", gravedad="Critica")
        fisico = SensorFisico(402, "Físico", "Sala A", gravedad="Alta")
        self.assertIn("192.0.2.20", red.resumen())
        self.assertIn("Sala A", fisico.resumen())

    def test_funciones_previas_del_catalogo(self):
        catalogo = CatalogoSensores()
        tecnico = Tecnico(1, "María")
        sensor = Sensor(501, "Prueba", tecnico=tecnico)
        self.assertTrue(catalogo.registrar(sensor))
        self.assertIs(catalogo.buscar(501), sensor)
        self.assertIn("Prueba", catalogo.mostrar_reporte(Formateador()))
        self.assertTrue(catalogo.quitar(501))
        self.assertIsNone(catalogo.buscar(501))


if __name__ == "__main__":
    unittest.main(verbosity=2)
