# Raíz de composición: el único lugar que crea las clases concretas y las conecta.
from pathlib import Path

from sra.infraestructura.datos_ejemplo import cargar_si_vacio
from sra.infraestructura.notificadores import (AdaptadorCorreo, NotificadorConsola,
                                               ServicioCorreoExterno)
from sra.infraestructura.reloj import RelojSistema
from sra.infraestructura.reportes import ConstructorReporteArchivo, ConstructorReporteConsola
from sra.infraestructura.repositorios_json import (RepositorioEspaciosJson,
                                                   RepositorioReservasJson,
                                                   RepositorioUsuariosJson)
from sra.negocio.reglas import reglas_por_defecto
from sra.negocio.servicios import (ServicioAlertas, ServicioEspacios, ServicioReportes,
                                   ServicioReservas, ServicioUsuarios)
from sra.presentacion.menu import Menu

DATOS = Path(__file__).parent / "datos"


def main() -> None:
    reloj = RelojSistema()
    espacios = RepositorioEspaciosJson(DATOS / "espacios.json")
    usuarios = RepositorioUsuariosJson(DATOS / "usuarios.json")
    reservas = RepositorioReservasJson(DATOS / "reservas.json")
    cargar_si_vacio(espacios, usuarios, reservas, reloj.ahora().date())

    # Observer: se suscriben dos canales de alerta
    alertas = ServicioAlertas()
    alertas.suscribir(NotificadorConsola())
    alertas.suscribir(AdaptadorCorreo(ServicioCorreoExterno(DATOS / "correos_simulados.txt")))

    menu = Menu(
        ServicioEspacios(espacios, reservas),
        ServicioUsuarios(usuarios),
        ServicioReservas(reservas, espacios, usuarios, reglas_por_defecto(), alertas, reloj),
        ServicioReportes(reservas, espacios),
        crear_reporte_consola=ConstructorReporteConsola,
        crear_reporte_archivo=lambda: ConstructorReporteArchivo(DATOS / "reporte_uso.pdf.txt"),
    )
    menu.iniciar()


if __name__ == "__main__":
    main()
