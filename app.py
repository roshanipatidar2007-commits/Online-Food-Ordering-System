
import streamlit as st
import pandas as pd
import os
from datetime import datetime
if "admin_login" not in st.session_state:
    st.session_state.admin_login = False

# Page Configuration
st.set_page_config(
    page_title="Ghai Online Food Ordering System",
    page_icon="🍔",
    layout="wide"
)

# Project Title
st.title("🍔 Ghai Online Food Ordering System")

st.write("Welcome to Ghai Online Food Ordering System!")

st.subheader("Delicious Food at Your Doorstep")

st.success("Welcome! Order Your Favourite Food Here.")



# Food Menu Data

food_data = {
    "Food ID": [1, 2, 3, 4, 5, 6, 7],
    "Food Name": [
        "Pizza",
        "Burger",
        "Sandwich",
        "Pasta",
        "Dosa",
        "Paneer Tikka",
        "French Fries"
    ],
    "Category": [
        "Fast Food",
        "Fast Food",
        "Snacks",
        "Italian",
        "South Indian",
        "Indian",
        "Snacks"
    ],
    "Price": [250, 100, 80, 150, 90, 180, 70]
}

# Convert Data into DataFrame
df = pd.DataFrame(food_data)


# Food Search Section

st.subheader("🔍 Search Your Favourite Food")

search = st.text_input(
    "Enter Food Name",
    placeholder="Search Pizza, Burger, Pasta..."
)

# Category Filter

st.subheader("📂 Select Food Category")

category = st.selectbox(
    "Choose Category",
    ["All"] + list(df["Category"].unique())
)

# Apply Filters

filtered_df = df.copy()

# Search Filter
if search:
    filtered_df = filtered_df[
        filtered_df["Food Name"].str.contains(
            search,
            case=False,
            na=False
        )
    ]

# Category Filter
if category != "All":
    filtered_df = filtered_df[
        filtered_df["Category"] == category
    ]

# Display Food Menu

st.subheader("🍕 Available Food Items")

if not filtered_df.empty:
    st.dataframe(
        filtered_df,
        use_container_width=True,
        hide_index=True
    )
else:
    st.warning("Sorry! No Food Found.")


# Initialize Shopping Cart

if "cart" not in st.session_state:
    st.session_state.cart = {}

st.subheader("🛒 Add Food to Cart")

# Display Food Items
for index, row in filtered_df.iterrows():

    col1, col2, col3 = st.columns([3, 2, 2])

    with col1:
        st.write("**" + row["Food Name"] + "**")

    with col2:
        st.write("Price: ₹", row["Price"])

    with col3:
        if st.button(
            "Add to Cart",
            key=f"add_{row['Food ID']}"
        ):
            food_id = row["Food ID"]

            if food_id in st.session_state.cart:
                st.session_state.cart[food_id]["quantity"] += 1

            else:
                st.session_state.cart[food_id] = {
                    "name": row["Food Name"],
                    "price": row["Price"],
                    "quantity": 1
                }

            st.success(row["Food Name"] + " Added to Cart!")
 


# Shopping Cart

st.divider()
st.header("🛒 Your Shopping Cart")

total_amount = 0

if st.session_state.cart:

    for food_id, item in list(st.session_state.cart.items()):

        col1, col2, col3, col4, col5 = st.columns(
            [3, 2, 1, 1, 2]
        )

        with col1:
            st.write("**" + item["name"] + "**")

        with col2:
            st.write("₹", item["price"])

        with col3:
            if st.button("+", key=f"plus_{food_id}"):
                st.session_state.cart[food_id]["quantity"] += 1
                st.rerun()

        with col4:
            st.write(item["quantity"])

            if st.button("-", key=f"minus_{food_id}"):
                if item["quantity"] > 1:
                    st.session_state.cart[food_id]["quantity"] -= 1
                else:
                    del st.session_state.cart[food_id]

                st.rerun()

        with col5:
            if st.button("Remove", key=f"remove_{food_id}"):
                del st.session_state.cart[food_id]
                st.rerun()

        subtotal = item["price"] * item["quantity"]
        total_amount += subtotal

    st.divider()

    st.subheader(f"Total Amount: ₹{total_amount}")

else:
    st.info("Your Cart is Empty!")


# Bill Generation

if st.session_state.cart:

    st.divider()
    st.header("🧾 Generate Your Bill")

    subtotal = sum(
        item["price"] * item["quantity"]
        for item in st.session_state.cart.values()
    )

    gst = subtotal * 5 / 100

    grand_total = subtotal + gst

    st.write("Food Amount: ₹", subtotal)

    st.write("GST (5%): ₹", round(gst, 2))

    st.divider()

    st.success(
        f"Grand Total: ₹{grand_total:.2f}"
    )

    if st.button("Generate Final Bill"):

        st.subheader("Ghai Online Food Ordering System")

        bill_data = []

        for item in st.session_state.cart.values():

            bill_data.append({
                "Food Name": item["name"],
                "Price": item["price"],
                "Quantity": item["quantity"],
                "Total": item["price"] * item["quantity"]
            })

        bill_df = pd.DataFrame(bill_data)

        st.dataframe(
            bill_df,
            use_container_width=True,
            hide_index=True
        )

        st.write("Subtotal: ₹", subtotal)
        st.write("GST: ₹", round(gst, 2))
        st.write("Grand Total: ₹", round(grand_total, 2))




# Customer Details

st.divider()
st.header("👤 Customer Details")

if st.session_state.cart:

    with st.form("customer_form"):

        customer_name = st.text_input("Customer Name")
        mobile = st.text_input("Mobile Number")
        address = st.text_area("Delivery Address")

        submit_order = st.form_submit_button("Place Order")

    if submit_order:

        if not customer_name or not mobile or not address:
            st.error("Please fill all details!")

        elif not mobile.isdigit() or len(mobile) != 10:
            st.error("Enter a valid 10 digit mobile number!")

        else:
            order_id = "GHAI" + datetime.now().strftime("%Y%m%d%H%M%S")

            order_record = {
                "Order ID": order_id,
                "Customer Name": customer_name,
                "Mobile": mobile,
                "Address": address,
                "Order Amount": grand_total,
                "Order Date": datetime.now().strftime("%d-%m-%Y %H:%M:%S")
            }

            order_df = pd.DataFrame([order_record])

            if os.path.exists("orders.csv"):
                order_df.to_csv("orders.csv", mode="a", header=False, index=False)
            else:
                order_df.to_csv("orders.csv", index=False)


# ==============================
# ADMIN DASHBOARD
# ==============================

st.divider()

st.header("👨‍💼 Admin Dashboard")

admin_password = st.text_input(
    "Enter Admin Password",
    type="password"
)

if st.button("Login to Admin Panel"):

    if admin_password == "admin123":
        st.session_state.admin_login = True
    else:
        st.error("Incorrect Password!")

if st.session_state.get("admin_login", False):

    st.success("Admin Login Successful!")

    st.subheader("📊 Sales Overview")

    if os.path.exists("orders.csv"):

        orders_df = pd.read_csv("orders.csv")

        total_orders = len(orders_df)

        total_sales = orders_df["Order Amount"].sum()

        total_customers = orders_df["Mobile"].nunique()

        col1, col2, col3 = st.columns(3)

        col1.metric("Total Orders", total_orders)

        col2.metric("Total Sales", f"₹{total_sales:.2f}")

        col3.metric("Total Customers", total_customers)

        st.divider()

        st.subheader("📋 All Orders")

        st.dataframe(
            orders_df,
            use_container_width=True,
            hide_index=True
        )

        st.subheader("💰 Sales Report")

        sales_report = orders_df[
            ["Order ID", "Customer Name", "Order Amount"]
        ]

        st.dataframe(
            sales_report,
            use_container_width=True,
            hide_index=True
        )

        csv_data = orders_df.to_csv(index=False).encode("utf-8")

        st.download_button(
            "Download Sales Report",
            data=csv_data,
            file_name="sales_report.csv",
            mime="text/csv"
        )

    else:
        st.warning("No Orders Available!")

    if st.button("Admin Logout"):
        st.session_state.admin_login = False
        st.rerun()
