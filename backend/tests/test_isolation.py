"""Two teams share one server. Nobody may read or change anything of a team they are not in."""
import pytest
import pytest_asyncio
from sqlalchemy import update

import app.database as database
from app.models.user import User


async def sign_up(client, email):
    r = await client.post("/api/v1/auth/signup", json={"email": email, "password": "password123", "name": email})
    return r.json()["user"]["id"], {"Authorization": f"Bearer {r.json()['access_token']}"}


@pytest_asyncio.fixture
async def team(client, llm):
    """A workspace of Asha with one processed document."""
    _, asha = await sign_up(client, "asha@example.com")
    ws = (await client.post("/api/v1/workspaces/", json={"name": "Ops"}, headers=asha)).json()["id"]
    up = await client.post(f"/api/v1/workspaces/{ws}/documents", files={"file": ("secret.txt", b"total 120")}, headers=asha)
    return {"url": f"/api/v1/workspaces/{ws}", "headers": asha, "doc": up.json()["id"]}


REQUESTS = [
    ("GET", ""), ("PUT", ""), ("DELETE", ""),
    ("GET", "/members"), ("POST", "/members"),
    ("GET", "/documents"), ("POST", "/documents"),
    ("GET", "/documents/{doc}"), ("DELETE", "/documents/{doc}"), ("POST", "/documents/{doc}/process"),
    ("GET", "/search?q=secret"), ("GET", "/dashboard"), ("GET", "/audit-logs"), ("POST", "/reports/generate"),
]


@pytest.mark.parametrize("method,path", REQUESTS)
async def test_an_outsider_gets_nothing(client, team, tmp_path, method, path):
    outsider_id, outsider = await sign_up(client, "eve@example.com")
    before = sorted(tmp_path.rglob("uploads/**/*"))
    body = {"files": {"file": ("x.txt", b"x")}} if path == "/documents" and method == "POST" else {}
    if method in {"PUT", "POST"} and not body:
        body = {"json": {"name": "Mine", "user_id": outsider_id, "role": "admin"}}
    r = await client.request(method, team["url"] + path.format(doc=team["doc"]), headers=outsider, **body)
    assert r.status_code == 403
    assert "secret" not in r.text
    assert sorted(tmp_path.rglob("uploads/**/*")) == before  # nothing written, nothing deleted


@pytest.mark.parametrize("method,path", REQUESTS)
async def test_no_token_no_access(client, team, method, path):
    r = await client.request(method, team["url"] + path.format(doc=team["doc"]))
    assert r.status_code == 401


async def test_a_member_can_work_but_not_administer(client, team):
    member_id, member = await sign_up(client, "ravi@example.com")
    added = await client.post(team["url"] + "/members", json={"user_id": member_id}, headers=team["headers"])
    assert added.status_code == 201
    assert (await client.get(team["url"] + "/audit-logs", headers=member)).json()["total"] == 1
    assert (await client.put(team["url"], json={"name": "Mine"}, headers=member)).status_code == 403
    assert (await client.delete(team["url"], headers=member)).status_code == 403


async def test_a_deactivated_user_is_locked_out_at_once(client):
    user_id, headers = await sign_up(client, "old@example.com")
    async with database.AsyncSessionLocal() as s:
        await s.execute(update(User).where(User.id == user_id).values(is_active=False))
        await s.commit()
    assert (await client.get("/api/v1/users/me", headers=headers)).status_code == 401
