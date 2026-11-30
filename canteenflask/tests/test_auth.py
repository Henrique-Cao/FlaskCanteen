import pytest


@pytest.mark.parametrize(
    "method,url,payload",
    [
        ("POST", "/api/categories", {"name": "Unauthorized Category"}),
        ("POST", "/api/menu", {"name": "Hacked Item", "price": 0.01}),
        ("PATCH", "/api/menu/1", {"price": 0.01}),
        ("DELETE", "/api/menu/1", None),
        ("PATCH", "/api/orders/1/status", {"status": "completed"}),
    ],
)
def test_management_endpoints_reject_unauthenticated_requests(client, method, url, payload):
    res = client.open(url, method=method, json=payload)
    assert res.status_code == 401
    assert res.get_json()["error"] == "Authentication required"