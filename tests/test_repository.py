"""0A 負責：資料存取層（repository.py）的測試。

上面兩個是老師的範例；請在「第一輪」「第二輪」下面加上你的測試。
提示：sample_db 裡有 1 號雨傘（圖書館）、2 號水壺（餐廳）、3 號雨傘（教室）。
"""
import pytest

import repository


# ---------------- 範例（老師提供）----------------
def test_add_item_returns_new_id(db):
    assert repository.add_item(db, "雨傘", "圖書館", "黑傘") == 1


def test_get_item_not_found_returns_none(db):
    assert repository.get_item(db, 99) is None


# ---------------- 第一輪：請從這裡開始加 ----------------
# 狀況 4：description 為空值（None 或空字串）時的寫入與讀取一致性
@pytest.mark.parametrize("empty_desc", [None, ""])
def test_add_item_with_empty_description(db, empty_desc):
    new_id = repository.add_item(db, "雨傘", "圖書館", empty_desc)
    item = repository.get_item(db, new_id)

    assert item is not None
    assert item["description"] == empty_desc


# 狀況 6：重複認領同一筆物品，第二次應失敗且不覆蓋原本認領人
def test_mark_claimed_twice_fails_and_keeps_first_claimer(sample_db):
    first_result = repository.mark_claimed(sample_db, 1, "王小明")
    second_result = repository.mark_claimed(sample_db, 1, "李小華")
    item = repository.get_item(sample_db, 1)

    assert first_result is True
    assert second_result is False
    assert item["status"] == "已認領"
    assert item["claimer"] == "王小明"


# 狀況 8：認領件數達上限（例如 3 件）的計數驗證，以及各類別統計（含 0 件類別）
def test_count_claimed_and_category_stats_boundary(sample_db):
    # sample_db 原本有 1 號(雨傘)、2 號(水壺)、3 號(雨傘)，再新增 1 筆讓同一人認領滿 3 件
    id4 = repository.add_item(sample_db, "水壺", "體育館", "白色運動水壺")
    repository.mark_claimed(sample_db, 1, "王小明")
    repository.mark_claimed(sample_db, 2, "王小明")
    repository.mark_claimed(sample_db, id4, "王小明")

    # 驗證王小明剛好認領 3 件，未認領過的人為 0 件
    assert repository.count_claimed_by(sample_db, "王小明") == 3
    assert repository.count_claimed_by(sample_db, "未認領者") == 0

    # 驗證各類別統計：雨傘（1 已認領 / 1 待認領）、水壺（2 已認領 / 0 待認領），其餘無物品類別皆為 0
    stats = {row["類別"]: row for row in repository.category_stats(sample_db)}

    assert stats["雨傘"] == {"類別": "雨傘", "總件數": 2, "待認領": 1, "已認領": 1}
    assert stats["水壺"] == {"類別": "水壺", "總件數": 2, "待認領": 0, "已認領": 2}
    for cat_name, row in stats.items():
        if cat_name not in ("雨傘", "水壺"):
            assert row == {"類別": cat_name, "總件數": 0, "待認領": 0, "已認領": 0}

# ---------------- 第二輪：邊界與錯誤情況 ----------------
def test_find_items_excludes_claimed_and_filters_properly(sample_db):
    assert repository.mark_claimed(sample_db, 1, "王小明") is True

    # 已認領的 1 號不應再出現在待認領清單
    all_pending = repository.find_items(sample_db)
    assert [item["id"] for item in all_pending] == [2, 3]

    # 類別與地點篩選需同時成立
    filtered = repository.find_items(sample_db, category="雨傘", location="教室")
    assert filtered == [{"id": 3, "category": "雨傘", "location": "教室"}]


def test_category_stats_counts_pending_and_claimed_separately(sample_db):
    assert repository.mark_claimed(sample_db, 1, "王小明") is True
    stats = {row["類別"]: row for row in repository.category_stats(sample_db)}

    assert stats["雨傘"]["總件數"] == 2
    assert stats["雨傘"]["待認領"] == 1
    assert stats["雨傘"]["已認領"] == 1

def test_category_stats_keeps_categories_without_items(db):
    from config import CATEGORIES

    stats = repository.category_stats(db)
    stat_map = {row["類別"]: row for row in stats}

    # 若 LEFT JOIN 被改成 JOIN，沒有物品的類別會消失，總數會少於 CATEGORIES
    assert len(stats) == len(CATEGORIES)
    assert set(stat_map.keys()) == set(CATEGORIES)

    for row in stats:
        assert row["總件數"] == 0
        assert row["待認領"] == 0
        assert row["已認領"] == 0

# ---------------- W12 第⼀輪 ----------------
def test_w12_category_stats_after_claim(sample_db):
    repository.mark_claimed(sample_db, 1, "小明")
    stats = {s["類別"]: s for s in repository.category_stats(sample_db)}
    assert stats["雨傘"]["總件數"] == 2
    assert stats["雨傘"]["已認領"] == 1
    assert stats["雨傘"]["待認領"] == 1

# -------------- W14 第一輪 --------------
def test_w14_stats_has_raincoat(sample_db):
    names = [s["類別"] for s in repository.category_stats(sample_db)]
    assert "雨衣" in names