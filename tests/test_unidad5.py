"""Pruebas de la Unidad 5: división euclidiana y sesgo modular (Proposición 3).

Mientras las funciones no estén implementadas, estas pruebas aparecen como
"skipped" (omitidas) para no ocultar que el trabajo está pendiente.
"""

import unittest
from unittest.mock import patch

from src import nucleo


class PruebasUnidad5(unittest.TestCase):

    def llamar(self, funcion, *argumentos):
        """Ejecuta la función o marca la prueba como pendiente."""
        try:
            return funcion(*argumentos)
        except NotImplementedError:
            self.skipTest("Unidad 5 pendiente de implementar por el equipo")

    def test_01_ejemplo_256_y_94(self):
        # 256 = 2 * 94 + 68
        self.assertEqual(self.llamar(nucleo.division_euclidiana, 256, 94), (2, 68))

    def test_proposicion_3_preimagenes_contra_enumeracion(self):
        # El teorema (c+1 si j<r, c si j>=r) debe coincidir con contar uno por uno.
        for t in range(1, 257):
            esperado = []
            for j in range(t):
                esperado.append(0)
            for b in range(256):
                esperado[b % t] += 1
            self.assertEqual(self.llamar(nucleo.contar_preimagenes, 256, t), esperado)

    def test_proposicion_3_caso_94(self):
        lista = self.llamar(nucleo.contar_preimagenes, 256, 94)
        con_tres = 0
        con_dos = 0
        for cantidad in lista:
            if cantidad == 3:
                con_tres += 1
            elif cantidad == 2:
                con_dos += 1
        self.assertEqual(con_tres, 68)
        self.assertEqual(con_dos, 26)
        self.assertEqual(sum(lista), 256)

    def test_proposicion_3_rechazo_deja_preimagenes_iguales(self):
        # Corolario 2: aceptando solo b < limite, cada residuo tiene c preimágenes.
        for t in [2, 3, 10, 26, 62, 94, 100, 255, 256]:
            limite = self.llamar(nucleo.limite_rechazo, 256, t)
            conteo = []
            for j in range(t):
                conteo.append(0)
            for b in range(limite):
                conteo[b % t] += 1
            c = 256 // t
            for cantidad in conteo:
                self.assertEqual(cantidad, c)

    def test_limites_del_fundamento(self):
        self.assertEqual(self.llamar(nucleo.limite_rechazo, 256, 94), 188)
        self.assertEqual(self.llamar(nucleo.limite_rechazo, 256, 62), 248)
        self.assertEqual(self.llamar(nucleo.limite_rechazo, 256, 26), 234)
        self.assertEqual(188 / 256, 0.734375)

    def test_corolario_1_uniforme_si_t_divide_a_m(self):
        for t in [1, 2, 4, 8, 16, 32, 64, 128, 256]:
            lista = self.llamar(nucleo.contar_preimagenes, 256, t)
            self.assertEqual(min(lista), max(lista))
        for t in [3, 10, 94]:
            lista = self.llamar(nucleo.contar_preimagenes, 256, t)
            self.assertNotEqual(min(lista), max(lista))

    def test_bytes_necesarios(self):
        casos = [(2, 1), (94, 1), (256, 1), (257, 2), (65536, 2), (65537, 3)]
        for t, esperado in casos:
            self.assertEqual(self.llamar(nucleo.bytes_necesarios, t), esperado)

    def test_indice_uniforme_rechaza_valores_altos(self):
        # 200 >= 188 se rechaza; luego 5 se acepta y 5 mod 94 = 5.
        respuestas = [bytes([200]), bytes([5])]
        with patch("src.nucleo.secrets.token_bytes", side_effect=respuestas):
            self.assertEqual(self.llamar(nucleo.indice_uniforme, 94), 5)

    def test_indice_uniforme_limite_exacto(self):
        # 188 es el primer valor rechazado; 187 es el último aceptado (187 mod 94 = 93).
        respuestas = [bytes([188]), bytes([187])]
        with patch("src.nucleo.secrets.token_bytes", side_effect=respuestas):
            self.assertEqual(self.llamar(nucleo.indice_uniforme, 94), 93)

    def test_indice_uniforme_en_rango(self):
        for t in [1, 2, 94, 300]:
            for repeticion in range(200):
                indice = self.llamar(nucleo.indice_uniforme, t)
                self.assertTrue(0 <= indice < t)

    def test_entradas_invalidas(self):
        for m, t in [(0, 5), (256, 0), (-1, 3), (256, -4), (256.0, 94), (256, "94")]:
            with self.assertRaises(ValueError):
                self.llamar(nucleo.division_euclidiana, m, t)
        with self.assertRaises(ValueError):
            self.llamar(nucleo.bytes_necesarios, 0)

    def test_resumen_para_visualizacion(self):
        resumen = self.llamar(nucleo.analizar_sesgo_modular, 94)
        self.assertEqual(resumen["cociente"], 2)
        self.assertEqual(resumen["residuo"], 68)
        self.assertEqual(resumen["limite"], 188)
        self.assertEqual(resumen["valores_rechazados"], 68)
        self.assertEqual(resumen["residuos_con_c_mas_1"], 68)
        self.assertEqual(resumen["probabilidad_aceptacion"], 0.734375)
        self.assertEqual(resumen["preimagenes_con_rechazo"], [2] * 94)


if __name__ == "__main__":
    unittest.main()
