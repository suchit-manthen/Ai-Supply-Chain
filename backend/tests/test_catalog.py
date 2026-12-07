import pytest

import catalog
from data import PRODUCTS, generate


def _use_temp_catalog(tmp_path, monkeypatch):
    monkeypatch.setattr(catalog, "CATALOG_PATH", str(tmp_path / "catalog.json"))


def test_add_product_extends_catalog_and_generator(tmp_path, monkeypatch):
    _use_temp_catalog(tmp_path, monkeypatch)

    product = catalog.add_product(dict(
        name="Test Juice", category="Beverages", price=3.5, cost=2.0,
        lead=4, stock=120, daily_demand=80, shelf=30,
    ))

    assert product["id"] == "test-juice"
    products = catalog.all_products()
    assert len(products) == len(PRODUCTS) + 1
    assert "test-juice" in {row["id"] for row in products}

    frame, _, _ = generate(42, products=products)
    assert set(frame["product"].unique()) == {row["id"] for row in products}


def test_remove_custom_product_only(tmp_path, monkeypatch):
    _use_temp_catalog(tmp_path, monkeypatch)
    catalog.add_product(dict(name="Removable", price=2.0, cost=1.0, lead=2, stock=10, daily_demand=20))

    assert catalog.remove_product("removable") is True
    assert len(catalog.all_products()) == len(PRODUCTS)

    with pytest.raises(ValueError):
        catalog.remove_product("milk")


def test_invalid_product_is_rejected(tmp_path, monkeypatch):
    _use_temp_catalog(tmp_path, monkeypatch)

    with pytest.raises(ValueError):
        catalog.add_product(dict(name=""))
    with pytest.raises(ValueError):
        catalog.add_product(dict(name="Bad price", price=-1))
    with pytest.raises(ValueError):
        catalog.add_product(dict(name="Bad lead", price=2, lead=0))
