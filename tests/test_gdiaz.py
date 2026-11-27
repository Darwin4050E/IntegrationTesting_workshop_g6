"""Prueba de integracion 1 (Geovanny) - top-down: pedido exitoso

Componentes REALES : cli.run_order + OrderService
Dependencias SUSTITUIDAS: FakeDb (base de datos) y PaymentGateway (mock)
"""

from app.cli import run_order
from app.order_service import OrderService
from app.payment_gateway import PaymentGateway
from tests.support.fake_db import FakeDb


def test_pedido_exitoso_de_principio_a_fin(mocker):
    # --- Preparacion: 9 tazas en stock, a 7.5 cada una ---
    db = FakeDb(stock={"TAZA": 9}, prices={"TAZA": 7.5})
    pasarela = mocker.Mock(spec=PaymentGateway)
    pasarela.charge.return_value = {"approved": True, "transaction_id": "tx_1"}
    servicio = OrderService(db, pasarela)

    # --- Ejecucion: se piden 2 tazas por la CLI ---
    mensaje = run_order(servicio, "TAZA", 2, "tok_geovanny")

    # --- Comprobaciones ---
    # El mensaje confirma el pedido (2 x 7.5 = 15.0, mas 16 % de IVA = 17.4)
    assert mensaje == "OK: pedido ORD-1 confirmado, total=17.4"
    # El pedido quedo guardado
    assert "ORD-1" in db.orders
    # El stock bajo de 9 a 7
    assert db.get_stock("TAZA") == 7
