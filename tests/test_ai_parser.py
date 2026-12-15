"""0C 負責：AI 解讀層（ai_parser.py）的測試。

這一層不呼叫真的 AI：直接把「AI 可能的回覆」交給 parse_reply()，檢查整理出來的欄位。
上面兩個是老師的範例；請在「第一輪」「第二輪」下面加上你的測試。
"""
import pytest

import ai_parser


# ---------------- 範例（老師提供）----------------
def test_parse_standard_reply():
    result = ai_parser.parse_reply("登記|雨傘|圖書館", "我在圖書館撿到一把傘")
    assert result["action"] == "登記"
    assert result["category"] == "雨傘"


@pytest.mark.parametrize("reply, user_text, field, expected", [
    ("", "隨便說說", "action", "未知"),          # AI 沒回覆
])
def test_parse_reply_fields(reply, user_text, field, expected):
    assert ai_parser.parse_reply(reply, user_text)[field] == expected


# ---------------- 第一輪：請從這裡開始加 ----------------

# 案例 3：找不到／未知欄位，且編號只從使用者原話擷取
def test_parse_unknown_fields_with_item_id():
    result = ai_parser.parse_reply("認領|未知|未知", "我要認領 12 號的物品")
    assert result == {
        "action": "認領",
        "category": "未知",
        "location": "未知",
        "item_id": 12,
    }

# 案例 4：編號安全網（忽略 AI 回覆中的數字，只採用使用者原話的第一組數字）
def test_parse_item_id_ignores_ai_number():
    result = ai_parser.parse_reply(
        "登記|雨傘|圖書館",
        "我在圖書館撿到 5 號傘，AI 說 99 號",
    )
    assert result["item_id"] == 5


# 案例 5：AI 回覆夾帶多個候選詞與多餘說明換行時，仍能正確萃取最早出現的合法值
def test_parse_reply_with_noisy_extra_text():
    noisy_reply = "查詢|雨傘 水壺|圖書館 教室\n額外說明：這是一段多餘的解釋"
    result = ai_parser.parse_reply(noisy_reply, "雨傘和水壺在哪")
    assert result == {
        "action": "查詢",
        "category": "雨傘",
        "location": "圖書館",
        "item_id": None,
    }


# ---------------- W12 第⼀輪 ----------------
@pytest.mark.parametrize("text, expected", [
    ("我要認領３號", "我要認領3號"),
    ("認領１２號", "認領12號"),
    ("沒有數字", "沒有數字"),
])
def test_w12_to_halfwidth_digits(text, expected):
    assert ai_parser.to_halfwidth_digits(text) == expected
# ---------------- 第二輪：邊界與錯誤情況 ----------------

# -------------- W14 第一輪 --------------
@pytest.mark.parametrize("text, expected", [
    ("我在圖書館撿到一把傘", "登記|雨傘|圖書館"),
    ("有人撿到學生卡嗎", "查詢|學生證|未知"),
    ("我在餐廳撿到一把雨傘", "登記|雨傘|餐廳"),
])
def test_w14_keyword_alias(text, expected):
    assert ai_parser.make_keyword_ask()(text) == expected