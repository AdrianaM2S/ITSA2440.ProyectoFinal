# Reloj real del sistema
from datetime import datetime

from sra.negocio.interfaces import IReloj


class RelojSistema(IReloj):
    def ahora(self) -> datetime:
        return datetime.now()
