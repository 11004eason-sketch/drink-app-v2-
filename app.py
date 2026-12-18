import json
from pathlib import Path

import streamlit as st


BASE_DIR = Path(__file__).parent
MENU_FILE = BASE_DIR / "menu.json"

SWEETNESS_OPTIONS = ["正常", "少糖", "半糖", "微糖", "無糖"]
ICE_OPTIONS = ["正常", "少冰", "微冰", "去冰", "熱"]


def load_menu():
    """從 menu.json 讀取目前團購資訊與菜單。"""
    try:
        with MENU_FILE.open("r", encoding="utf-8") as file:
            data = json.load(file)
    except (OSError, json.JSONDecodeError):
        return {"store_name": "", "menu_image": "", "items": []}

    if not isinstance(data, dict):
        return {"store_name": "", "menu_image": "", "items": []}
    return data


def format_price(item):
    """從菜單品項取出顯示名稱與價格。"""
    name = item.get("name", "未命名品項")
    price = item.get("price")
    return f"{name}（${price}）" if price is not None else name


def main():
    st.set_page_config(page_title="班級飲料團購", page_icon="🧋")
    st.title("🧋 班級飲料團購")

    menu_data = load_menu()
    store_name = str(menu_data.get("store_name", "")).strip()
    st.subheader(f"目前開團店家：{store_name or '尚未設定'}")

    image_path = str(menu_data.get("menu_image", "")).strip()
    if image_path:
        resolved_image = (BASE_DIR / image_path).resolve()
        if resolved_image.is_relative_to(BASE_DIR.resolve()) and resolved_image.is_file():
            st.image(str(resolved_image), caption="本團菜單")

    items = menu_data.get("items", [])
    if not isinstance(items, list):
        items = []
    items = [item for item in items if isinstance(item, dict) and item.get("name")]

    st.subheader("我要點單")
    if not items:
        st.info("目前還沒有菜單品項，請等待團主設定菜單。")

    with st.form("order_form", clear_on_submit=True):
        customer = st.text_input("姓名／座號", placeholder="例如：小明／14")
        selected_item = st.selectbox(
            "飲料品項",
            options=items,
            format_func=format_price,
            disabled=not items,
        )
        sweetness = st.selectbox("甜度", SWEETNESS_OPTIONS)
        ice = st.selectbox("冰塊", ICE_OPTIONS)
        note = st.text_input("加料／備註", placeholder="例如：加珍珠、不要吸管")
        submitted = st.form_submit_button("送出訂單", disabled=not items)

    if submitted:
        if not customer.strip():
            st.error("請先填寫姓名或座號。")
        else:
            st.session_state.setdefault("orders", []).append(
                {
                    "customer": customer.strip(),
                    "item": selected_item.get("name", ""),
                    "price": selected_item.get("price"),
                    "sweetness": sweetness,
                    "ice": ice,
                    "note": note.strip(),
                }
            )
            st.success("訂單已加入目前清單！")

    st.subheader("目前已點單")
    orders = st.session_state.get("orders", [])
    if not orders:
        st.caption("目前還沒有人點單。")
    else:
        for index, order in enumerate(orders, start=1):
            details = f"{order['item']}・{order['sweetness']}{order['ice']}"
            if order.get("note"):
                details += f"・備註：{order['note']}"
            price = order.get("price")
            if price is not None:
                details += f"・${price}"
            st.write(f"{index}. **{order['customer']}**：{details}")


if __name__ == "__main__":
    main()
