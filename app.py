
import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from datetime import date, timedelta
from io import BytesIO

st.set_page_config(page_title="Nykaa | Inventory Intelligence", page_icon="💗", layout="wide", initial_sidebar_state="expanded")

PINK = "#E83E8C"
DARK = "#241626"
MUTED = "#8B7B8C"

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Playfair+Display:wght@600;700&display=swap');
html, body, [class*="css"] {font-family:'DM Sans',sans-serif;}
.stApp {background:linear-gradient(135deg,#fff8fc 0%,#fff 45%,#fff4f9 100%); color:#281b2b;}
[data-testid="stSidebar"] {background:linear-gradient(180deg,#29182a,#3b1c35); color:white;}
[data-testid="stSidebar"] * {color:white !important;}
h1,h2,h3 {color:#2b1b2b; font-family:'DM Sans',sans-serif;}
.hero {background:linear-gradient(110deg,#351c36 0%,#7d2858 55%,#e83e8c 100%); padding:30px 34px; border-radius:22px; color:white; margin-bottom:22px; box-shadow:0 12px 35px rgba(125,40,88,.16);}
.hero h1 {font-family:'Playfair Display',serif; color:white; font-size:36px; margin:0;}
.hero p {color:#ffe7f2; margin:8px 0 0 0; font-size:14px;}
.eyebrow {text-transform:uppercase; letter-spacing:2px; font-size:10px; font-weight:700; color:#ffd1e5;}
.metric {background:white; border:1px solid #f5dce9; border-radius:17px; padding:18px 19px; box-shadow:0 5px 18px rgba(75,30,58,.045); min-height:112px;}
.metric .label {font-size:12px; color:#8a7484; font-weight:600;}
.metric .value {font-size:27px; font-weight:700; color:#2b1b2b; margin-top:7px;}
.metric .delta {font-size:11px; color:#d83a83; margin-top:3px;}
.panel {background:white; border:1px solid #f4dfeb; border-radius:18px; padding:18px 20px; box-shadow:0 5px 18px rgba(75,30,58,.035);}
.section-kicker {color:#d13b80; font-size:11px; font-weight:700; letter-spacing:1.5px; text-transform:uppercase;}
.small-note {color:#8b7b8c;font-size:12px;}
.pill {display:inline-block; background:#ffe6f1; color:#b32669; border-radius:20px; padding:5px 10px; font-size:11px; font-weight:700;}
div.stButton > button {border-radius:11px; border:0; background:linear-gradient(90deg,#d92e7c,#f05b9e); color:white; font-weight:700; padding:.55rem 1rem;}
div.stButton > button:hover {background:#b9276a; color:white; border:0;}
.stTabs [data-baseweb="tab-list"] {gap:8px;}
.stTabs [data-baseweb="tab"] {background:#fff; border-radius:10px 10px 0 0; padding:10px 16px;}
hr {border-color:#f3dce8;}
</style>
""", unsafe_allow_html=True)

DEFAULT = [
    ["NYK001","Maybelline Fit Me Foundation","Makeup","Maybelline","Beauty","Mumbai",8,20,4,5,10,699, date.today()+timedelta(days=480), 42],
    ["NYK002","Lakmé 9to5 Lipstick","Makeup","Lakmé","Beauty","Pune",12,25,3,4,12,550, date.today()+timedelta(days=620), 35],
    ["NYK003","Minimalist 10% Niacinamide Serum","Skincare","Minimalist","Skincare","Mumbai",5,18,4,5,10,599, date.today()+timedelta(days=240), 58],
    ["NYK004","Mamaearth Onion Shampoo","Haircare","Mamaearth","Haircare","Delhi",45,20,2,4,10,349, date.today()+timedelta(days=330), 18],
    ["NYK005","Dot & Key Watermelon Moisturizer","Skincare","Dot & Key","Skincare","Pune",60,22,2,5,12, 495, date.today()+timedelta(days=510), 26],
    ["NYK006","Kay Beauty Matte Blush","Makeup","Kay Beauty","Beauty","Mumbai",20,18,3,4,10,799, date.today()+timedelta(days=700), 31],
    ["NYK007","The Ordinary Hyaluronic Acid","Skincare","The Ordinary","Skincare","Delhi",14,20,3,6,12,850, date.today()+timedelta(days=190), 39],
    ["NYK008","Plum Green Tea Toner","Skincare","Plum","Skincare","Pune",7,16,3,5,10,390, date.today()+timedelta(days=95), 47],
    ["NYK009","Nykaa Matte Nail Enamel","Nails","Nykaa","Beauty","Mumbai",82,24,2,4,10,199, date.today()+timedelta(days=900), 12],
    ["NYK010","L'Oréal Paris Hair Serum","Haircare","L'Oréal","Haircare","Delhi",3,15,4,6,10,499, date.today()+timedelta(days=260), 52],
    ["NYK011","Cetaphil Gentle Cleanser","Skincare","Cetaphil","Skincare","Mumbai",31,18,2,5,10,475, date.today()+timedelta(days=410), 21],
    ["NYK012","Colorbar Perfect Match Primer","Makeup","Colorbar","Beauty","Pune",9,15,3,4,8,825, date.today()+timedelta(days=150), 29],
]
COLS = ["SKU","Product","Category","Brand","Segment","Warehouse","Stock","Reorder Point","Daily Demand","Lead Time","Safety Stock","Unit Price","Expiry Date","Monthly Sales"]

if "inventory" not in st.session_state:
    st.session_state.inventory = pd.DataFrame(DEFAULT, columns=COLS)
if "chat" not in st.session_state:
    st.session_state.chat = [{"role":"assistant","content":"Hi! I’m your Nykaa Inventory Assistant. Ask me about low stock, replenishment quantities, demand trends, expiry risk or a specific product. 💗"}]
if "orders" not in st.session_state:
    st.session_state.orders = []

df = st.session_state.inventory.copy()
df["Stock Value"] = df["Stock"] * df["Unit Price"]
df["Days Cover"] = np.where(df["Daily Demand"]>0, np.floor(df["Stock"]/df["Daily Demand"]), 0).astype(int)
df["Status"] = np.where(df["Stock"] <= df["Reorder Point"], "Critical", np.where(df["Stock"] <= df["Reorder Point"]*1.5, "Low", "Healthy"))
df["Expiry Risk"] = (pd.to_datetime(df["Expiry Date"]) - pd.Timestamp(date.today())).dt.days <= 120

def money(x): return "₹{:,.0f}".format(x)
def get_replenishment(row):
    # Target stock covers lead-time demand, safety stock and a small review buffer.
    target = int(np.ceil(row["Daily Demand"] * (row["Lead Time"] + 3) + row["Safety Stock"]))
    return max(0, target - int(row["Stock"]))

def assistant_answer(q):
    data = st.session_state.inventory.copy()
    ql = q.lower()
    enriched = data.copy()
    enriched["Days Cover"] = np.where(enriched["Daily Demand"]>0, enriched["Stock"]//enriched["Daily Demand"], 0)
    enriched["Status"] = np.where(enriched["Stock"] <= enriched["Reorder Point"], "Critical", np.where(enriched["Stock"] <= enriched["Reorder Point"]*1.5, "Low", "Healthy"))
    if any(w in ql for w in ["low stock","reorder","replenish","restock","shortage"]):
        low = enriched[enriched["Stock"] <= enriched["Reorder Point"]*1.5].copy()
        if low.empty: return "Great news — no products are currently below the low-stock threshold."
        lines=[]
        for _,r in low.iterrows():
            qty=get_replenishment(r)
            lines.append(f"• **{r['Product']}** — {int(r['Stock'])} units left; suggested order: **{qty} units**.")
        return "I found these products that need attention:\n\n"+"\n".join(lines)+"\n\nThe suggested quantity covers estimated demand during lead time, a 3-day review buffer and safety stock. Review before placing an order."
    if any(w in ql for w in ["expiry","expire","expiring"]):
        tmp=enriched.copy()
        tmp["Expiry Date"]=pd.to_datetime(tmp["Expiry Date"])
        exp=tmp[tmp["Expiry Date"]<=pd.Timestamp(date.today()+timedelta(days=120))].sort_values("Expiry Date")
        if exp.empty: return "No products are expiring within the next 120 days."
        return "Products approaching expiry (within 120 days):\n\n"+"\n".join([f"• **{r['Product']}** — {r['Expiry Date'].date()}, {int((r['Expiry Date']-pd.Timestamp(date.today())).days)} days remaining." for _,r in exp.iterrows()])+"\n\nConsider prioritising these items for promotion or transfer."
    if any(w in ql for w in ["fast","popular","demand","selling","sales","trend"]):
        top=enriched.sort_values("Monthly Sales",ascending=False).head(5)
        return "Top products by monthly sales in this demo dataset:\n\n"+"\n".join([f"• **{r['Product']}** — {int(r['Monthly Sales'])} units/month." for _,r in top.iterrows()])+"\n\nUse these as a starting point for demand planning; actual sales history should be connected for a production forecast."
    if any(w in ql for w in ["value","worth","inventory value","stock value"]):
        return f"The current inventory value is **{money((enriched['Stock']*enriched['Unit Price']).sum())}** across **{len(enriched)} products**."
    matches=enriched[enriched["Product"].str.contains(q,case=False,regex=False) | enriched["Brand"].str.contains(q,case=False,regex=False)]
    if not matches.empty:
        r=matches.iloc[0]
        return f"**{r['Product']}**\n\n• Available stock: {int(r['Stock'])} units\n• Reorder point: {int(r['Reorder Point'])} units\n• Average daily demand: {int(r['Daily Demand'])} units\n• Estimated stock cover: {int(r['Days Cover'])} days\n• Suggested replenishment: **{get_replenishment(r)} units**\n• Warehouse: {r['Warehouse']}\n\nThis is based on the sample data in the app."
    return "I can help with low-stock alerts, replenishment quantities, products approaching expiry, sales trends, inventory value or individual product details. Try asking: *Which products need replenishment?*"

# Sidebar
with st.sidebar:
    st.markdown("<div style='font-family:Playfair Display;font-size:27px;font-weight:700;'>nykaa<span style='color:#ff83ba'>.</span></div><div style='font-size:10px;letter-spacing:2px;color:#f5b9d5'>INVENTORY INTELLIGENCE</div>",unsafe_allow_html=True)
    st.markdown("---")
    page = st.radio("WORKSPACE", ["Overview","Inventory","AI Assistant","Replenishment","Demand Insights","Expiry & Warehouses"], label_visibility="visible")
    st.markdown("---")
    st.markdown("**Demo environment**")
    st.caption("Sample data • Interactive prototype")
    st.caption("Last refreshed: "+date.today().strftime("%d %b %Y"))
    st.markdown("---")
    st.caption("Built for academic demonstration")

# Header
st.markdown(f"""<div class="hero"><div class="eyebrow">NYKAA · SMART OPERATIONS</div><h1>{page if page != "Overview" else "Inventory, made intelligent."}</h1><p>One view of stock health, smarter replenishment and AI-assisted decisions.</p></div>""",unsafe_allow_html=True)

if page == "Overview":
    low_count=int((df["Status"]!="Healthy").sum())
    exp_count=int(df["Expiry Risk"].sum())
    c1,c2,c3,c4=st.columns(4)
    metrics=[("Total SKUs",f"{len(df)}","Products being tracked"),("Inventory value",money(df["Stock Value"].sum()),"At current unit cost"),("Needs attention",str(low_count),"Low or critical stock"),("Expiry watch",str(exp_count),"Within 120 days")]
    for c,(lab,val,sub) in zip([c1,c2,c3,c4],metrics):
        c.markdown(f'<div class="metric"><div class="label">{lab}</div><div class="value">{val}</div><div class="delta">{sub}</div></div>',unsafe_allow_html=True)
    st.write("")
    left,right=st.columns([1.25,1])
    with left:
        st.markdown('<div class="panel"><div class="section-kicker">STOCK HEALTH</div><h3>Inventory status</h3>',unsafe_allow_html=True)
        counts=df["Status"].value_counts().reindex(["Healthy","Low","Critical"],fill_value=0).reset_index()
        counts.columns=["Status","Products"]
        fig=px.pie(counts,names="Status",values="Products",hole=.68,color="Status",color_discrete_map={"Healthy":"#38B78A","Low":"#F3B64C","Critical":"#E83E8C"})
        fig.update_layout(height=280,margin=dict(t=10,b=10,l=0,r=0),legend_title_text="",paper_bgcolor="rgba(0,0,0,0)",plot_bgcolor="rgba(0,0,0,0)")
        st.plotly_chart(fig,use_container_width=True)
        st.markdown('</div>',unsafe_allow_html=True)
    with right:
        st.markdown('<div class="panel"><div class="section-kicker">CATEGORY MIX</div><h3>Stock by category</h3>',unsafe_allow_html=True)
        cat=df.groupby("Category",as_index=False)["Stock"].sum().sort_values("Stock",ascending=True)
        fig=px.bar(cat,x="Stock",y="Category",orientation="h",color="Stock",color_continuous_scale=["#f8c6df","#d92e7c"])
        fig.update_layout(height=280,margin=dict(t=10,b=10,l=0,r=0),coloraxis_showscale=False,paper_bgcolor="rgba(0,0,0,0)",plot_bgcolor="rgba(0,0,0,0)")
        st.plotly_chart(fig,use_container_width=True)
        st.markdown('</div>',unsafe_allow_html=True)
    st.write("")
    a,b=st.columns([1.3,1])
    with a:
        st.markdown('<div class="panel"><div class="section-kicker">ACTION CENTRE</div><h3>Products needing attention</h3>',unsafe_allow_html=True)
        attention=df[df["Status"]!="Healthy"][["Product","Warehouse","Stock","Reorder Point","Status"]].sort_values("Stock")
        if attention.empty: st.success("All products are above their low-stock threshold.")
        else: st.dataframe(attention,use_container_width=True,hide_index=True)
        st.markdown('</div>',unsafe_allow_html=True)
    with b:
        st.markdown('<div class="panel"><div class="section-kicker">AI RECOMMENDATION</div><h3>What to do next</h3><p>Prioritise the critical items first, then review products with short stock cover. Check expiry dates before transferring or replenishing inventory.</p><span class="pill">AI-assisted decision support</span></div>',unsafe_allow_html=True)

elif page == "Inventory":
    st.markdown("### Product catalogue")
    st.caption("Search, filter, add products and update stock. Changes stay in this session.")
    f1,f2,f3=st.columns([1.4,1,1])
    search=f1.text_input("Search product or brand",placeholder="e.g. serum, Lakmé")
    cats=["All"]+sorted(df["Category"].unique().tolist())
    cat=f2.selectbox("Category",cats)
    statuses=["All","Healthy","Low","Critical"]
    status=f3.selectbox("Stock status",statuses)
    view=df.copy()
    if search: view=view[view["Product"].str.contains(search,case=False,na=False)|view["Brand"].str.contains(search,case=False,na=False)]
    if cat!="All": view=view[view["Category"]==cat]
    if status!="All": view=view[view["Status"]==status]
    st.dataframe(view[["SKU","Product","Brand","Category","Warehouse","Stock","Reorder Point","Daily Demand","Days Cover","Unit Price","Status"]],use_container_width=True,hide_index=True)
    st.markdown("#### Add a product")
    with st.expander("＋ Add new product"):
        with st.form("add_product"):
            x1,x2,x3=st.columns(3)
            sku=x1.text_input("SKU",value=f"NYK{len(df)+1:03d}")
            product=x2.text_input("Product name")
            brand=x3.text_input("Brand")
            x4,x5,x6=st.columns(3)
            category=x4.selectbox("Category",["Makeup","Skincare","Haircare","Fragrance","Nails","Other"])
            warehouse=x5.selectbox("Warehouse",["Mumbai","Pune","Delhi","Bengaluru"])
            stock=x6.number_input("Opening stock",min_value=0,value=10)
            x7,x8,x9=st.columns(3)
            reorder=x7.number_input("Reorder point",min_value=0,value=15)
            demand=x8.number_input("Daily demand",min_value=0,value=2)
            price=x9.number_input("Unit price (₹)",min_value=1,value=499)
            submitted=st.form_submit_button("Add product")
            if submitted:
                if product.strip() and sku.strip():
                    new=[sku,product,category,brand,category,warehouse,stock,reorder,demand,5,10,price,date.today()+timedelta(days=365),int(demand*30)]
                    st.session_state.inventory=pd.concat([st.session_state.inventory,pd.DataFrame([new],columns=COLS)],ignore_index=True)
                    st.success("Product added. Open Inventory again to see the updated catalogue.")
                else: st.error("Please enter at least a SKU and product name.")
    st.markdown("#### Update stock")
    with st.form("update_stock"):
        selected=st.selectbox("Choose product",df["Product"].tolist())
        action=st.radio("Adjustment",["Add stock","Remove stock"],horizontal=True)
        qty=st.number_input("Quantity",min_value=1,value=1)
        upd=st.form_submit_button("Update inventory")
        if upd:
            idx=st.session_state.inventory.index[st.session_state.inventory["Product"]==selected][0]
            current=int(st.session_state.inventory.loc[idx,"Stock"])
            newval=current+qty if action=="Add stock" else current-qty
            if newval<0: st.error("Not enough stock available for this adjustment.")
            else:
                st.session_state.inventory.loc[idx,"Stock"]=newval
                st.success(f"{selected}: stock updated to {newval} units.")

elif page == "AI Assistant":
    st.markdown("### Your inventory co-pilot")
    st.caption("Ask questions in everyday language. The built-in agent analyses the live demo inventory and explains its recommendations.")
    for m in st.session_state.chat:
        with st.chat_message(m["role"],avatar="💗" if m["role"]=="assistant" else "👤"):
            st.markdown(m["content"])
    prompt=st.chat_input("Ask about stock, replenishment, expiry or sales...")
    if prompt:
        st.session_state.chat.append({"role":"user","content":prompt})
        answer=assistant_answer(prompt)
        st.session_state.chat.append({"role":"assistant","content":answer})
        st.rerun()
    st.markdown("**Try asking:**")
    suggestions=["Which products need replenishment?","What is my total inventory value?","Which products are expiring soon?","Show me the fastest-selling products."]
    cols=st.columns(2)
    for i,s in enumerate(suggestions):
        if cols[i%2].button(s,key=f"suggest{i}",use_container_width=True):
            st.session_state.chat.append({"role":"user","content":s})
            st.session_state.chat.append({"role":"assistant","content":assistant_answer(s)})
            st.rerun()

elif page == "Replenishment":
    st.markdown("### Smart replenishment planner")
    st.caption("Suggested order = (daily demand × (lead time + 3-day review buffer)) + safety stock − current stock.")
    plan=df.copy()
    plan["Suggested Order"]=[get_replenishment(r) for _,r in plan.iterrows()]
    plan=plan[(plan["Suggested Order"]>0)|(plan["Status"]!="Healthy")].sort_values(["Status","Suggested Order"],ascending=[True,False])
    st.markdown('<div class="panel"><div class="section-kicker">PROCUREMENT QUEUE</div><h3>Recommended purchase quantities</h3></div>',unsafe_allow_html=True)
    st.dataframe(plan[["SKU","Product","Warehouse","Stock","Daily Demand","Lead Time","Safety Stock","Suggested Order","Unit Price"]],use_container_width=True,hide_index=True)
    st.markdown("#### Create a purchase order")
    choices=plan["Product"].tolist()
    if choices:
        with st.form("po_form"):
            chosen=st.selectbox("Product to replenish",choices)
            qty=st.number_input("Order quantity",min_value=1,value=int(plan[plan["Product"]==chosen]["Suggested Order"].iloc[0]))
            supplier=st.text_input("Supplier / vendor",value="To be confirmed")
            create=st.form_submit_button("Create draft purchase order")
            if create:
                row=plan[plan["Product"]==chosen].iloc[0]
                st.session_state.orders.append({"PO ID":f"PO-{len(st.session_state.orders)+1:03d}","Product":chosen,"Quantity":qty,"Supplier":supplier,"Estimated Value":qty*row["Unit Price"],"Status":"Draft"})
                st.success(f"Draft purchase order created for {qty} units of {chosen}.")
    else: st.success("No products currently require replenishment.")
    if st.session_state.orders:
        st.markdown("#### Draft purchase orders")
        st.dataframe(pd.DataFrame(st.session_state.orders),use_container_width=True,hide_index=True)

elif page == "Demand Insights":
    st.markdown("### Demand & sales intelligence")
    st.caption("The sample sales figures are illustrative monthly unit sales, used to demonstrate inventory planning.")
    d=df.sort_values("Monthly Sales",ascending=False)
    c1,c2=st.columns(2)
    with c1:
        fig=px.bar(d.head(8).sort_values("Monthly Sales"),x="Monthly Sales",y="Product",orientation="h",color="Monthly Sales",color_continuous_scale=["#f8c6df","#d92e7c"])
        fig.update_layout(title="Top products by monthly sales",height=420,coloraxis_showscale=False,paper_bgcolor="rgba(0,0,0,0)",plot_bgcolor="rgba(0,0,0,0)")
        st.plotly_chart(fig,use_container_width=True)
    with c2:
        tmp=d.copy()
        tmp["Estimated Monthly Demand"]=tmp["Daily Demand"]*30
        fig=px.scatter(tmp,x="Estimated Monthly Demand",y="Monthly Sales",size="Stock",color="Category",hover_name="Product",title="Demand estimate vs sample sales",height=420)
        fig.update_layout(paper_bgcolor="rgba(0,0,0,0)",plot_bgcolor="rgba(0,0,0,0)")
        st.plotly_chart(fig,use_container_width=True)
    st.markdown('<div class="panel"><div class="section-kicker">PLANNING NOTE</div><h3>How the agent uses demand</h3><p>Daily demand and monthly sales are sample planning inputs. In a live business deployment, connect point-of-sale history, promotions, seasonality and supplier lead-time data to improve forecasting accuracy.</p></div>',unsafe_allow_html=True)

elif page == "Expiry & Warehouses":
    st.markdown("### Expiry monitoring")
    exp=df.copy()
    exp["Days to Expiry"]=(pd.to_datetime(exp["Expiry Date"])-pd.Timestamp(date.today())).dt.days
    exp=exp.sort_values("Days to Expiry")
    exp["Expiry Status"]=np.where(exp["Days to Expiry"]<=60,"Urgent",np.where(exp["Days to Expiry"]<=120,"Watch","Safe"))
    st.dataframe(exp[["Product","Category","Warehouse","Stock","Expiry Date","Days to Expiry","Expiry Status"]],use_container_width=True,hide_index=True)
    st.markdown("### Warehouse distribution")
    wh=df.groupby("Warehouse",as_index=False).agg(Products=("SKU","count"),Units=("Stock","sum"),Inventory_Value=("Stock Value","sum"))
    st.dataframe(wh,use_container_width=True,hide_index=True)
    fig=px.bar(wh,x="Warehouse",y="Units",color="Warehouse",title="Units held by warehouse",text="Units")
    fig.update_layout(showlegend=False,paper_bgcolor="rgba(0,0,0,0)",plot_bgcolor="rgba(0,0,0,0)")
    st.plotly_chart(fig,use_container_width=True)

st.markdown("---")
l,r=st.columns([2,1])
with l: st.caption("NYKAA INVENTORY INTELLIGENCE · Academic prototype · Demo data only")
with r:
    csv=df.drop(columns=["Stock Value","Days Cover","Status","Expiry Risk"],errors="ignore").to_csv(index=False).encode("utf-8")
    st.download_button("⬇ Download inventory CSV",csv,"nykaa_inventory.csv","text/csv",use_container_width=True)
