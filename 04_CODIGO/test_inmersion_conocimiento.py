"""La guía de la inmersión conserva el miércoles y publica fichas trazables."""
import json
import pathlib
import unittest

RAIZ = pathlib.Path(__file__).resolve().parents[1]
GUIA = (RAIZ / "gatech" / "EDEV-8003P" / "guia.html").read_text(encoding="utf-8")
DATOS = json.loads((RAIZ / "gatech" / "EDEV-8003P" / "conocimiento.json").read_text(encoding="utf-8"))
DATOS = DATOS if "registros" in DATOS else {"registros": DATOS}
TIPOS = {"hecho", "inferencia", "hipotesis", "oportunidad", "propuesta", "pendiente"}


class Conocimiento(unittest.TestCase):
    def test_el_miercoles_sigue(self):
        self.assertIn('id="miercoles"', GUIA)
        self.assertIn("08:30", GUIA)
        self.assertIn("descubrimiento de clientes del martes", GUIA)

    def test_ids_y_tipos(self):
        ids = [r["id"] for r in DATOS["registros"]]
        self.assertEqual(len(ids), len(set(ids)))
        for r in DATOS["registros"]:
            self.assertIn(r["tipo"], TIPOS)
            self.assertTrue(r["fuente"])
            self.assertIn(r["id"], GUIA)
            for destino in r.get("relaciones") or []:
                self.assertIn(destino, ids)

    def test_cifras_y_registros_nuevos(self):
        self.assertIn("99,5 %", GUIA)
        self.assertIn("12 inodoros", GUIA)
        self.assertIn("crs-codex", GUIA)
        self.assertIn("Descargar Markdown", GUIA)
        self.assertIn("tres de cuatro escenarios", GUIA)
        self.assertNotIn("TRL", GUIA)
        self.assertIn("no es un nivel numerado", GUIA.lower())
        self.assertIn(DATOS["regla_prioridad"], GUIA)
        por_id = {r["id"]: r for r in DATOS["registros"]}
        self.assertEqual(por_id["KB-TR-03"]["prioridad_regla"], "primera")
        self.assertEqual(por_id["KB-TR-01"]["prioridad_regla"], "segunda")
        self.assertEqual(por_id["KB-KEN-M"]["tipo"], "hecho")

    def test_el_json_embebido_es_el_mismo(self):
        i = GUIA.index('<script type="application/json" id="conocimiento-data">')
        j = GUIA.index("</script>", i)
        embebido = json.loads(GUIA[i + len('<script type="application/json" id="conocimiento-data">') : j])
        self.assertEqual(embebido, DATOS)

    def test_no_promete_lo_que_no_esta_medido(self):
        self.assertIn("no como resultado", GUIA)
        self.assertIn("no promete longevidad", GUIA.lower())
        self.assertNotIn("15 minutos está demostrado", GUIA)


if __name__ == "__main__":
    unittest.main()
