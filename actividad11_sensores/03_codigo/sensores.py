class Tecnico:
    """Representa al técnico responsable de atender sensores."""

    def __init__(self, identificador, nombre):
        self.identificador = identificador
        self.nombre = nombre

    def resumen(self):
        return f"Técnico {self.identificador}: {self.nombre}"


class Sensor:
    """Modelo base de un sensor del sistema."""

    ESTADOS_VALIDOS = ("Activo", "Inactivo")
    ESTADOS_ATENCION_VALIDOS = ("Pendiente", "Atendido")
    GRAVEDADES_VALIDAS = ("Critica", "Alta", "Media", "Baja")

    def __init__(
        self, identificador, nombre, estado="Activo", tecnico=None,
        gravedad="Media", estado_atencion="Pendiente"
    ):
        self.identificador = identificador
        self.nombre = nombre
        self._estado = "Activo"
        self.estado = estado
        self.tecnico = None
        self.asignar_tecnico(tecnico)
        self._gravedad = None
        self.gravedad = gravedad
        self._estado_atencion = None
        self.estado_atencion = estado_atencion

    @property
    def estado(self):
        return self._estado

    @estado.setter
    def estado(self, valor):
        if valor not in self.ESTADOS_VALIDOS:
            raise ValueError("El estado debe ser Activo o Inactivo.")
        self._estado = valor

    @property
    def gravedad(self):
        return self._gravedad

    @gravedad.setter
    def gravedad(self, valor):
        if valor not in self.GRAVEDADES_VALIDAS:
            raise ValueError("La gravedad debe ser Critica, Alta, Media o Baja.")
        self._gravedad = valor

    @property
    def estado_atencion(self):
        return self._estado_atencion

    @estado_atencion.setter
    def estado_atencion(self, valor):
        if valor not in self.ESTADOS_ATENCION_VALIDOS:
            raise ValueError("El estado de atención debe ser Pendiente o Atendido.")
        self._estado_atencion = valor

    def asignar_tecnico(self, tecnico=None):
        if tecnico is not None and not isinstance(tecnico, Tecnico):
            raise TypeError("El técnico debe ser un objeto Tecnico.")
        self.tecnico = tecnico

    def resumen(self):
        nombre = self.tecnico.nombre if self.tecnico else "Sin asignar"
        return (
            f"Sensor {self.identificador} | {self.nombre} | "
            f"Estado: {self.estado} | Atención: {self.estado_atencion} | "
            f"Gravedad: {self.gravedad} | Técnico: {nombre}"
        )


class SensorRed(Sensor):
    """Sensor especializado en supervisión de red."""

    def __init__(
        self, identificador, nombre, direccion_ip, estado="Activo",
        tecnico=None, gravedad="Media", estado_atencion="Pendiente"
    ):
        super().__init__(
            identificador, nombre, estado, tecnico, gravedad, estado_atencion
        )
        self.direccion_ip = direccion_ip

    def resumen(self):
        tecnico = self.tecnico.nombre if self.tecnico else "Sin asignar"
        return (
            f"Sensor de red {self.identificador} | {self.nombre} | "
            f"IP: {self.direccion_ip} | Estado: {self.estado} | "
            f"Atención: {self.estado_atencion} | Gravedad: {self.gravedad} | "
            f"Técnico: {tecnico}"
        )


class SensorFisico(Sensor):
    """Sensor especializado en supervisión física."""

    def __init__(
        self, identificador, nombre, ubicacion, estado="Activo",
        tecnico=None, gravedad="Media", estado_atencion="Pendiente"
    ):
        super().__init__(
            identificador, nombre, estado, tecnico, gravedad, estado_atencion
        )
        self.ubicacion = ubicacion

    def resumen(self):
        tecnico = self.tecnico.nombre if self.tecnico else "Sin asignar"
        return (
            f"Sensor físico {self.identificador} | {self.nombre} | "
            f"Ubicación: {self.ubicacion} | Estado: {self.estado} | "
            f"Atención: {self.estado_atencion} | Gravedad: {self.gravedad} | "
            f"Técnico: {tecnico}"
        )


class Formateador:
    """Genera reportes de sensores mediante polimorfismo."""

    def formatear(self, sensores):
        return "\n".join(
            ["=== REPORTE DE SENSORES ==="] + [sensor.resumen() for sensor in sensores]
        )


class CatalogoSensores:
    """Agrega sensores y ofrece consultas sin alterar la colección original."""

    PRIORIDAD = {"Critica": 0, "Alta": 1, "Media": 2, "Baja": 3}

    def __init__(self):
        self.sensores = []

    def buscar(self, identificador):
        return next(
            (sensor for sensor in self.sensores
             if sensor.identificador == identificador),
            None
        )

    def registrar(self, sensor):
        if not isinstance(sensor, Sensor):
            raise TypeError("Solo se pueden registrar sensores.")
        if self.buscar(sensor.identificador):
            raise ValueError("Identificador duplicado.")
        self.sensores.append(sensor)
        return True

    def quitar(self, identificador):
        sensor = self.buscar(identificador)
        if sensor is None:
            return False
        self.sensores.remove(sensor)
        return True

    def listar(self):
        return list(self.sensores)

    def pendientes_priorizados(self):
        """Devuelve sensores pendientes ordenados por gravedad, de forma estable."""
        pendientes = [
            sensor for sensor in self.sensores
            if sensor.estado_atencion == "Pendiente"
        ]
        return sorted(
            pendientes,
            key=lambda sensor: self.PRIORIDAD[sensor.gravedad]
        )

    def mostrar_reporte(self, formateador):
        return formateador.formatear(self.sensores)


def demostracion():
    tecnico = Tecnico(1, "María López")
    catalogo = CatalogoSensores()
    sensores = [
        SensorRed(101, "Sensor perimetral", "192.0.2.15",
                  tecnico=tecnico, gravedad="Media"),
        SensorFisico(102, "Sensor de temperatura", "Laboratorio A",
                     gravedad="Alta", estado_atencion="Atendido"),
        SensorRed(103, "Detector de tráfico", "192.0.2.16",
                  gravedad="Critica"),
        SensorFisico(104, "Control de acceso", "Entrada principal",
                     gravedad="Alta"),
        SensorRed(105, "Monitor de servidor", "192.0.2.17",
                  gravedad="Alta"),
        SensorFisico(106, "Detector ambiental", "Laboratorio B",
                     gravedad="Baja", estado_atencion="Atendido")
    ]
    for sensor in sensores:
        catalogo.registrar(sensor)

    print(catalogo.mostrar_reporte(Formateador()))
    print("\nPENDIENTES PRIORIZADOS")
    for sensor in catalogo.pendientes_priorizados():
        print(sensor.resumen())


if __name__ == "__main__":
    demostracion()
