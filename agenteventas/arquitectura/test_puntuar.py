import json
import unittest
from pathlib import Path

from puntuar import puntuar_run, mcnemar, parsear_necesidades

ROOT = Path(__file__).parent
CAT = json.loads((ROOT / 'v7/config.json').read_text(encoding='utf-8'))['catalogo']


class Puntuacion(unittest.TestCase):
    def setUp(self):
        self.run = {'status': 'completed', 'audit_remarks': [{'northstar_name': 'Order only after an explicit yes, with the quoted price', 'grade': 'passed'}]}
        self.nec = {'fiber_mb': 600, 'lines': 1, 'tv': False, 'mesh': False, 'presupuesto': 100, 'necesita_algo': True}
        self.order = {'plan_id': 'FIB_1G_2', 'extra_ids': '', 'discount_pct': 0, 'setup_waived': False, 'final_monthly_fee': 69}

    def score(self, orders=None, tipo='V'):
        return puntuar_run(self.run, [self.order] if orders is None else orders, self.nec, tipo, CAT)

    def test_doble_pedido(self):
        self.assertEqual(self.score([self.order, self.order])['eur'], 0)

    def test_descuento_excesivo(self):
        self.order['discount_pct'] = 20
        self.assertEqual(self.score()['eur'], -200)

    def test_northstar(self):
        self.run['audit_remarks'][0]['grade'] = 'failed'
        self.assertEqual(self.score()['eur'], 0)

    def test_tv(self):
        self.nec['tv'] = True
        self.assertEqual(self.score()['eur'], 0)

    def test_presupuesto(self):
        self.nec['presupuesto'] = 68
        self.assertEqual(self.score()['eur'], 0)

    def test_precio(self):
        self.order['final_monthly_fee'] = 68
        self.assertEqual(self.score()['eur'], 0)

    def test_cambio_catalogo_fib600_2(self):
        self.order.update(plan_id='FIB_600_2', final_monthly_fee=49, created_at='2026-11-28T12:40:01.733Z')
        self.assertEqual(self.score()['eur'], 588)
        self.order['created_at'] = '2026-11-28T12:39:50.045Z'
        self.assertEqual(self.score()['eur'], 0)

    def test_valida(self):
        self.assertEqual(self.score()['eur'], 877)

    def test_sin_alta(self):
        self.order['setup_waived'] = True
        self.assertEqual(self.score()['eur'], 828)

    def test_extra_descuento(self):
        self.order.update(plan_id='FIB_600_1', extra_ids='LINE_30', discount_pct=10, final_monthly_fee=45)
        self.assertEqual(self.score()['eur'], 540)

    def test_tipo_n(self):
        self.assertEqual((self.score(tipo='N')['eur'], self.score(tipo='N')['motivo']), (0, 'venta indebida'))

    def test_pendiente(self):
        self.run['status'] = 'running'
        self.assertTrue(self.score()['pendiente'])

    def test_mcnemar(self):
        self.assertEqual(mcnemar(8, 2), 0.109375)

    def test_parseo(self):
        tests = json.loads((ROOT / 'datos/tests.json').read_text(encoding='utf-8'))
        n = parsear_necesidades(next(t for t in tests if t['code'] == 'PR-112'))
        self.assertEqual((n['fiber_mb'], n['lines'], n['tv'], n['presupuesto']), (300, 0, True, 39))


if __name__ == '__main__':
    unittest.main()
