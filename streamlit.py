import streamlit as st
import pandas as pd
from datetime import datetime

st.set_page_config(page_title="Smart Billing System", layout="wide")
st.title("Smart Supermarket Billing")


inventory = pd.read_csv("inventory_sample.csv")
bills = pd.read_csv("bills_sample.csv")



def clean(df):
    df.columns = df.columns.str.strip().str.replace(" ", "_").str.lower()
    return df

inventory = clean(inventory)
bills = clean(bills)



def find_column(df, keywords):
    for k in keywords:
        for c in df.columns:
            if k in c:
                return c
    return None

product_col = find_column(inventory, ["product","item","name"])
price_col   = find_column(inventory, ["price","cost","amount"])
qty_col     = find_column(inventory, ["qty","stock","quantity","inventory"])

bill_item   = find_column(bills, ["item","product","name"])
bill_date   = find_column(bills, ["date"])



if not product_col or not price_col or not qty_col:
    st.error("Inventory columns not detected")
    st.write(inventory.columns)
    st.stop()

if not bill_item or not bill_date:
    st.error("Bill columns not detected")
    st.write(bills.columns)
    st.stop()

bills[bill_date] = pd.to_datetime(bills[bill_date])



product_list = sorted(inventory[product_col].astype(str).unique())

product = st.selectbox(
    "Search / Type product name",
    product_list,
    index=None,
    placeholder="Start typing product..."
)



if product:

    row = inventory[inventory[product_col] == product].iloc[0]


    sales = bills[bills[bill_item] == product]

    if len(sales) > 0:
        last_date = sales[bill_date].max()
        days = (datetime.today() - last_date).days
    else:
        days = 999


    if days > 90:
        status = "DEAD"
        st.error(" DEAD PRODUCT — Avoid selling or discount it")
    else:
        status = "ACTIVE"
        st.success("ACTIVE PRODUCT")

  
    impact = float(row[price_col]) * float(row[qty_col])
    st.write(" Financial Impact:", round(impact,2))

   
    holding_cost = impact * 0.05
    st.write("Holding Cost:", round(holding_cost,2))

  
    if impact > 50000:
        priority = "HIGH"
    elif impact > 20000:
        priority = "MEDIUM"
    else:
        priority = "LOW"

    st.write(" Priority:", priority)

  
    st.subheader(" Inventory Optimization Suggestions")

    if status == "DEAD":
        st.write("• Give discount")
        st.write("• Bundle with fast-selling product")
        st.write("• Stop reordering")
        st.write("• Move to front shelf")
    elif priority == "HIGH":
        st.write("• Monitor weekly")
        st.write("• Reduce future stock")
    else:
        st.write("• Stock level OK")


    st.subheader("Add to Bill")

    qty = st.number_input("Quantity", min_value=1, step=1)

    if st.button("Add Item"):

        new = pd.DataFrame({
            "Product":[product],
            "Qty":[qty],
            "Price":[row[price_col]],
            "Total":[qty * row[price_col]]
        })

        if "cart" not in st.session_state:
            st.session_state.cart = new
        else:
            st.session_state.cart = pd.concat(
                [st.session_state.cart, new],
                ignore_index=True
            )



st.subheader("Current Bill")

if "cart" in st.session_state:

    st.dataframe(st.session_state.cart, use_container_width=True)

    st.write("Grand Total:",
             st.session_state.cart["Total"].sum())

    if st.button("Clear Bill"):
        del st.session_state.cart
        st.rerun()

