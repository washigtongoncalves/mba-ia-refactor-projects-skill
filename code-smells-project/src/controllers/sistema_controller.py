class SistemaController:
    def __init__(self, sistema):
        self.sistema = sistema

    def verificar_saude(self):
        return self.sistema.contar_registros()
