import pytest
from httpx import ASGITransport, AsyncClient

from main import app


@pytest.fixture
async def client():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        yield ac


@pytest.fixture
async def auth_headers(client):
    import uuid

    username = f"pytest_{uuid.uuid4().hex[:10]}"
    res = await client.post("/api/user/register", json={"username": username, "password": "testpass123"})
    assert res.status_code == 200, res.text
    token = res.json()["data"]["token"]
    return {"Authorization": f"Bearer {token}"}, res.json()["data"]["userInfo"]


@pytest.mark.asyncio
async def test_health(client):
    res = await client.get("/health")
    assert res.status_code == 200
    assert res.json()["data"]["status"] == "healthy"


@pytest.mark.asyncio
async def test_categories_and_list_contract(client):
    res = await client.get("/api/news/categories")
    assert res.status_code == 200
    cats = res.json()["data"]
    assert isinstance(cats, list) and len(cats) > 0
    assert "id" in cats[0] and "name" in cats[0]

    res = await client.get("/api/news/list", params={"categoryId": cats[0]["id"], "page": 1, "pageSize": 5})
    assert res.status_code == 200
    data = res.json()["data"]
    assert "list" in data and "total" in data and "hasMore" in data
    if data["list"]:
        item = data["list"][0]
        assert {"id", "title", "categoryId", "publishTime"} <= set(item.keys())


@pytest.mark.asyncio
async def test_news_detail_views_and_404(client):
    cats = (await client.get("/api/news/categories")).json()["data"]
    item = (await client.get("/api/news/list", params={"categoryId": cats[0]["id"], "page": 1, "pageSize": 1})).json()["data"]["list"][0]
    res = await client.get("/api/news/detail", params={"id": item["id"]})
    assert res.status_code == 200
    detail = res.json()["data"]
    assert detail["views"] >= item["views"] + 1
    assert isinstance(detail["relatedNews"], list)
    assert "publishTime" in detail

    res = await client.get("/api/news/detail", params={"id": 999999})
    assert res.status_code == 404
    assert res.json()["message"] == "新闻不存在"


@pytest.mark.asyncio
async def test_auth_user_info_and_update(client, auth_headers):
    headers, info = auth_headers
    res = await client.get("/api/user/info", headers=headers)
    assert res.status_code == 200
    assert res.json()["data"]["id"] == info["id"]

    res = await client.put("/api/user/update", headers=headers, json={"nickname": "pytest昵称", "bio": "测试简介"})
    assert res.status_code == 200
    assert res.json()["data"]["nickname"] == "pytest昵称"

    res = await client.get("/api/user/info", headers=headers)
    assert res.json()["data"]["nickname"] == "pytest昵称"

    res = await client.get("/api/user/info")
    assert res.status_code == 401


@pytest.mark.asyncio
async def test_favorite_crud_and_idempotency(client, auth_headers):
    headers, _ = auth_headers
    cats = (await client.get("/api/news/categories")).json()["data"]
    news_id = (await client.get("/api/news/list", params={"categoryId": cats[0]["id"], "page": 1, "pageSize": 1})).json()["data"]["list"][0]["id"]

    res = await client.get("/api/favorite/check", headers=headers, params={"newsId": news_id})
    assert res.status_code == 200
    assert res.json()["data"]["isFavorite"] is False

    assert (await client.post("/api/favorite/add", headers=headers, json={"newsId": news_id})).status_code == 200
    # 重复收藏幂等
    assert (await client.post("/api/favorite/add", headers=headers, json={"newsId": news_id})).status_code == 200

    res = await client.get("/api/favorite/list", headers=headers)
    assert res.status_code == 200
    assert res.json()["data"]["total"] >= 1
    assert "favoriteTime" in res.json()["data"]["list"][0]

    assert (await client.delete("/api/favorite/remove", headers=headers, params={"newsId": news_id})).status_code == 200
    assert (await client.get("/api/favorite/check", headers=headers, params={"newsId": news_id})).json()["data"]["isFavorite"] is False


@pytest.mark.asyncio
async def test_history_dedup_and_delete(client, auth_headers):
    headers, _ = auth_headers
    cats = (await client.get("/api/news/categories")).json()["data"]
    news_id = (await client.get("/api/news/list", params={"categoryId": cats[0]["id"], "page": 1, "pageSize": 1})).json()["data"]["list"][0]["id"]

    await client.post("/api/history/add", headers=headers, json={"newsId": news_id})
    await client.post("/api/history/add", headers=headers, json={"newsId": news_id})
    res = await client.get("/api/history/list", headers=headers)
    assert res.status_code == 200
    rows = [r for r in res.json()["data"]["list"] if r["id"] == news_id]
    assert len(rows) == 1
    assert "historyId" in rows[0]

    delete_res = await client.delete(f"/api/history/delete/{rows[0]['historyId']}", headers=headers)
    assert delete_res.status_code == 200


@pytest.mark.asyncio
async def test_search_hot_and_history(client, auth_headers):
    headers, _ = auth_headers
    res = await client.get("/api/search", params={"keyword": "新闻", "page": 1, "pageSize": 5})
    assert res.status_code == 200
    assert "list" in res.json()["data"]

    res = await client.get("/api/search/hot")
    assert res.status_code == 200
    assert isinstance(res.json()["data"]["list"], list)

    res = await client.get("/api/search/history", headers=headers)
    assert res.status_code == 200
    assert isinstance(res.json()["data"]["list"], list)


@pytest.mark.asyncio
async def test_comments_and_likes(client, auth_headers):
    headers, _ = auth_headers
    cats = (await client.get("/api/news/categories")).json()["data"]
    news_id = (await client.get("/api/news/list", params={"categoryId": cats[0]["id"], "page": 1, "pageSize": 1})).json()["data"]["list"][0]["id"]

    res = await client.post("/api/comment/add", headers=headers, json={"newsId": news_id, "content": "pytest评论"})
    assert res.status_code == 200
    comment_id = res.json()["data"]["id"]

    res = await client.post(f"/api/comment/like/{comment_id}", headers=headers)
    assert res.status_code == 200
    assert res.json()["data"] == {"liked": True, "likes": 1}

    res = await client.post(f"/api/comment/like/{comment_id}", headers=headers)
    assert res.json()["data"] == {"liked": False, "likes": 0}

    res = await client.get("/api/comment/list", params={"newsId": news_id})
    assert res.status_code == 200
    assert any(c["id"] == comment_id for c in res.json()["data"]["list"])

    assert (await client.delete(f"/api/comment/delete/{comment_id}", headers=headers)).status_code == 200


@pytest.mark.asyncio
async def test_notifications(client, auth_headers):
    headers, info = auth_headers
    res = await client.post("/api/notification/send", headers=headers, json={"userId": info["id"], "title": "系统公告", "content": "欢迎"})
    assert res.status_code == 200
    nid = res.json()["data"]["id"]

    res = await client.get("/api/notification/list", headers=headers)
    assert res.status_code == 200
    assert res.json()["data"]["unread"] >= 1

    res = await client.post("/api/notification/read", headers=headers, params={"id": nid})
    assert res.status_code == 200
    assert res.json()["data"]["count"] == 1


@pytest.mark.asyncio
async def test_ai_requires_config_or_auth(client, auth_headers):
    headers, _ = auth_headers
    res = await client.get("/api/ai/history", headers=headers)
    assert res.status_code == 200
    res = await client.post("/api/ai/chat", headers=headers, json={"message": "你好"})
    # 未配置 AI_API_KEY 时返回 503；配置后返回 SSE 流
    assert res.status_code in (200, 503)
