"""0B 負責：商業規則層（service.py）的測試。

上面兩個是老師的範例；請在「第一輪」「第二輪」下面加上你的測試。
提示：service 的每個函式都回傳 {"ok": ..., "message": ..., "data": ...}，大多只要檢查 ["ok"]。
"""
import pytest
from config import MAX_CLAIMS_PER_PERSON
import repository as repo
import service


# ---------------- 範例（老師提供）----------------
def test_report_found_normal(db):
    assert service.report_found(db, "雨傘", "圖書館")["ok"] is True


@pytest.mark.parametrize("item_id, claimer, expected_ok", [
    (1, "王小明", True),      # 正常：認領 1 號
    (99, "王小明", False),    # 錯誤：沒有 99 號
])
def test_claim(sample_db, item_id, claimer, expected_ok):
    assert service.claim(sample_db, item_id, claimer)["ok"] is expected_ok


# ---------------- 第一輪：請從這裡開始加 ----------------
# ---------------- 3. 空值邊界：claim 缺少 item_id ----------------
def test_claim_none_item_id(sample_db):
    before_items = repo.find_items(sample_db, None, None)

    res = service.claim(sample_db, None, "王小明")

    assert res["ok"] is False
    assert "編號" in res["message"]
    assert repo.find_items(sample_db, None, None) == before_items


# ---------------- 4. 空值邊界：handle_message 空白或 None ----------------
@pytest.mark.parametrize("bad_text", [None, "", "   ", "\t\n"])
def test_handle_message_blank_or_none(db, fake_ai, bad_text):
    called = False

    def spy_ask(prompt):
        nonlocal called
        called = True
        return "查詢|未知|未知"

    # 若需測試 fake_ai 也可直接使用 fake_ai({})；這裡用 spy_ask 確保未呼叫 AI
    _ = fake_ai
    res = service.handle_message(db, bad_text, "王小明", spy_ask)

    assert res["ok"] is False
    assert "請輸入內容" in res["message"]
    assert called is False
    assert repo.find_items(db, None, None) == []


# ---------------- 8. 剛好等於上限：每人認領數達 MAX_CLAIMS_PER_PERSON ----------------
def test_claim_at_and_exceeding_max_limit(db):
    claimer = "王小明"
    # 準備 MAX_CLAIMS_PER_PERSON + 1 件可認領物品
    item_ids = [
        repo.add_item(db, "雨傘", "圖書館", f"測試物品 {i}")
        for i in range(MAX_CLAIMS_PER_PERSON + 1)
    ]

    # 認領到剛好等於上限（第 1 ~ MAX_CLAIMS_PER_PERSON 件）都應該成功
    for item_id in item_ids[:MAX_CLAIMS_PER_PERSON]:
        res = service.claim(db, item_id, claimer)
        assert res["ok"] is True

    assert repo.count_claimed_by(db, claimer) == MAX_CLAIMS_PER_PERSON

    # 剛好達上限後再認領第 MAX_CLAIMS_PER_PERSON + 1 件應被擋下
    extra_res = service.claim(db, item_ids[-1], claimer)
    assert extra_res["ok"] is False
    assert str(MAX_CLAIMS_PER_PERSON) in extra_res["message"]
    assert repo.count_claimed_by(db, claimer) == MAX_CLAIMS_PER_PERSON
    assert repo.get_item(db, item_ids[-1])["status"] == "待認領"

# ---------------- 第二輪：邊界與錯誤情況 ----------------
# ---------------- P-S2：描述長度限制從 50 字變成 60 字 ----------------
def test_report_found_description_over_50_chars_rejected(db):
    desc_55 = "a" * 55
    before_items = repo.find_items(db, None, None)

    res = service.report_found(db, "雨傘", "圖書館", desc_55)

    # 正常版（上限 50 字）：55 字應被拒絕，且資料庫不應新增資料
    assert res["ok"] is False
    assert "50" in res["message"]
    assert repo.find_items(db, None, None) == before_items


# ---------------- P-S3：登記時檢查地點是否在 LOCATIONS 清單內 ----------------
def test_report_found_invalid_location_rejected(db):
    invalid_location = "不在清單內的地點"
    before_items = repo.find_items(db, None, None)

    res = service.report_found(db, "雨傘", invalid_location, "測試")

    # 正常版：不在 LOCATIONS 內的地點應被拒絕，且資料庫不應新增資料
    assert res["ok"] is False
    assert "地點" in res["message"] or "哪裡" in res["message"]
    assert repo.find_items(db, None, None) == before_items

# ---------------- W12 第⼀輪 ----------------
def test_w12_count_waiting(sample_db):
    assert service.count_waiting(sample_db) == 3

# ------------- W14 第一輪 -------------
def test_w14_report_message_has_office_hours(db):
    result = service.report_found(db, "雨傘", "圖書館")
    assert result["ok"] is True
    assert "9:00" in result["message"]