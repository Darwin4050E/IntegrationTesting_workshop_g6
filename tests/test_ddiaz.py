"""Prueba de integración 4 (Darwin Díaz) - bottom-up: pedido sin stock suficiente.

Componentes REALES : OrderService + FakeDb (capa de datos en memoria).
Dependencia SUSTITUIDA: PaymentGateway (mock, no debe llegar a usarse).
"""

import pytest

from app.order_service import OrderService, OutOfStockError
from app.payment_gateway import PaymentGateway
from tests.support.fake_db import FakeDb


def test_pedido_sin_stock_no_cobra_ni_guarda(mocker):
    # --- Preparación: 1 taza en stock, el cliente pedirá 5 ---
    db = FakeDb(stock={"TAZA": 1}, prices={"TAZA": 7.5})
    pasarela = mocker.Mock(spec=PaymentGateway)
    servicio = OrderService(db, pasarela)

    # --- Ejecución: pedir más unidades de las disponibles ---
    with pytest.raises(OutOfStockError) as error:
        servicio.place_order("TAZA", 5, "tok_darwin")

    # --- Comprobaciones ---
    # Se lanzó OutOfStockError con la cantidad pedida y la disponible.
    assert "solicitado=5, disponible=1" in str(error.value)
    # Nunca se intentó cobrar.
    pasarela.charge.assert_not_called()
    # No se guardó ningún pedido.
    assert db.orders == {}
    # El inventario quedó intacto.
    assert db.get_stock("TAZA") == 1
