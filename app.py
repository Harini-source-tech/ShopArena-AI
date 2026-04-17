import streamlit as st
import pandas as pd
from llm_handler import parse_user_query, get_recommendation_reason
from recommender import load_dataset, get_recommendations
import random

st.set_page_config(page_title="ShopArena AI", page_icon="🛍️", layout="wide", initial_sidebar_state="expanded")

# --- Custom Premium CSS ---
st.markdown("""
<style>
    /* Reset & Spacing */
    .stApp {
        background-color: #f2f4f8 !important;
    }
    .block-container {
        padding-top: 1rem !important;
        padding-bottom: 1rem !important;
        padding-left: 1rem !important;
        padding-right: 1rem !important;
        max-width: 100% !important;
    }

    /* Top Nav */
    .nav-logo {
        font-size: 1.6rem;
        font-weight: 900;
        color: #ff9900;
        white-space: nowrap;
        margin-top: 5px;
    }
    
    /* Card Container */
    div[data-testid="column"]:has(.amz-card) {
        background-color: white;
        border-radius: 8px;
        padding: 10px;
        box-shadow: 0 1px 3px rgba(0,0,0,0.1);
        border: 1px solid #e5e7eb;
        transition: transform 0.2s, box-shadow 0.2s;
        height: 100%;
        display: flex;
        flex-direction: column;
    }
    
    div[data-testid="column"]:has(.amz-card):hover {
        transform: translateY(-3px);
        box-shadow: 0 5px 15px rgba(0,0,0,0.1);
        border-color: #ff9900;
        z-index: 10;
    }
    
    div[data-testid="column"]:has(.selected-card) {
        border: 2px solid #10b981;
        box-shadow: 0 0 15px rgba(16, 185, 129, 0.3);
        background-color: #f0fdf4;
    }

    .amz-card {
        display: flex;
        flex-direction: column;
        align-items: center;
        text-align: center;
        color: #0f1111;
        background-color: transparent;
        flex-grow: 1;
    }

    /* Product Image */
    .product-img-container {
        height: 140px;
        width: 100%;
        display: flex;
        align-items: center;
        justify-content: center;
        margin-bottom: 10px;
        overflow: hidden;
    }
    .product-img-container img {
        max-height: 100%;
        max-width: 100%;
        object-fit: contain;
    }

    /* Product Details */
    .prod-name {
        font-size: 0.85rem;
        font-weight: 600;
        color: #0f1111;
        margin-bottom: 5px;
        line-height: 1.3;
        display: -webkit-box;
        -webkit-line-clamp: 2;
        -webkit-box-orient: vertical;
        overflow: hidden;
        min-height: 2.6em;
        width: 100%;
    }
    
    .prod-rating {
        color: #ffa41c;
        font-size: 0.85rem;
        margin-bottom: 5px;
        white-space: nowrap;
    }
    
    .price-section {
        margin-bottom: 10px;
        display: flex;
        align-items: baseline;
        justify-content: center;
        flex-wrap: nowrap;
        white-space: nowrap;
        width: 100%;
    }
    
    .prod-price {
        font-size: 1.2rem;
        font-weight: 800;
        color: #b12704;
    }
    
    .prod-mrp {
        font-size: 0.75rem;
        text-decoration: line-through;
        color: #565959;
        margin-left: 5px;
    }

    /* Buttons Styling */
    div.stButton > button {
        border-radius: 100px !important;
        font-weight: 600 !important;
        font-size: 0.85rem !important;
        padding: 0.3rem 0.5rem !important;
        white-space: nowrap !important;
        transition: all 0.2s !important;
        min-height: 35px !important;
        width: 100% !important;
    }
    div.stButton > button[kind="secondary"] {
        background-color: #ffd814 !important;
        color: #0f1111 !important;
        border: 1px solid #fcd200 !important;
    }
    div.stButton > button[kind="secondary"]:hover {
        background-color: #f7ca00 !important;
        border-color: #f2c200 !important;
    }
    div.stButton > button[kind="primary"] {
        background-color: #007185 !important;
        color: white !important;
        border: 1px solid #007185 !important;
    }
    div.stButton > button[kind="primary"]:hover {
        background-color: #00596b !important;
        border-color: #00596b !important;
    }

    /* Sections */
    .challenge-box {
        background: linear-gradient(135deg, #232f3e, #374151);
        padding: 15px;
        border-radius: 8px;
        font-size: 1.3rem;
        font-weight: 800;
        text-align: center;
        color: white;
        margin-top: 10px;
        margin-bottom: 15px;
    }
    
    .section-header {
        font-size: 1.4rem;
        font-weight: 800;
        color: #0f1111;
        margin-top: 20px;
        margin-bottom: 10px;
        border-bottom: 2px solid #ccc;
        padding-bottom: 5px;
    }

    /* Reduce grid spacing */
    div[data-testid="stHorizontalBlock"] {
        gap: 0.8rem !important;
    }
    
    /* Cart Sidebar items */
    .cart-item {
        background-color: white;
        padding: 10px;
        border-radius: 6px;
        margin-bottom: 10px;
        border: 1px solid #ddd;
        color: #0f1111;
    }
    
    .feedback-panel {
        background-color: white;
        padding: 20px;
        border-radius: 8px;
        border: 1px solid #ddd;
        margin-top: 15px;
        color: #0f1111;
    }

</style>
""", unsafe_allow_html=True)

# --- State Management ---
if 'cart' not in st.session_state:
    st.session_state.cart = []
if 'search_active' not in st.session_state:
    st.session_state.search_active = False
if 'recommendations' not in st.session_state:
    st.session_state.recommendations = []
if 'selected_challenge_idx' not in st.session_state:
    st.session_state.selected_challenge_idx = None
if 'parsed_query' not in st.session_state:
    st.session_state.parsed_query = {}
if 'user_query' not in st.session_state:
    st.session_state.user_query = ""
if 'cart_updated' not in st.session_state:
    st.session_state.cart_updated = False

def add_to_cart(product):
    st.session_state.cart.append(product)
    st.session_state.cart_updated = True

def remove_from_cart(index):
    item = st.session_state.cart.pop(index)
    st.toast(f"Removed: {item['name']}", icon="🗑️")

# --- ONE Horizontal Header Row ---
col_logo, col_search, col_btn, col_cart = st.columns([1.5, 5, 1, 1.5])
with col_logo:
    st.markdown('<div class="nav-logo">ShopArena AI</div>', unsafe_allow_html=True)
with col_search:
    search_query = st.text_input("Search", placeholder="Search for products, brands...", label_visibility="collapsed")
with col_btn:
    search_btn = st.button("🔍 Search", type="primary", use_container_width=True)
with col_cart:
    cart_btn = st.button(f"🛒 Cart ({len(st.session_state.cart)})", type="secondary", use_container_width=True)
    if cart_btn:
        st.toast("Check the sidebar for your cart details!", icon="🛒")

# --- Sidebar Cart ---
with st.sidebar:
    if st.session_state.cart_updated:
        st.success("✅ Item added to Cart!")
        st.session_state.cart_updated = False
        
    st.header(f"🛒 Your Cart ({len(st.session_state.cart)})")
    api_key = st.text_input("🔑 Gemini API Key", type="password", help="Optional: Enables advanced AI features")
    st.markdown("---")
    
    if len(st.session_state.cart) == 0:
        st.info("Your cart is empty.")
    else:
        total_price = 0
        for i, item in enumerate(st.session_state.cart):
            total_price += item['price']
            st.markdown(f"""
            <div class="cart-item">
                <div style="font-size: 0.85rem; font-weight: bold; margin-bottom:5px;">{item['name'][:40]}...</div>
                <div style="color: #b12704; font-size: 1rem; font-weight: bold;">₹{int(item['price']):,}</div>
            </div>
            """, unsafe_allow_html=True)
            if st.button("❌ Remove", key=f"rm_{i}_{item['name']}", use_container_width=True):
                remove_from_cart(i)
                st.rerun()
                
        st.markdown("---")
        st.markdown(f"<h3 style='text-align: right; color:#b12704;'>Total: ₹{int(total_price):,}</h3>", unsafe_allow_html=True)
        st.button("Proceed to Checkout", type="primary", use_container_width=True)

# --- Helper: Render Product UI ---
def render_product_ui(prod, index, is_challenge=False, is_selected=False):
    image_url = prod.get('image')
    if pd.notna(image_url) and isinstance(image_url, str) and image_url.startswith('http'):
        img_src = image_url.split('|')[0].strip() if '|' in image_url else image_url
    else:
        seed = prod.get('name', 'product').replace(' ', '')[:10]
        img_src = f"https://picsum.photos/seed/{seed}/300/300"
        
    rating = prod.get('rating', 0)
    stars = "⭐" * int(rating) + "☆" * (5 - int(rating))
    
    price = int(prod.get('price', 0))
    mrp = int(price * 1.25)
    
    selected_flag = '<div class="selected-card"></div>' if is_selected else ''
    
    st.markdown(f"""
    {selected_flag}
    <div class="amz-card">
        <div class="product-img-container"><img src="{img_src}" alt="product image"/></div>
        <div class="prod-name" title="{prod['name']}">{prod['name']}</div>
        <div class="prod-rating">{stars}</div>
        <div class="price-section">
            <span class="prod-price">₹{price:,}</span>
            <span class="prod-mrp">₹{mrp:,}</span>
        </div>
    </div>
    """, unsafe_allow_html=True)
    
    if is_challenge:
        c1, c2 = st.columns(2)
        with c1:
            if st.button("Select", key=f"sel_{index}", type="primary", use_container_width=True):
                st.session_state.selected_challenge_idx = index
                st.rerun()
        with c2:
            if st.button("Add", key=f"add_{index}", type="secondary", use_container_width=True):
                add_to_cart(prod)
                st.rerun()
    else:
        if st.button("Add to Cart", key=f"grid_add_{index}", type="secondary", use_container_width=True):
            add_to_cart(prod)
            st.rerun()

# --- Search Action ---
if search_btn or (search_query and search_query != st.session_state.user_query):
    if search_query:
        with st.spinner("Finding best matches..."):
            st.session_state.user_query = search_query
            st.session_state.parsed_query = parse_user_query(search_query, api_key)
            
            df = load_dataset()
            if df is not None:
                st.session_state.recommendations = get_recommendations(
                    df, 
                    st.session_state.parsed_query.get('budget'), 
                    st.session_state.parsed_query.get('category'), 
                    st.session_state.parsed_query.get('key_features'),
                    top_n=23 # 3 for challenge + 20 for grids (4 rows of 5)
                )
                st.session_state.search_active = True
                st.session_state.selected_challenge_idx = None
            else:
                st.error("No dataset available!")

# --- Main Views ---
if st.session_state.search_active and st.session_state.recommendations:
    recs = st.session_state.recommendations
    
    # 1. Gamified Challenge Section
    if len(recs) >= 3:
        top_3 = recs[:3]
        budget = st.session_state.parsed_query.get('budget')
        cat = st.session_state.parsed_query.get('category', 'product')
        if not cat or cat.lower() == 'all': cat = 'product'
        
        budget_text = f"₹{int(budget):,}" if budget else "unlimited funds"
        st.markdown(f'<div class="challenge-box">🎮 Challenge: Choose the best {cat} under {budget_text}</div>', unsafe_allow_html=True)
        
        # Challenge uses 3 columns
        cols = st.columns(3)
        for i, prod in enumerate(top_3):
            with cols[i]:
                is_selected = (st.session_state.selected_challenge_idx == i)
                render_product_ui(prod, i, is_challenge=True, is_selected=is_selected)

        # Challenge Evaluation
        if st.session_state.selected_challenge_idx is not None:
            sel_idx = st.session_state.selected_challenge_idx
            best_idx = 0
            
            st.markdown('<div class="feedback-panel">', unsafe_allow_html=True)
            if sel_idx == best_idx:
                st.markdown('<h3 style="color:#10b981; margin-top:0;">✅ Excellent Choice!</h3>', unsafe_allow_html=True)
                st.markdown("You picked the #1 AI-Recommended Product!")
                sel_prod = top_3[sel_idx]
                with st.spinner("AI analyzing..."):
                    reason = get_recommendation_reason(sel_prod['name'], str(sel_prod['description']), st.session_state.user_query, api_key)
                st.success(f"**Why it's the best:** {reason}")
            else:
                st.markdown('<h3 style="color:#f59e0b; margin-top:0;">❌ Better Option Exists!</h3>', unsafe_allow_html=True)
                sel_prod = top_3[sel_idx]
                best_prod = top_3[best_idx]
                
                price_diff = abs(sel_prod['price'] - best_prod['price'])
                rating_diff = best_prod['rating'] - sel_prod['rating']
                
                price_txt = f"₹{int(price_diff):,} cheaper" if best_prod['price'] < sel_prod['price'] else f"₹{int(price_diff):,} more expensive"
                rating_txt = f"{rating_diff:.1f} stars higher" if rating_diff > 0 else "Similar rating"
                
                comp_col1, comp_col2 = st.columns(2)
                with comp_col1:
                    st.error(f"**Your Pick:** {sel_prod['name']}  \n**Price:** ₹{int(sel_prod['price']):,}  \n**Rating:** {sel_prod['rating']} ⭐")
                with comp_col2:
                    st.success(f"**AI Pick:** {best_prod['name']}  \n**Price:** ₹{int(best_prod['price']):,} ({price_txt})  \n**Rating:** {best_prod['rating']} ⭐ ({rating_txt})")
                    
                with st.spinner("AI analyzing..."):
                    reason = get_recommendation_reason(best_prod['name'], str(best_prod['description']), st.session_state.user_query, api_key)
                st.write(f"**AI Reasoning:** {reason}")
            st.markdown('</div>', unsafe_allow_html=True)
            
    # 2. Trending / More Products (Exactly 5 per row)
    if len(recs) > 3:
        st.markdown('<div class="section-header">🔥 Trending Products</div>', unsafe_allow_html=True)
        
        grid_items = recs[3:]
        num_cols = 5
        
        # Iterate over rows
        for row_start in range(0, len(grid_items), num_cols):
            cols = st.columns(num_cols)
            for i in range(num_cols):
                idx = row_start + i
                if idx < len(grid_items):
                    with cols[i]:
                        render_product_ui(grid_items[idx], idx + 3, is_challenge=False)

else:
    # Default Dashboard
    st.markdown('<div class="challenge-box" style="background: linear-gradient(135deg, #10b981, #047857);">👋 Welcome to ShopArena AI! Search above to start.</div>', unsafe_allow_html=True)
    
    df = load_dataset()
    if df is not None and not df.empty:
        st.markdown('<div class="section-header">🔥 Top Deals</div>', unsafe_allow_html=True)
        # Show exactly 2 rows of 5
        sample_prods = df.sample(min(10, len(df))).to_dict('records')
        
        num_cols = 5
        for row_start in range(0, len(sample_prods), num_cols):
            cols = st.columns(num_cols)
            for i in range(num_cols):
                idx = row_start + i
                if idx < len(sample_prods):
                    with cols[i]:
                        render_product_ui(sample_prods[idx], idx + 100, is_challenge=False)
