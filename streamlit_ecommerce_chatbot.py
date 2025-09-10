# streamlit_ecommerce_chatbot.py
import streamlit as st
from PIL import Image
import os
from datetime import datetime

# ---------------------------
# Configuration
# ---------------------------
st.set_page_config(page_title="Smart E-Commerce Chatbot", layout="wide")
IMAGE_DIR = r"C:\Users\SONALI\OneDrive\Music\Fashion\images\product_samples"
os.makedirs(IMAGE_DIR, exist_ok=True)

# ---------------------------
# Product catalog (example)
# ---------------------------
PRODUCTS = [
    {"id": 1, "name": "Red Velvet Gold Ring", "product_type": "ring", "color": "red", "price": 25, "image": "red_velvet_gold_ring.jpg"},
    {"id": 2, "name": "Ring Box", "product_type": "ring box", "color": "black", "price": 25, "image": "ring_box.jpg"},
    {"id": 3, "name": "Classic Cotton T-Shirt", "product_type": "tshirt", "color": "black", "price": 15, "image": "tshirt.jpg"},
    {"id": 4, "name": "Necklace Case", "product_type": "necklace case", "color": "black", "price": 30, "image": "necklace_case.jpg"},
    {"id": 5, "name": "Packaging Box", "product_type": "packaging box", "color": "white", "price": 10, "image": "packaging_box.jpg"},
]

# ---------------------------
# Session state defaults
# ---------------------------
defaults = {
    "step": 1,
    "product_type": "",
    "color": "",
    "budget": None,
    "qty": 1,
    "cart": [],
    "user_name": "",
    "message": "",     # for showing transient messages
    "last_order": None
}
for k, v in defaults.items():
    if k not in st.session_state:
        st.session_state[k] = v

# ---------------------------
# Helper callbacks
# ---------------------------
def reset_conversation():
    st.session_state.step = 1
    st.session_state.product_type = ""
    st.session_state.color = ""
    st.session_state.budget = None
    st.session_state.qty = 1
    st.session_state.message = ""
    st.session_state.last_order = None

def add_to_cart_cb(product_id):
    # Add product (or increase qty) using current conversational qty
    prod = next((p for p in PRODUCTS if p["id"] == product_id), None)
    if not prod:
        st.session_state.message = "Product not found."
        return
    added_qty = max(1, int(st.session_state.qty or 1))
    # If product already in cart, increase quantity
    for item in st.session_state.cart:
        if item["product"]["id"] == product_id:
            item["qty"] += added_qty
            break
    else:
        st.session_state.cart.append({"product": prod.copy(), "qty": added_qty})
    st.session_state.message = f"Added {added_qty} x {prod['name']} to cart."

def checkout_cb():
    if not st.session_state.cart:
        st.session_state.message = "Cart is empty — add products first."
        return
    total = sum(item["product"]["price"] * item["qty"] for item in st.session_state.cart)
    order = {
        "user": st.session_state.user_name or "Guest",
        "items": [{"id": it["product"]["id"], "name": it["product"]["name"], "qty": it["qty"], "price": it["product"]["price"]} for it in st.session_state.cart],
        "total": total,
        "timestamp": datetime.now().isoformat()
    }
    st.session_state.last_order = order
    st.session_state.cart = []                    # clear cart after checkout
    st.session_state.message = f"Order placed! Total: ${total}. Sales agent will contact you, {order['user']}."
    # Reset conversation if you want:
    st.session_state.step = 1
    st.session_state.product_type = ""
    st.session_state.color = ""
    st.session_state.budget = None
    st.session_state.qty = 1

# ---------------------------
# Page UI
# ---------------------------
st.title("🛍️ Smart E-Commerce Chatbot")

# Sidebar: customer info & controls
with st.sidebar:
    st.header("Customer Info")
    st.session_state.user_name = st.text_input("Enter your name (optional)", value=st.session_state.user_name)
    if st.button("Reset conversation"):
        reset_conversation()
    st.markdown("---")
    st.markdown("**Notes**")
    st.write("• Type product (e.g. `tshirt`, `ring box`) when prompted.")
    st.write("• Provide color, budget, quantity in following steps.")
    st.write("• Images are loaded from your folder; if missing, placeholder will be used.")
    st.write(f"Image folder: `{IMAGE_DIR}`")

# Show transient message (result of add/checkout)
if st.session_state.message:
    st.success(st.session_state.message)

# ---------------------------
# Conversation step forms (unique keys)
# ---------------------------
if st.session_state.step == 1:
    st.markdown("**🤖 Bot:** 👋 Hi! What product are you looking for today? (e.g., `tshirt`, `ring`, `necklace case`)")
    with st.form("form_step1"):
        prod_in = st.text_input("You (product type):", key="f1_prod")
        submitted = st.form_submit_button("Next")
        if submitted:
            if prod_in.strip() == "":
                st.warning("Please enter a product type (e.g., tshirt, ring box).")
            else:
                st.session_state.product_type = prod_in.strip().lower()
                st.session_state.step = 2
                st.session_state.message = ""

elif st.session_state.step == 2:
    st.markdown(f"**🤖 Bot:** Great — looking for **{st.session_state.product_type}**. What color do you prefer?")
    with st.form("form_step2"):
        color_in = st.text_input("You (color):", key="f2_color")
        submitted = st.form_submit_button("Next")
        if submitted:
            st.session_state.color = color_in.strip().lower()
            st.session_state.step = 3
            st.session_state.message = ""

elif st.session_state.step == 3:
    st.markdown("**🤖 Bot:** Got it. What's your budget in $? (enter number, e.g. 20)")
    with st.form("form_step3"):
        budget_in = st.text_input("You (budget):", key="f3_budget")
        submitted = st.form_submit_button("Next")
        if submitted:
            try:
                st.session_state.budget = float(budget_in.strip())
            except:
                st.session_state.budget = None
            st.session_state.step = 4
            st.session_state.message = ""

elif st.session_state.step == 4:
    st.markdown("**🤖 Bot:** How many pieces do you want?")
    with st.form("form_step4"):
        qty_in = st.number_input("You (quantity):", min_value=1, value=1, key="f4_qty")
        submitted = st.form_submit_button("See recommendations")
        if submitted:
            st.session_state.qty = int(qty_in)
            st.session_state.step = 5
            st.session_state.message = ""

# ---------------------------
# Recommendations & Add to Cart
# ---------------------------
if st.session_state.step >= 5:
    st.markdown("**🤖 Bot:** Here are recommended products based on your preferences:")

    def match_score(p):
        s = 0
        # match product_type in product_type or in name
        if st.session_state.product_type:
            if st.session_state.product_type in p["product_type"].lower() or st.session_state.product_type in p["name"].lower():
                s += 3
        if st.session_state.color and st.session_state.color in p["color"].lower():
            s += 2
        if st.session_state.budget is not None and p["price"] <= st.session_state.budget:
            s += 1
        return s

    matched = [p for p in PRODUCTS if match_score(p) > 0]
    matched.sort(key=match_score, reverse=True)

    if not matched:
        st.info("No close matches found. Try widening budget, changing color, or product type.")
    else:
        for p in matched:
            col1, col2 = st.columns([1, 3])
            with col1:
                img_path = os.path.join(IMAGE_DIR, p["image"])
                if os.path.exists(img_path):
                    st.image(Image.open(img_path), width=140)
                else:
                    st.image("https://via.placeholder.com/140", width=140)
            with col2:
                st.write(f"**{p['name']}**")
                st.write(f"Type: {p['product_type'].title()} • Color: {p['color'].title()} • Price: ${p['price']}")
                # Use stable unique key per product so Streamlit registers clicks
                btn_key = f"add_btn_{p['id']}"
                st.button(f"Add {st.session_state.qty} to cart", key=btn_key, on_click=add_to_cart_cb, args=(p['id'],))

# ---------------------------
# Cart display and Checkout
# ---------------------------
st.markdown("---")
st.subheader("🧾 Cart")
if st.session_state.cart:
    total = 0
    for idx, item in enumerate(st.session_state.cart, start=1):
        prod = item["product"]
        line_total = prod["price"] * item["qty"]
        st.write(f"{idx}. {prod['name']} — ${prod['price']} x {item['qty']} = ${line_total}")
        total += line_total

    st.write(f"**Total: ${total}**")
    if st.button("Checkout & Send to Sales", key="checkout_btn", on_click=checkout_cb):
        pass

else:
    st.info("Cart is empty. Add products from recommendations above.")

# ---------------------------
# Optional structured order form
# ---------------------------
with st.expander("Structured order form (optional)"):
    with st.form("manual_form"):
        ptype = st.selectbox("Product type", ["Select"] + sorted({p["product_type"] for p in PRODUCTS}))
        color_manual = st.text_input("Color (optional)")
        qty_manual = st.number_input("Quantity", min_value=1, value=1)
        budget_manual = st.text_input("Budget (optional)")
        submitted = st.form_submit_button("Find recommendations")
        if submitted:
            # compute scores using manual inputs and show matches
            def manual_score(p):
                s = 0
                if ptype != "Select" and ptype.lower() in p["product_type"].lower():
                    s += 3
                if color_manual and color_manual.lower() in p["color"].lower():
                    s += 2
                try:
                    bval = float(budget_manual)
                    if p["price"] <= bval:
                        s += 1
                except:
                    pass
                return s

            results = [p for p in PRODUCTS if manual_score(p) > 0]
            results.sort(key=manual_score, reverse=True)
            if not results:
                st.warning("No matches found for those criteria.")
            else:
                for r in results:
                    st.write(f"- {r['name']} | {r['product_type']} | Color: {r['color']} | Price: ${r['price']}")

# Show last placed order (if any)
if st.session_state.last_order:
    st.markdown("---")
    st.subheader("Last Order (simulated)")
    st.write(st.session_state.last_order)
