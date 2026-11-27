"""Prueba de integracion 3 (Johao Dorado) - bottom-up: pago aprobado por la pasarela real

Componentes REALES : PaymentGateway + OrderService
Dependencias SUSTITUIDAS: FakeDb (base de datos) y la red HTTP (requests-mock)
"""

from app.order_service import OrderService
from app.payment_gateway import PaymentGateway
from tests.support.fake_db import FakeDb


def test_pago_aprobado_guarda_transaccion(requests_mock):
    # --- Preparacion: 9 tazas en stock, a 7.5 cada una; la pasarela responde 200 OK ---
    db = FakeDb(stock={"TAZA": 9}, prices={"TAZA": 7.5})
    requests_mock.post(
        "https://payments.example.com/api/v1/charges",
        status_code=200,
        json={"transaction_id": "tx_99"},
    )
    servicio = OrderService(db, PaymentGateway())

    # --- Ejecucion: se piden 2 tazas ---
    resultado = servicio.place_order("TAZA", 2, "tok_<tunombre>")

    # --- Comprobaciones ---
    # Se envio a la pasarela el total correcto (2 x 7.5 = 15.0, mas 16 % de IVA = 17.4)
    assert requests_mock.last_request.json() == {"card_token": "tok_<tunombre>", "amount": 17.4}
    # El pedido quedo confirmado
    assert resultado == {"order_id": "ORD-1", "total": 17.4, "status": "CONFIRMED"}
    # Se guardo el id de transaccion que devolvio la pasarela
    assert db.orders["ORD-1"]["transaction_id"] == "tx_99"
    # El stock bajo de 9 a 7
    assert db.get_stock("TAZA") == 7