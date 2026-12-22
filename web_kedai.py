import streamlit as st
import sqlite3
from datetime import datetime
from pathlib import Path
import pandas as pd

# =========================================================
# KEDAI ONLINE KITA - Aplikasi kedai online asas
# Data produk dan pesanan disimpan dalam SQLite.
# =========================================================

DB_FILE = Path(_file_).with_name("kedai_online.db")
ADMIN_PASSWORD = "admin123"  # Tukar kata laluan ini sebelum digunakan.

st.set_page_config(
    page_title="Kedai Online Kita",
    page_icon="🛒",
    layout="wide"
)

# ------------------------- DATABASE -------------------------

def get_connection():
    conn = sqlite3.connect(DB_FILE, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    with get_connection() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS products (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                category TEXT,
                description TEXT,
                price REAL NOT NULL,
                stock INTEGER NOT NULL DEFAULT 0,
                image_url TEXT,
                active INTEGER NOT NULL DEFAULT 1
            )
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS orders (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                customer_name TEXT NOT NULL,
                phone TEXT NOT NULL,
                address TEXT NOT NULL,
                order_date TEXT NOT NULL,
                total REAL NOT NULL,
                status TEXT NOT NULL DEFAULT 'Baru'
            )
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS order_items (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                order_id INTEGER NOT NULL,
                product_id INTEGER,
                product_name TEXT NOT NULL,
                price REAL NOT NULL,
                quantity INTEGER NOT NULL,
                subtotal REAL NOT NULL,
                FOREIGN KEY(order_id) REFERENCES orders(id)
            )
        """)

def query_df(sql, params=()):
    with get_connection() as conn:
        return pd.read_sql_query(sql, conn, params=params)

def get_products(active_only=True):
    sql = "SELECT * FROM products"
    if active_only:
        sql += " WHERE active = 1"
    sql += " ORDER BY id DESC"
    return query_df(sql)

init_db()

# ------------------------- SESSION STATE -------------------------

if "cart" not in st.session_state:
    st.session_state.cart = {}
if "last_order_id" not in st.session_state:
    st.session_state.last_order_id = None
if "admin_logged_in" not in st.session_state:
    st.session_state.admin_logged_in = False

# ------------------------- HEADER -------------------------

st.title("🛒 Kedai Online Kita")
st.subheader("Beli-belah dengan mudah, cepat dan selesa.")
st.caption("Katalog produk • Troli belian • Pesanan pelanggan • Pengurusan kedai")
st.divider()

# ------------------------- NAVIGATION -------------------------

page = st.sidebar.radio(
    "Menu Utama",
    ["🏠 Kedai", "🛒 Troli Belian", "📦 Semak Pesanan", "🔐 Admin / Pengurusan"]
)

# =========================================================
# KEDAI / PRODUCT CATALOG
# =========================================================

if page == "🏠 Kedai":
    products = get_products()

    st.header("🛍️ Katalog Produk")
    if products.empty:
        st.info("Belum ada produk. Admin boleh tambah produk melalui menu Admin / Pengurusan.")
    else:
        categories = ["Semua Kategori"] + sorted(
            [x for x in products["category"].dropna().unique().tolist() if x]
        )
        c1, c2 = st.columns([2, 1])
        with c1:
            search = st.text_input("🔎 Cari produk", placeholder="Contoh: beg, baju, makanan...")
        with c2:
            selected_category = st.selectbox("Kategori", categories)

        filtered = products.copy()
        if search:
            filtered = filtered[
                filtered["name"].str.contains(search, case=False, na=False)
                | filtered["description"].str.contains(search, case=False, na=False)
            ]
        if selected_category != "Semua Kategori":
            filtered = filtered[filtered["category"] == selected_category]

        if filtered.empty:
            st.warning("Tiada produk dijumpai.")
        else:
            cols = st.columns(3)
            for index, product in filtered.reset_index(drop=True).iterrows():
                with cols[index % 3]:
                    if product["image_url"]:
                        st.image(product["image_url"], use_container_width=True)
                    else:
                        st.image(
                            "https://placehold.co/600x400?text=Produk",
                            use_container_width=True
                        )
                    st.subheader(product["name"])
                    st.caption(product["category"] or "Umum")
                    st.write(product["description"] or "")
                    st.markdown(f"### RM {product['price']:.2f}")
                    st.caption(f"Baki stok: {int(product['stock'])}")

                    qty = st.number_input(
                        "Kuantiti",
                        min_value=1,
                        max_value=max(1, int(product["stock"])),
                        value=1,
                        key=f"qty_{int(product['id'])}",
                        disabled=int(product["stock"]) <= 0
                    )
                    if int(product["stock"]) <= 0:
                        st.error("Stok habis")
                    elif st.button(
                        "➕ Masuk Troli",
                        key=f"add_{int(product['id'])}",
                        use_container_width=True
                    ):
                        pid = int(product["id"])
                        current_qty = st.session_state.cart.get(pid, 0)
                        if current_qty + int(qty) > int(product["stock"]):
                            st.warning("Kuantiti melebihi stok yang tersedia.")
                        else:
                            st.session_state.cart[pid] = current_qty + int(qty)
                            st.success("Produk dimasukkan ke dalam troli.")
                st.divider()

# =========================================================
# SHOPPING CART AND CHECKOUT
# =========================================================

elif page == "🛒 Troli Belian":
    st.header("🛒 Troli Belian")
    cart = st.session_state.cart

    if not cart:
        st.info("Troli anda masih kosong. Pilih produk di halaman Kedai.")
    else:
        products = get_products(active_only=False).set_index("id")
        total = 0.0
        items_to_show = []

        for pid, qty in list(cart.items()):
            if pid not in products.index:
                continue
            p = products.loc[pid]
            subtotal = float(p["price"]) * int(qty)
            total += subtotal
            items_to_show.append({
                "Produk": p["name"],
                "Harga (RM)": float(p["price"]),
                "Kuantiti": int(qty),
                "Jumlah (RM)": subtotal
            })

        if items_to_show:
            st.dataframe(pd.DataFrame(items_to_show), use_container_width=True, hide_index=True)
            st.markdown(f"## Jumlah: RM {total:.2f}")

            col_a, col_b = st.columns(2)
            with col_a:
                if st.button("🗑️ Kosongkan Troli"):
                    st.session_state.cart = {}
                    st.rerun()
            with col_b:
                st.write("")

            st.subheader("📝 Maklumat Pelanggan")
            with st.form("checkout_form"):
                customer_name = st.text_input("Nama penuh")
                phone = st.text_input("Nombor telefon")
                address = st.text_area("Alamat penghantaran")
                submitted = st.form_submit_button("✅ Hantar Pesanan", type="primary")

            if submitted:
                if not customer_name.strip() or not phone.strip() or not address.strip():
                    st.error("Sila lengkapkan nama, nombor telefon dan alamat.")
                else:
                    try:
                        with get_connection() as conn:
                            # Semak stok sekali lagi sebelum mengesahkan pesanan.
                            for pid, qty in cart.items():
                                row = conn.execute(
                                    "SELECT name, price, stock, active FROM products WHERE id=?",
                                    (pid,)
                                ).fetchone()
                                if row is None or row["active"] != 1:
                                    raise ValueError("Salah satu produk sudah tidak tersedia.")
                                if int(row["stock"]) < int(qty):
                                    raise ValueError(f"Stok tidak mencukupi untuk {row['name']}.")

                            order_date = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                            cursor = conn.execute(
                                """INSERT INTO orders
                                (customer_name, phone, address, order_date, total, status)
                                VALUES (?, ?, ?, ?, ?, ?)""",
                                (customer_name.strip(), phone.strip(), address.strip(),
                                 order_date, total, "Baru")
                            )
                            order_id = cursor.lastrowid

                            for pid, qty in cart.items():
                                row = conn.execute(
                                    "SELECT name, price FROM products WHERE id=?",
                                    (pid,)
                                ).fetchone()
                                price = float(row["price"])
                                subtotal = price * int(qty)
                                conn.execute(
                                    """INSERT INTO order_items
                                    (order_id, product_id, product_name, price, quantity, subtotal)
                                    VALUES (?, ?, ?, ?, ?, ?)""",
                                    (order_id, pid, row["name"], price, qty, subtotal)
                                )
                                conn.execute(
                                    "UPDATE products SET stock = stock - ? WHERE id=?",
                                    (qty, pid)
                                )

                        st.session_state.last_order_id = order_id
                        st.session_state.cart = {}
                        st.success(f"Pesanan berjaya dihantar! Nombor pesanan anda: #{order_id}")
                        st.info("Simpan nombor pesanan ini untuk semakan kemudian.")
                    except ValueError as error:
                        st.error(str(error))

# =========================================================
# ORDER TRACKING
# =========================================================

elif page == "📦 Semak Pesanan":
    st.header("📦 Semak Pesanan")
    order_id_input = st.number_input("Masukkan nombor pesanan", min_value=1, step=1)

    if st.button("Semak Status"):
        with get_connection() as conn:
            order = conn.execute(
                "SELECT * FROM orders WHERE id=?",
                (int(order_id_input),)
            ).fetchone()
            items = conn.execute(
                "SELECT * FROM order_items WHERE order_id=?",
                (int(order_id_input),)
            ).fetchall()

        if order is None:
            st.error("Nombor pesanan tidak dijumpai.")
        else:
            st.success(f"Status pesanan: {order['status']}")
            st.write(f"*Nama:* {order['customer_name']}")
            st.write(f"*Tarikh:* {order['order_date']}")
            st.write(f"*Jumlah:* RM {order['total']:.2f}")
            st.write("*Senarai barang:*")
            item_data = [{
                "Produk": x["product_name"],
                "Harga (RM)": x["price"],
                "Kuantiti": x["quantity"],
                "Jumlah (RM)": x["subtotal"]
            } for x in items]
            st.dataframe(pd.DataFrame(item_data), use_container_width=True, hide_index=True)

# =========================================================
# ADMIN
# =========================================================

elif page == "🔐 Admin / Pengurusan":
    st.header("🔐 Admin / Pengurusan Kedai")

    if not st.session_state.admin_logged_in:
        st.warning("Bahagian ini untuk pemilik atau pengurus kedai.")
        with st.form("admin_login"):
            password = st.text_input("Kata laluan admin", type="password")
            login = st.form_submit_button("Log Masuk")
        if login:
            if password == ADMIN_PASSWORD:
                st.session_state.admin_logged_in = True
                st.rerun()
            else:
                st.error("Kata laluan tidak betul.")
    else:
        if st.button("Log Keluar"):
            st.session_state.admin_logged_in = False
            st.rerun()

        tab_products, tab_orders, tab_report = st.tabs(
            ["➕ Produk", "📦 Pesanan", "📊 Laporan Jualan"]
        )

        with tab_products:
            st.subheader("Tambah Produk Baharu")
            with st.form("add_product_form", clear_on_submit=True):
                name = st.text_input("Nama produk")
                category = st.text_input("Kategori")
                description = st.text_area("Penerangan produk")
                price = st.number_input("Harga (RM)", min_value=0.0, step=0.50)
                stock = st.number_input("Stok tersedia", min_value=0, step=1)
                image_url = st.text_input("Pautan gambar produk (URL)")
                add_product = st.form_submit_button("Simpan Produk", type="primary")

            if add_product:
                if not name.strip() or price <= 0:
                    st.error("Masukkan nama produk dan harga yang sah.")
                else:
                    with get_connection() as conn:
                        conn.execute(
                            """INSERT INTO products
                            (name, category, description, price, stock, image_url)
                            VALUES (?, ?, ?, ?, ?, ?)""",
                            (name.strip(), category.strip(), description.strip(),
                             float(price), int(stock), image_url.strip())
                        )
                    st.success("Produk berjaya ditambah.")
                    st.rerun()

            st.subheader("Senarai Produk")
            all_products = get_products(active_only=False)
            if all_products.empty:
                st.info("Belum ada produk.")
            else:
                st.dataframe(
                    all_products[["id", "name", "category", "price", "stock", "active"]],
                    use_container_width=True,
                    hide_index=True
                )
                st.caption("Gunakan ID produk untuk kemas kini stok atau menyembunyikan produk.")
                product_ids = all_products["id"].astype(int).tolist()
                selected_id = st.selectbox("Pilih ID produk", product_ids)
                selected_product = all_products[all_products["id"] == selected_id].iloc[0]

                with st.form("edit_product_form"):
                    new_price = st.number_input(
                        "Harga baharu (RM)",
                        min_value=0.0,
                        value=float(selected_product["price"]),
                        step=0.50
                    )
                    new_stock = st.number_input(
                        "Stok baharu",
                        min_value=0,
                        value=int(selected_product["stock"]),
                        step=1
                    )
                    is_active = st.checkbox(
                        "Produk dipaparkan di kedai",
                        value=bool(selected_product["active"])
                    )
                    update_product = st.form_submit_button("Kemaskini Produk")

                if update_product:
                    with get_connection() as conn:
                        conn.execute(
                            "UPDATE products SET price=?, stock=?, active=? WHERE id=?",
                            (float(new_price), int(new_stock), int(is_active), int(selected_id))
                        )
                    st.success("Maklumat produk dikemaskini.")
                    st.rerun()

        with tab_orders:
            st.subheader("Pengurusan Pesanan")
            orders = query_df("SELECT * FROM orders ORDER BY id DESC")
            if orders.empty:
                st.info("Belum ada pesanan diterima.")
            else:
                st.dataframe(orders, use_container_width=True, hide_index=True)
                order_ids = orders["id"].astype(int).tolist()
                chosen_order = st.selectbox("Pilih nombor pesanan", order_ids)
                chosen_status = st.selectbox(
                    "Kemaskini status",
                    ["Baru", "Sedang Diproses", "Dalam Penghantaran", "Selesai", "Dibatalkan"]
                )
                if st.button("Simpan Status Pesanan"):
                    with get_connection() as conn:
                        conn.execute(
                            "UPDATE orders SET status=? WHERE id=?",
                            (chosen_status, int(chosen_order))
                        )
                    st.success("Status pesanan dikemaskini.")
                    st.rerun()

        with tab_report:
            st.subheader("Laporan Jualan")
            orders = query_df("SELECT * FROM orders ORDER BY order_date DESC")
            if orders.empty:
                st.info("Belum ada jualan.")
            else:
                completed = orders[orders["status"] != "Dibatalkan"]
                total_sales = float(completed["total"].sum())
                total_orders = len(completed)
                metric1, metric2 = st.columns(2)
                metric1.metric("Jumlah Pesanan", total_orders)
                metric2.metric("Jumlah Jualan", f"RM {total_sales:,.2f}")

                completed = completed.copy()
                completed["Tarikh"] = pd.to_datetime(completed["order_date"]).dt.date
                daily = completed.groupby("Tarikh", as_index=False)["total"].sum()
                daily = daily.rename(columns={"total": "Jualan (RM)"})
                st.write("*Jualan mengikut hari*")
                st.dataframe(daily, use_container_width=True, hide_index=True)
                st.bar_chart(daily.set_index("Tarikh"))

                csv = orders.to_csv(index=False).encode("utf-8-sig")
                st.download_button(
                    "⬇️ Muat turun laporan pesanan (CSV)",
                    data=csv,
                    file_name="laporan_pesanan.csv",
                    mime="text/csv"
                )

st.divider()
st.caption("Kedai Online Kita • Sistem asas pengurusan jualan")
