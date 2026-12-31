"""BarrelIQ dashboard. Run:  streamlit run app.py"""
import sys
from pathlib import Path

import altair as alt
import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "src"))
from barreliq import pnl, replay, risk, settlement, var  # noqa: E402
from barreliq.contracts import CONTRACTS  # noqa: E402
from barreliq.market import Market  # noqa: E402
from barreliq.scenarios import daily_changes  # noqa: E402
from barreliq.seed import build  # noqa: E402
from barreliq.valuation import mark_book  # noqa: E402

LAST_CURVE = "2024-04-05"                           # EIA's four-month futures curve stops here
RISK_DAY = "2024-03-08"                             # the saved stress, limit and credit tables are for this day
BLUE, ORANGE, GREY = "#257de0", "#f47230", "#8a8a8a"
RESULTS = ROOT / "results"

st.set_page_config("BarrelIQ", layout="wide")


@st.cache_resource(show_spinner="Running the desk from March to July 2024")
def desk():
    store, market, days = replay.run()
    return store, market, days, pd.DataFrame([settlement.desk_value(store, market, d) for d in days])


@st.cache_data(show_spinner="Explaining daily P&L")
def explain():
    market = Market()
    days = [d for d in desk()[2] if d <= LAST_CURVE]
    return pnl.history(build(), market, days)


@st.cache_data(show_spinner="Measuring VaR")
def var_on(day: str):
    market = Market()
    trades = build().trades_on(day)
    window = daily_changes(market).loc[:day].iloc[-var.WINDOW:]
    return var.simulate(var.dollar_exposure(trades, market, day), window), {t["trade_id"]: t["book"] for t in trades}


def saved(name: str) -> pd.DataFrame:
    return pd.read_csv(RESULTS / f"{name}.csv")


def show(df: pd.DataFrame, name: str, **formats) -> None:
    """A table with thousands separators and a CSV download."""
    if df.empty:
        st.info("Nothing to show for this day and these filters.")
        return
    numbers = {c: st.column_config.NumberColumn(format=formats.get(c, "localized")) for c in df.select_dtypes("number")}
    st.dataframe(df, hide_index=True, width="stretch", column_config=numbers)
    st.download_button("Download CSV", df.to_csv(index=False), f"barreliq_{name}_{day}.csv", "text/csv", key=name)


def usd(x: float) -> str:
    return f"{'-' if x < 0 else ''}${abs(x):,.0f}"


def line(df, x, y, title, color=None, scale=None):
    enc = dict(x=alt.X(x, title=None), y=alt.Y(y, title=title, scale=alt.Scale(zero=False)), tooltip=list(df.columns))
    if color:
        enc["color"] = alt.Color(color, title=None, scale=scale or alt.Undefined, legend=alt.Legend(orient="top"))
        return alt.Chart(df).mark_line(strokeWidth=2, point=True).encode(**enc)
    return alt.Chart(df).mark_line(strokeWidth=2, color=BLUE, point=True).encode(**enc)


store, market, days, daily = desk()
PAGES = ["Overview", "Blotter", "Market data", "Positions", "Valuation", "P&L", "Risk and limits", "Refinery hedge", "Settlement"]
with st.sidebar:
    st.title("BarrelIQ")
    st.caption("A small oil trading desk, from trade entry to the last payment")
    page = st.radio("View", PAGES, label_visibility="collapsed")
    asked = st.query_params.get("day")              # a link such as ?day=2024-05-13 opens on that day
    day = st.select_slider("End of day", days, value=asked if asked in days else RISK_DAY)
    book = st.multiselect("Book", ["CRUDE", "PRODUCTS"], placeholder="All books")
    commodity = st.multiselect("Commodity", list(CONTRACTS), placeholder="All commodities")
    st.caption("All deals and companies are invented. Futures, spot prices and SOFR are real (EIA, Yahoo Finance, FRED).")


def keep(df: pd.DataFrame) -> pd.DataFrame:
    for column, chosen in (("book", book), ("commodity", commodity)):
        if chosen and column in df:
            df = df[df[column].isin(chosen)]
    return df


trades = store.trades_on(day)
now = daily[daily.day == day].iloc[0]
st.header(page)
if day > LAST_CURVE:
    st.warning("After 5 April 2024 only the nearest futures month is a real price. Later months keep the last real "
               "month-to-month steps and are marked DERIVED.")

if page == "Overview":
    a, b, c, d = st.columns(4)
    a.metric("Result so far", usd(now.total))
    b.metric("Money in the bank", usd(now.margin_cash + now.invoice_cash))
    c.metric("Open deals", len(trades))
    todo = settlement.exceptions(store, day)
    d.metric("Problems to fix today", len(todo))
    st.caption("The whole desk. The book and commodity filters do not apply on this page.")
    show_days = daily.assign(bank=daily.margin_cash + daily.invoice_cash)[["day", "total", "bank"]]
    long = show_days.rename(columns={"total": "Result so far", "bank": "Money in the bank"}).melt("day", var_name="line", value_name="usd")
    long["day"] = pd.to_datetime(long.day)
    chart = alt.Chart(long).mark_line(strokeWidth=2, interpolate="step-after").encode(
        x=alt.X("day:T", title=None), y=alt.Y("usd:Q", title="USD", axis=alt.Axis(format="~s")),
        color=alt.Color("line:N", title=None, legend=alt.Legend(orient="top"),
                        scale=alt.Scale(domain=["Result so far", "Money in the bank"], range=[BLUE, ORANGE])),
        tooltip=[alt.Tooltip("day:T"), "line", alt.Tooltip("usd:Q", format=",.0f")])
    marker = alt.Chart(pd.DataFrame({"day": [pd.Timestamp(day)]})).mark_rule(color=GREY, strokeDash=[4, 4]).encode(x="day:T")
    st.altair_chart(chart + marker, width="stretch")
    st.caption("Result so far = money in the bank + value of what is still open. The two lines meet when the last bill is paid. "
               "The dashed line is the day you chose.")
    st.subheader("Problems to fix today")
    show(todo, "worklist")

elif page == "Blotter":
    df = keep(pd.DataFrame(trades))
    st.caption("Open deals as the system knew them at the end of the chosen day, not as they are now.")
    cols = ["trade_id", "version", "status", "book", "counterparty", "deal_type", "side", "commodity", "location", "quantity",
            "unit", "trade_date", "delivery_month", "price_type", "fixed_price", "differential", "pricing_start", "pricing_end"]
    show(df[cols] if len(df) else df, "blotter", fixed_price="%.4f", differential="%.2f", version="%d")
    st.subheader("History of one deal")
    pick = st.selectbox("Deal", store.blotter().trade_id)
    show(store.history(pick)[["event_time", "action", "version", "prior_status", "new_status", "user", "reason"]], "history", version="%d")

elif page == "Market data":
    names = commodity or list(CONTRACTS)
    rows = [{"commodity": c, "month": m, "price": p.price, "per": CONTRACTS[c].unit, "quality": p.quality, "source": p.source}
            for c in names for m, p in market.curve(c, day).points.iterrows()]
    curve = pd.DataFrame(rows)
    st.caption("Each forward curve is that evening's price for each delivery month. It is a record of prices, not a forecast.")
    for unit, title, order, colors in (("BBL", "USD per barrel", ["WTI", "BRENT"], [BLUE, ORANGE]),
                                       ("GAL", "USD per gallon", ["RBOB", "ULSD"], [BLUE, ORANGE])):
        part = curve[curve.per == unit]
        if len(part):
            st.altair_chart(line(part, "month:O", "price:Q", title, "commodity:N",
                                 alt.Scale(domain=order, range=colors)),
                            width="stretch")
    count = curve.quality.value_counts()
    st.info("Data quality: " + ", ".join(f"{n} {q}" for q, n in count.items())
            + ". EXCHANGE is a real settlement. DERIVED is calculated from real prices.")
    show(curve, "curves", price="%.4f")

elif page == "Positions":
    exp = keep(risk.exposure(trades, market.settle, day)) if trades else pd.DataFrame()
    st.caption("Barrels that gain or lose when a price moves $1. Plus is long, minus is short.")
    if len(exp):
        net = risk.net_position(exp)
        st.altair_chart(alt.Chart(net).mark_bar(size=22).encode(
            x=alt.X("contract_month:O", title="Futures month"), y=alt.Y("NET:Q", title="Net barrels"),
            color=alt.condition("datum.NET > 0", alt.value(BLUE), alt.value(ORANGE)), column=alt.Column("commodity:N", title=None),
            tooltip=["book", "commodity", "contract_month", alt.Tooltip("NET:Q", format=",.0f")]).properties(width=170, height=220))
        show(net, "positions", **dict.fromkeys(["PHYSICAL", "PAPER", "NET"], "%,.0f"))
        st.subheader("Futures that would flatten each month")
        show(risk.hedge(net), "hedge", NET="%,.0f", left_over_bbl="%,.0f")
        st.subheader("Location positions")
        basis = exp[exp.kind == "BASIS"].groupby(["commodity", "bucket"], as_index=False).bbl.sum()
        show(basis.rename(columns={"bucket": "location"}), "location", bbl="%,.0f")
    else:
        st.info("No open price exposure for these filters.")

elif page == "Valuation":
    marks = keep(mark_book(trades, market, day)) if trades else pd.DataFrame()
    st.metric("Value of the open deals shown", usd(marks.value_usd.sum() if len(marks) else 0))
    st.caption("For futures the value is the margin already paid or received. For delivered deals it is the unpaid bill.")
    if len(marks):
        if (marks.quality == "ASSUMPTION").any():
            st.warning("Deals marked ASSUMPTION use an invented local premium, because no free public price exists.")
        show(marks[["trade_id", "status", "deal_type", "side", "commodity", "value_usd", "quality", "contract_price", "forward",
                    "basis_usd_bbl", "discount_factor", "contract_months", "book"]], "marks", contract_price="%.4f", forward="%.4f",
             basis_usd_bbl="%.3f", discount_factor="%.5f", value_usd="%,.0f")

elif page == "P&L":
    i = days.index(day)
    a, b = st.columns(2)
    a.metric("Total since the start", usd(now.total))
    b.metric("Change on the day", usd(now.total - daily.total.iloc[i - 1]) if i else "first day")
    if day > LAST_CURVE:
        st.info("The explanation by cause needs the full futures curve, so it covers 8 March to 5 April 2024. "
                "After that the desk total is on the Overview page.")
    else:
        h = keep(explain())
        h = h[(h["to"] <= day) & (h["from"] != h["to"])]
        if h.empty:
            st.info("8 March is the starting day. Choose a later day.")
        else:
            total = h[pnl.CAUSES + ["unexplained"]].sum().rename_axis("cause").reset_index(name="usd")
            total["cause"] = total.cause.str.replace("_", " ")
            st.altair_chart(alt.Chart(total).mark_bar(size=16).encode(
                y=alt.Y("cause:N", sort=None, title=None), x=alt.X("usd:Q", title="USD since 8 March", axis=alt.Axis(format="~s")),
                color=alt.condition("datum.usd > 0", alt.value(BLUE), alt.value(ORANGE)),
                tooltip=["cause", alt.Tooltip("usd:Q", format=",.0f")]).properties(height=230), width="stretch")
            st.caption(f"Largest unexplained amount on any deal and day shown: ${h.unexplained.abs().max():,.2f}")
            st.subheader("By deal, on the chosen day")
            show(h[h["to"] == day][["trade_id", "book", "commodity", *pnl.CAUSES, "actual", "unexplained"]], "pnl",
                 **dict.fromkeys([*pnl.CAUSES, "actual"], "%,.0f"), unexplained="%.2f")

elif page == "Risk and limits":
    if day > LAST_CURVE:
        st.info("VaR needs the full futures curve, so it stops on 5 April 2024.")
    else:
        sim, book_of = var_on(day)
        ids = [t for t in sim if not book or book_of[t] in book]
        total = sim[ids].sum(axis=1)
        a, b, c = st.columns(3)
        a.metric("99% VaR, one day", usd(var.var(total)))
        b.metric("97.5% expected shortfall", usd(var.es(total)))
        c.metric("Worst of the last 500 days", usd(total.min()))
        st.altair_chart(alt.Chart(pd.DataFrame({"usd": total.values})).mark_bar(color=BLUE).encode(
            x=alt.X("usd:Q", bin=alt.Bin(maxbins=50), title="Profit or loss if that day happened again tomorrow, USD"),
            y=alt.Y("count()", title="Days"), tooltip=["count()"])
            + alt.Chart(pd.DataFrame({"usd": [-var.var(total)]})).mark_rule(color=ORANGE, strokeWidth=2).encode(x="usd:Q"),
            width="stretch")
        st.caption("The orange line is the 99% VaR. The book filter works here. The commodity filter does not.")
    st.subheader("Limits on 8 March 2024")
    show(saved("stage4_limits")[["description", "value", "limit", "unit", "used_pct", "status"]], "limits", value="%,.0f",
         limit="%,.0f", used_pct="%.0f")
    left, right = st.columns(2)
    with left:
        st.subheader("Stress tests on 8 March 2024")
        show(saved("stage4_stress")[["scenario", "kind", "book_today"]], "stress", book_today="%,.0f")
    with right:
        st.subheader("Credit on 8 March 2024")
        show(saved("stage4_credit"), "credit", **dict.fromkeys(["today", "peak_pfe95", "limit", "used_pct", "cva"], "%,.0f"))

elif page == "Refinery hedge":
    st.caption("A refinery buys three barrels of crude and sells two of gasoline and one of diesel. Real prices, 2006 to 2024. "
               "The date and filters do not apply here.")
    eff = saved("stage4_refinery").set_index("hedge")
    a, b = st.columns(2)
    a.metric("Variance removed by the 3-2-1 hedge", f"{eff.variance_removed['3-2-1 futures']:.0%}")
    b.metric("Variance removed by hedging only the crude", f"{eff.variance_removed.iloc[-1]:.0%}", help="Below zero means the risk went up.")
    m = saved("stage4_refinery_months")
    long = m.rename(columns={"surprise": "No hedge", "left_3_2_1": "3-2-1 hedge"}).melt(
        "month", ["No hedge", "3-2-1 hedge"], var_name="line", value_name="usd_per_bbl")
    long["month"] = pd.to_datetime(long.month)
    st.altair_chart(alt.Chart(long).mark_line(strokeWidth=1.5).encode(
        x=alt.X("month:T", title=None), y=alt.Y("usd_per_bbl:Q", title="Margin surprise, USD per barrel"),
        color=alt.Color("line:N", title=None, legend=alt.Legend(orient="top"),
                        scale=alt.Scale(domain=["No hedge", "3-2-1 hedge"], range=[ORANGE, BLUE])),
        tooltip=[alt.Tooltip("month:T", format="%b %Y"), "line", alt.Tooltip("usd_per_bbl:Q", format=".2f")]), width="stretch")
    show(eff.reset_index(), "refinery", std="%.2f", worst_month="%.2f", variance_removed="percent")
    show(m, "refinery_months")

else:
    side = store.blotter()[["trade_id", "book", "commodity"]]
    a, b, c = st.columns(3)
    a.metric("Delivered, not yet paid", usd(now.delivered_unpaid))
    b.metric("Margin cash so far", usd(now.margin_cash))
    c.metric("Invoice cash so far", usd(now.invoice_cash))
    st.subheader("Problems to fix today")
    show(keep(settlement.exceptions(store, day).merge(side)), "problems")
    st.subheader("Deliveries")
    d = settlement.table(store, "deliveries").merge(side)
    show(keep(d[d.recorded_on <= day])[["trade_id", "kind", "recorded_on", "delivery_date", "loaded_bbl", "outturn_bbl", "pay_bbl",
                                        "note"]], "deliveries", **dict.fromkeys(["loaded_bbl", "outturn_bbl", "pay_bbl"], "%,.0f"))
    st.subheader("Invoices")
    i = settlement.table(store, "invoices").merge(side)
    show(keep(i[i.issued_on <= day])[["invoice_id", "trade_id", "kind", "issued_on", "due_on", "quantity", "unit", "price", "amount_usd",
                                      "status", "note", "replaces"]], "invoices", price="%.4f", quantity="%,.0f", amount_usd="%,.2f")
    st.subheader("Invoices against the bank")
    show(keep(settlement.reconcile(store, day).merge(side)).drop(columns=["book", "commodity"]), "reconciliation",
         **dict.fromkeys(["invoiced_usd", "bank_usd", "open_usd"], "%,.2f"))
    st.caption("Plus means they pay us. Minus means we pay them.")
