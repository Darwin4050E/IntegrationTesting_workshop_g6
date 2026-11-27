"""Prueba de integracion 2 (Carla Gutierrez) - top-down: pago rechazado

Componentes REALES : cli.run_order + OrderService
Dependencias SUSTITUIDAS: FakeDb (base de datos) y PaymentGateway (mock que rechaza el pago)
"""

from app.cli import run_order
from app.order_service import OrderService
from app.payment_gateway import PaymentGateway
from tests.support.fake_db import FakeDb


def test_pago_rechazado_no_guarda_pedido(mocker):
    # --- Preparacion: 9 tazas en stock, a 7.5 cada una; la pasarela rechaza el pago ---
    db = FakeDb(stock={"TAZA": 9}, prices={"TAZA": 7.5})
    pasarela = mocker.Mock(spec=PaymentGateway)
    pasarela.charge.return_value = {"approved": False, "reason": "insufficient_funds"}
    servicio = OrderService(db, pasarela)

    # --- Ejecucion: se piden 2 tazas por la CLI ---
    mensaje = run_order(servicio, "TAZA", 2, "tok_carla")

    # Se intento cobrar el total correcto (2 x 7.5 = 15.0, mas 16 % de IVA = 17.4)
    pasarela.charge.assert_called_once_with("tok_carla", 17.4)
    # La CLI informa el rechazo del pago
    assert mensaje.startswith("ERROR: pago rechazado")
    # No se guardo ningun pedido
    assert db.orders == {}
    # El stock sigue igual
    assert db.get_stock("TAZA") == 9
