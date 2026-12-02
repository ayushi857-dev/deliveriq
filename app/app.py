"""
DeliverIQ — AI-powered food delivery intelligence.
Run from project root:  streamlit run app/app.py
"""
import json
import sys
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import shap
import streamlit as st
import streamlit.components.v1 as components

ROOT = Path(__file__).resolve().parents[1]
sys.path.append(str(ROOT / "src"))
sys.path.append(str(Path(__file__).resolve().parent))
from features import CATEGORICAL, FEATURES, PRETTY, TARGET  # noqa: E402
from styles import CSS, HERO_SVG, kpi_html  # noqa: E402

st.set_page_config(page_title="DeliverIQ · AI Delivery Intelligence", page_icon="🛵",
                   layout="wide", initial_sidebar_state="collapsed")

# ------------------------------------------------------------------ helpers
ACCENT, ACCENT2, COOL, MINT, PINK = "#FF6B3D", "#FFB547", "#5B8CFF", "#2ED3A0", "#FF3D6E"
SEQ = ["#1B1F3B", "#3B2A5A", "#7A2E5E", "#C2405A", "#FF6B3D", "#FFB547"]
TRAFFIC_ORDER = ["Low", "Medium", "High", "Jam"]
WEATHER_ORDER = ["Sunny", "Cloudy", "Windy", "Fog", "Sandstorms", "Stormy"]


def html(s: str):
    """Render HTML safely — strip indentation so Markdown never shows it as a code block."""
    st.markdown("\n".join(line.strip() for line in s.splitlines()), unsafe_allow_html=True)


def section(title: str, sub: str = ""):
    html(f'<div class="section-title"><div class="bar"></div><h3>{title}</h3></div>'
         + (f'<p class="section-sub">{sub}</p>' if sub else ""))


def insight(text: str):
    html(f'<div class="insight">💡 {text}</div>')


def style_fig(fig, h=380, legend=True):
    fig.update_layout(
        template="plotly_dark", height=h, paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Inter, system-ui, Segoe UI, sans-serif", color="#C3C7DA", size=12),
        margin=dict(l=10, r=10, t=70, b=10),
        title_font=dict(family="Space Grotesk, Inter, system-ui, sans-serif", size=16, color="#fff"), title_y=.97,
        hoverlabel=dict(bgcolor="#1B1F33", bordercolor="#FF6B3D", font_family="Inter"),
        showlegend=legend, legend=dict(orientation="h", y=1.0, yanchor="bottom", x=1, xanchor="right", bgcolor="rgba(0,0,0,0)"),
        transition=dict(duration=600, easing="cubic-in-out"),
    )
    fig.update_traces(cliponaxis=False, selector=dict(type="bar"))
    fig.update_xaxes(gridcolor="rgba(255,255,255,.06)", zeroline=False)
    fig.update_yaxes(gridcolor="rgba(255,255,255,.06)", zeroline=False)
    return fig


@st.cache_data
def load_data():
    return pd.read_csv(ROOT / "data" / "processed" / "cleaned_food_delivery.csv")


@st.cache_resource
def load_model():
    model = joblib.load(ROOT / "models" / "best_model.joblib")
    explainer = shap.TreeExplainer(model.named_steps["model"])
    metrics = json.load(open(ROOT / "models" / "metrics.json"))
    imp = pd.read_csv(ROOT / "models" / "feature_importance.csv")
    preds = pd.read_csv(ROOT / "models" / "test_predictions.csv")
    return model, explainer, metrics, imp, preds


def explain_row(model, explainer, row: pd.DataFrame):
    prep = model.named_steps["prep"]
    Xt = prep.transform(row)
    sv = explainer.shap_values(Xt)[0]
    names = prep.get_feature_names_out()
    agg = {}
    for i, n in enumerate(names):
        base = next((c for c in CATEGORICAL if n.startswith(c + "_")), n)
        agg[base] = agg.get(base, 0) + sv[i]
    base_val = float(np.ravel(explainer.expected_value)[0])
    return base_val, pd.Series(agg).sort_values(key=np.abs, ascending=False)


df = load_data()
model, explainer, metrics, imp, preds = load_model()
best = metrics["results"][metrics["best_model"]]
html(CSS)

# ------------------------------------------------------------------ hero
html(f"""
<div class="hero">
  <div>
    <span class="badge"><span class="dot"></span> Live ML model · {metrics['best_model']}</span>
    <h1>Predict every delivery<br><span class="grad">before it happens.</span></h1>
    <p class="lead">DeliverIQ turns {len(df):,} food orders into decisions — an analytics cockpit plus a
    gradient-boosted model that forecasts delivery time within <b>±{best['MAE']:.1f} min</b> and explains <i>why</i>.</p>
    <div class="chips">
      <span class="chip">⚡ LightGBM</span><span class="chip">🧠 SHAP explainability</span>
      <span class="chip">📍 Geo features</span><span class="chip">📊 Plotly</span><span class="chip">🎈 Streamlit</span>
    </div>
  </div>
  <div>{HERO_SVG}</div>
</div>
""")

components.html(kpi_html([
    {"icon": "📦", "value": len(df), "label": "Orders analysed", "delta": f"{df['City'].nunique()} cities"},
    {"icon": "⏱️", "value": df[TARGET].mean(), "dec": 1, "suffix": "min", "label": "Avg delivery time",
     "delta": f"median {df[TARGET].median():.0f} min"},
    {"icon": "🎯", "value": best["MAE"], "dec": 2, "suffix": "min", "label": "Model error (MAE)",
     "delta": f"R² = {best['R2']:.3f}"},
    {"icon": "✅", "value": best["Within_5min_%"], "dec": 1, "suffix": "%", "label": "Predictions within ±5 min",
     "delta": "on unseen test orders"},
]), height=178)

tabs = st.tabs(["🏠  Overview", "🔍  Explore", "⚡  Predict ETA", "🧠  Model Lab", "📘  About"])

# ================================================================== OVERVIEW
with tabs[0]:
    section("When India orders", "Order volume and delivery time across the day")
    by_hour = df.groupby("order_hour").agg(orders=(TARGET, "size"), avg_time=(TARGET, "mean")).reset_index()
    fig = go.Figure()
    fig.add_bar(x=by_hour["order_hour"], y=by_hour["orders"], name="Orders",
                marker=dict(color=by_hour["orders"], colorscale=SEQ, line_width=0), opacity=.9)
    fig.add_scatter(x=by_hour["order_hour"], y=by_hour["avg_time"], name="Avg time (min)", yaxis="y2",
                    mode="lines+markers", line=dict(color=MINT, width=3, shape="spline"),
                    marker=dict(size=8, line=dict(color="#0B0D17", width=2)))
    fig.update_layout(yaxis2=dict(overlaying="y", side="right", showgrid=False, title="min"),
                      xaxis=dict(title="Hour of day", dtick=1), yaxis=dict(title="Orders"), bargap=.25)
    st.plotly_chart(style_fig(fig, 400), use_container_width=True)
    peak = by_hour.loc[by_hour["orders"].idxmax()]
    insight(f"Demand peaks at <b>{int(peak.order_hour)}:00</b> with {int(peak.orders):,} orders. "
            f"Lunch and dinner rushes also add a few minutes to every delivery, because traffic builds up at those hours.")

    c1, c2 = st.columns(2)
    with c1:
        section("Traffic × Weather", "Avg minutes per delivery")
        pv = df.pivot_table(index="Weather_conditions", columns="Road_traffic_density", values=TARGET, aggfunc="mean")
        pv = pv.reindex(index=[w for w in WEATHER_ORDER if w in pv.index], columns=TRAFFIC_ORDER)
        fig = px.imshow(pv.round(1), text_auto=True, color_continuous_scale=SEQ, aspect="auto",
                        labels=dict(color="min", x="Traffic", y="Weather"))
        fig.update_traces(textfont=dict(color="#fff", size=13))
        st.plotly_chart(style_fig(fig, 380, False), use_container_width=True)
    with c2:
        section("Delivery time distribution", "How long customers actually wait")
        fig = px.histogram(df, x=TARGET, nbins=40, color_discrete_sequence=[ACCENT])
        fig.update_traces(marker_line_width=0, opacity=.9)
        fig.add_vline(x=df[TARGET].mean(), line_dash="dash", line_color=ACCENT2,
                      annotation_text=f"mean {df[TARGET].mean():.1f}", annotation_font_color=ACCENT2)
        fig.update_layout(xaxis_title="Minutes", yaxis_title="Orders", bargap=.06)
        st.plotly_chart(style_fig(fig, 380, False), use_container_width=True)

    worst = pv.stack().idxmax()
    insight(f"The worst combination is <b>{worst[0]} + {worst[1]} traffic</b> at "
            f"<b>{pv.stack().max():.1f} min</b>, versus {pv.stack().min():.1f} min in the best case.")

    section("City pulse", "Restaurant locations, coloured by average delivery time")
    city = df.groupby(["City", "City_type"]).agg(
        lat=("Restaurant_latitude", "mean"), lon=("Restaurant_longitude", "mean"),
        orders=(TARGET, "size"), avg_time=(TARGET, "mean")).reset_index()
    c1, c2 = st.columns([1.5, 1])
    with c1:
        fig = px.scatter_map(city, lat="lat", lon="lon", size="orders", color="avg_time", hover_name="City",
                             color_continuous_scale=SEQ, size_max=45, zoom=3.6, center=dict(lat=21.5, lon=78.5),
                             map_style="carto-darkmatter", hover_data={"lat": False, "lon": False, "orders": ":,"})
        st.plotly_chart(style_fig(fig, 430, False), use_container_width=True)
    with c2:
        cs = city.sort_values("avg_time")
        fig = px.bar(cs, x="avg_time", y="City", orientation="h", color="City_type", text=cs["avg_time"].round(1),
                     color_discrete_sequence=[COOL, ACCENT, ACCENT2])
        fig.update_traces(textposition="outside", marker_line_width=0)
        fig.update_layout(xaxis_title="Avg minutes", yaxis_title="", legend_title="")
        st.plotly_chart(style_fig(fig, 430), use_container_width=True)

# ================================================================== EXPLORE
with tabs[1]:
    section("Slice the data", "Filters update every chart below")
    f1, f2, f3, f4 = st.columns(4)
    cities = f1.multiselect("City", sorted(df["City"].unique()), placeholder="All cities")
    weather = f2.multiselect("Weather", WEATHER_ORDER, placeholder="All weather")
    traffic = f3.multiselect("Traffic", TRAFFIC_ORDER, placeholder="All traffic")
    vehicles = f4.multiselect("Vehicle", sorted(df["Type_of_vehicle"].unique()), placeholder="All vehicles")
    d = df.copy()
    for col, sel in [("City", cities), ("Weather_conditions", weather),
                     ("Road_traffic_density", traffic), ("Type_of_vehicle", vehicles)]:
        if sel:
            d = d[d[col].isin(sel)]

    if d.empty:
        st.warning("No orders match these filters. Try removing one.")
    else:
        m1, m2, m3, m4 = st.columns(4)
        m1.metric("Orders", f"{len(d):,}", f"{len(d)/len(df)*100:.0f}% of total", delta_color="off")
        m2.metric("Avg time", f"{d[TARGET].mean():.1f} min", f"{d[TARGET].mean()-df[TARGET].mean():+.1f} vs all",
                  delta_color="inverse")
        m3.metric("Avg distance", f"{d['distance_km'].mean():.1f} km")
        m4.metric("Avg rider rating", f"{d['Delivery_person_Ratings'].mean():.2f} ★")

        c1, c2 = st.columns(2)
        with c1:
            s = d.sample(min(2500, len(d)), random_state=1)
            fig = px.scatter(s, x="distance_km", y=TARGET, color="Road_traffic_density", opacity=.6,
                             category_orders={"Road_traffic_density": TRAFFIC_ORDER},
                             color_discrete_sequence=[MINT, COOL, ACCENT2, PINK],
                             title="Distance vs delivery time", labels={"distance_km": "Distance (km)", TARGET: "Minutes",
                                                                        "Road_traffic_density": "Traffic"})
            fig.update_traces(marker=dict(size=6, line_width=0))
            st.plotly_chart(style_fig(fig, 420), use_container_width=True)
        with c2:
            fig = px.box(d, x="Type_of_vehicle", y=TARGET, color="Type_of_vehicle", points=False,
                         color_discrete_sequence=[ACCENT, COOL, MINT, ACCENT2], title="Vehicle type vs time",
                         labels={"Type_of_vehicle": "", TARGET: "Minutes"})
            st.plotly_chart(style_fig(fig, 420, False), use_container_width=True)

        c1, c2, c3 = st.columns(3)
        with c1:
            g = d.groupby("multiple_deliveries")[TARGET].mean().reset_index()
            fig = px.bar(g, x="multiple_deliveries", y=TARGET, text=g[TARGET].round(1), title="Stacked orders slow riders",
                         color_discrete_sequence=[ACCENT], labels={"multiple_deliveries": "Extra orders on trip", TARGET: "Minutes"})
            fig.update_traces(textposition="outside", marker_line_width=0)
            st.plotly_chart(style_fig(fig, 340, False), use_container_width=True)
        with c2:
            d2 = d.assign(rating_band=pd.cut(d["Delivery_person_Ratings"], [0, 4, 4.5, 4.8, 5.01],
                                             labels=["<4.0", "4.0–4.5", "4.5–4.8", "4.8+"]))
            g = d2.groupby("rating_band", observed=True)[TARGET].mean().reset_index()
            fig = px.bar(g, x="rating_band", y=TARGET, text=g[TARGET].round(1), title="Better-rated riders are faster",
                         color_discrete_sequence=[COOL], labels={"rating_band": "Rider rating", TARGET: "Minutes"})
            fig.update_traces(textposition="outside", marker_line_width=0)
            st.plotly_chart(style_fig(fig, 340, False), use_container_width=True)
        with c3:
            g = d.groupby("Festival")[TARGET].mean().reset_index()
            fig = go.Figure(go.Pie(labels=g["Festival"].map({"No": "Normal day", "Yes": "Festival"}), values=g[TARGET],
                                   hole=.62, marker=dict(colors=[COOL, ACCENT]), textinfo="label+value",
                                   texttemplate="%{label}<br>%{value:.1f} min"))
            fig.update_layout(title="Festival rush impact")
            st.plotly_chart(style_fig(fig, 340, False), use_container_width=True)

        with st.expander("🔎 View filtered data"):
            st.dataframe(d.head(500), use_container_width=True, hide_index=True)
            st.download_button("⬇️ Download filtered CSV", d.to_csv(index=False).encode(), "deliveriq_filtered.csv",
                               "text/csv")

# ================================================================== PREDICT
with tabs[2]:
    section("Predict a delivery", "Set up an order and the model returns an ETA, a range, and the reasons behind it")
    left, right = st.columns([1, 1.25], gap="large")
    with left:
        with st.form("predict"):
            a, b = st.columns(2)
            distance = a.slider("📍 Distance (km)", 0.5, 22.0, 6.0, 0.5)
            hour = b.slider("🕐 Order hour", 8, 23, 20)
            a, b = st.columns(2)
            traffic_in = a.select_slider("🚦 Traffic", TRAFFIC_ORDER, value="High")
            weather_in = b.selectbox("🌦️ Weather", WEATHER_ORDER, index=1)
            a, b = st.columns(2)
            vehicle_in = a.selectbox("🛵 Vehicle", ["motorcycle", "scooter", "electric_scooter", "bicycle"])
            order_in = b.selectbox("🍱 Order type", ["Meal", "Snack", "Drinks", "Buffet"])
            a, b = st.columns(2)
            rating_in = a.slider("⭐ Rider rating", 2.5, 5.0, 4.6, 0.1)
            age_in = b.slider("👤 Rider age", 20, 39, 27)
            a, b = st.columns(2)
            multi_in = a.select_slider("📦 Extra orders on trip", [0, 1, 2, 3], value=1)
            vcond_in = b.select_slider("🔧 Vehicle condition", [0, 1, 2, 3], value=2)
            a, b = st.columns(2)
            city_in = a.selectbox("🏙️ City type", ["Metropolitian", "Urban", "Semi-Urban"])
            day_in = b.selectbox("📅 Day", ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"], index=4)
            festival_in = st.toggle("🎉 Festival day")
            go_btn = st.form_submit_button("⚡ Predict delivery time")

    dow = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"].index(day_in)
    row = pd.DataFrame([{
        "Delivery_person_Age": age_in, "Delivery_person_Ratings": rating_in, "Vehicle_condition": vcond_in,
        "multiple_deliveries": multi_in, "distance_km": distance, "order_hour": hour, "pickup_wait_min": 10,
        "day_of_week": dow, "is_weekend": int(dow >= 5), "is_peak_hour": int(hour in (12, 13, 19, 20, 21)),
        "Weather_conditions": weather_in, "Road_traffic_density": traffic_in, "Type_of_order": order_in,
        "Type_of_vehicle": vehicle_in, "Festival": "Yes" if festival_in else "No", "City_type": city_in,
    }])[FEATURES]
    eta = float(model.predict(row)[0])
    rmse = best["RMSE"]
    base_val, contrib = explain_row(model, explainer, row)

    with right:
        if eta <= 22:
            tag, color, bg = "🟢 Express", MINT, "rgba(46,211,160,.12)"
        elif eta <= 32:
            tag, color, bg = "🟡 On track", ACCENT2, "rgba(255,181,71,.12)"
        else:
            tag, color, bg = "🔴 Delay risk", PINK, "rgba(255,61,110,.12)"
        html(f"""
        <div class="eta-card">
          <div class="eta-label">Estimated delivery time</div>
          <div class="eta-value">{eta:.0f}<span> min</span></div>
          <div class="eta-range">Likely between <b>{max(eta-rmse,5):.0f}</b> and <b>{eta+rmse:.0f}</b> minutes</div>
          <div class="pill" style="color:{color};background:{bg};border:1px solid {color}55">{tag}</div>
        </div>""")

        fig = go.Figure(go.Indicator(
            mode="gauge+number+delta", value=eta, number=dict(suffix=" min", font=dict(size=34, family="Space Grotesk, Inter, system-ui, sans-serif", color="#fff")),
            delta=dict(reference=df[TARGET].mean(), increasing=dict(color=PINK), decreasing=dict(color=MINT),
                       suffix=" vs avg"),
            gauge=dict(axis=dict(range=[10, 60], tickcolor="#666"), bar=dict(color=ACCENT, thickness=.28),
                       bgcolor="rgba(255,255,255,.04)", borderwidth=0,
                       steps=[dict(range=[10, 22], color="rgba(46,211,160,.18)"),
                              dict(range=[22, 32], color="rgba(255,181,71,.16)"),
                              dict(range=[32, 60], color="rgba(255,61,110,.16)")],
                       threshold=dict(line=dict(color="#fff", width=3), value=df[TARGET].mean()))))
        st.plotly_chart(style_fig(fig, 270, False), use_container_width=True)

    section("Why this ETA?", "SHAP shows how many minutes each factor added or saved, compared with an average order")
    top = contrib.head(9)
    other = contrib.iloc[9:].sum()
    labels = [PRETTY.get(k, k) for k in top.index] + (["Other factors"] if len(contrib) > 9 else [])
    vals = list(top.values) + ([other] if len(contrib) > 9 else [])
    fig = go.Figure(go.Waterfall(
        orientation="h", measure=["absolute"] + ["relative"] * len(vals) + ["total"],
        y=["Average order"] + labels + ["Your ETA"], x=[base_val] + vals + [0],
        text=[f"{base_val:.1f}"] + [f"{v:+.1f}" for v in vals] + [f"{eta:.1f}"], textposition="outside",
        increasing=dict(marker=dict(color=PINK)), decreasing=dict(marker=dict(color=MINT)),
        totals=dict(marker=dict(color=ACCENT)), connector=dict(line=dict(color="rgba(255,255,255,.15)"))))
    cum = np.cumsum([base_val] + vals)
    lo, hi = min(cum.min(), eta) - 3, max(cum.max(), eta) + 3
    fig.update_layout(yaxis=dict(autorange="reversed"), xaxis=dict(title="Minutes", range=[lo, hi]))
    st.plotly_chart(style_fig(fig, 460, False), use_container_width=True)
    up, down = contrib.idxmax(), contrib.idxmin()
    insight(f"<b>{PRETTY.get(up, up)}</b> adds the most time here (<b>{contrib.max():+.1f} min</b>), and "
            f"<b>{PRETTY.get(down, down)}</b> saves the most (<b>{contrib.min():+.1f} min</b>).")

    section("What-if simulator", "How the ETA changes with distance under each traffic level, keeping your other inputs")
    dist_grid = np.linspace(0.5, 22, 30)
    sims = []
    for t in TRAFFIC_ORDER:
        g = pd.concat([row] * len(dist_grid), ignore_index=True)
        g["distance_km"], g["Road_traffic_density"] = dist_grid, t
        sims.append(pd.DataFrame({"distance": dist_grid, "eta": model.predict(g[FEATURES]), "Traffic": t}))
    sims = pd.concat(sims)
    fig = px.line(sims, x="distance", y="eta", color="Traffic", color_discrete_sequence=[MINT, COOL, ACCENT2, PINK],
                  labels={"distance": "Distance (km)", "eta": "Predicted minutes"}, line_shape="spline")
    fig.update_traces(line_width=3)
    fig.add_scatter(x=[distance], y=[eta], mode="markers", name="Your order",
                    marker=dict(size=16, color="#fff", line=dict(color=ACCENT, width=4), symbol="star"))
    st.plotly_chart(style_fig(fig, 400), use_container_width=True)

# ================================================================== MODEL LAB
with tabs[3]:
    section("Model leaderboard", "All models use the same 80/20 split, scored with 5-fold CV (3-fold during tuning). Lower error is better.")
    res = pd.DataFrame(metrics["results"]).T.reset_index().rename(columns={"index": "Model"})
    res = res.sort_values("MAE")
    c1, c2 = st.columns([1.2, 1])
    with c1:
        fig = go.Figure()
        fig.add_bar(y=res["Model"], x=res["MAE"], orientation="h", name="MAE",
                    marker=dict(color=[ACCENT if m == metrics["best_model"] else "rgba(255,255,255,.18)" for m in res["Model"]]),
                    text=res["MAE"].map("{:.2f} min".format), textposition="outside")
        fig.update_layout(title="Mean absolute error (min)", yaxis=dict(autorange="reversed"),
                          xaxis=dict(title="", range=[0, res["MAE"].max() * 1.25]))
        st.plotly_chart(style_fig(fig, 340, False), use_container_width=True)
    with c2:
        st.dataframe(res[["Model", "MAE", "RMSE", "R2", "Within_5min_%", "CV_MAE"]].style.format(
            {"MAE": "{:.2f}", "RMSE": "{:.2f}", "R2": "{:.3f}", "Within_5min_%": "{:.1f}%", "CV_MAE": "{:.2f}"}
        ).highlight_min(subset=["MAE", "RMSE", "CV_MAE"], color="#5a2a1f").highlight_max(
            subset=["R2", "Within_5min_%"], color="#1f4a3c"),
            use_container_width=True, hide_index=True, height=200)
        lin = metrics["results"]["Linear Regression"]["MAE"]
        insight(f"<b>{metrics['best_model']}</b> wins. It has <b>{(1-best['MAE']/lin)*100:.0f}% lower error</b> than "
                f"the linear baseline because it picks up interactions such as traffic × distance and bad weather × bicycle.")

    c1, c2 = st.columns(2)
    with c1:
        section("What drives delivery time", "Global SHAP importance (mean |impact| in minutes)")
        im = imp.head(12).iloc[::-1]
        fig = go.Figure(go.Bar(x=im["mean_abs_shap"], y=im["feature"].map(lambda k: PRETTY.get(k, k)), orientation="h",
                               marker=dict(color=im["mean_abs_shap"], colorscale=SEQ, line_width=0),
                               text=im["mean_abs_shap"].round(2), textposition="outside"))
        fig.update_layout(xaxis=dict(title="Avg minutes of impact", range=[0, im["mean_abs_shap"].max() * 1.18]))
        st.plotly_chart(style_fig(fig, 460, False), use_container_width=True)
    with c2:
        section("Predicted vs actual", "Test orders the model never saw. Points near the line are accurate.")
        s = preds.sample(min(1500, len(preds)), random_state=0)
        s = s.assign(error=(s["predicted"] - s["actual"]).abs())
        fig = px.scatter(s, x="actual", y="predicted", color="error", color_continuous_scale=[MINT, ACCENT2, PINK],
                         opacity=.7, labels={"actual": "Actual (min)", "predicted": "Predicted (min)", "error": "|error|"})
        fig.add_shape(type="line", x0=10, y0=10, x1=60, y1=60, line=dict(color="#fff", dash="dash", width=1.5))
        fig.update_traces(marker=dict(size=6, line_width=0), selector=dict(mode="markers"))
        st.plotly_chart(style_fig(fig, 460, False), use_container_width=True)

    section("Error analysis", "Residual distribution and error by traffic level")
    preds["residual"] = preds["predicted"] - preds["actual"]
    c1, c2 = st.columns(2)
    with c1:
        fig = px.histogram(preds, x="residual", nbins=50, color_discrete_sequence=[COOL])
        fig.add_vline(x=0, line_color="#fff", line_dash="dash")
        fig.update_traces(marker_line_width=0)
        fig.update_layout(xaxis_title="Predicted − actual (min)", yaxis_title="Orders", bargap=.05)
        st.plotly_chart(style_fig(fig, 340, False), use_container_width=True)
    with c2:
        e = preds.assign(abs_err=preds["residual"].abs()).groupby("Road_traffic_density")["abs_err"].mean() \
            .reindex(TRAFFIC_ORDER).reset_index()
        fig = px.bar(e, x="Road_traffic_density", y="abs_err", text=e["abs_err"].round(2),
                     color_discrete_sequence=[ACCENT2], labels={"Road_traffic_density": "Traffic", "abs_err": "MAE (min)"})
        fig.update_traces(textposition="outside", marker_line_width=0)
        st.plotly_chart(style_fig(fig, 340, False), use_container_width=True)

    with st.expander("⚙️ Best hyperparameters"):
        st.json(metrics["best_params"])

# ================================================================== ABOUT
with tabs[4]:
    section("How DeliverIQ works", "From raw orders to an explainable ETA")
    html("""
    <div class="steps">
      <div class="glass step"><div class="ico">🗂️</div><h4>Ingest & clean</h4><p>Fix types, trim strings, drop invalid ratings and ages</p></div>
      <div class="glass step"><div class="ico">🧪</div><h4>Engineer</h4><p>Haversine distance, peak hour, weekend, pickup wait</p></div>
      <div class="glass step"><div class="ico">🏋️</div><h4>Train & tune</h4><p>4 models, 5-fold CV, randomized hyper-parameter search</p></div>
      <div class="glass step"><div class="ico">🔍</div><h4>Explain</h4><p>SHAP values: global drivers + per-order reasons</p></div>
      <div class="glass step"><div class="ico">🚀</div><h4>Serve</h4><p>Cached sklearn pipeline in an interactive Streamlit app</p></div>
    </div>""")
    c1, c2 = st.columns(2)
    with c1:
        html(f"""
        <div class="glass" style="margin-top:1rem">
          <h4 style="margin-top:0;color:#fff">🎯 Problem</h4>
          <p style="color:#C3C7DA;line-height:1.65">Food delivery platforms promise an ETA the moment you order. If it's too optimistic, customers
          get frustrated; too pessimistic, they cancel. DeliverIQ predicts delivery time from order, rider, route and
          environment features. It reaches an MAE of <b>{best['MAE']:.2f} min</b> and gets <b>{best['Within_5min_%']:.0f}%</b> of orders within ±5 minutes.</p>
        </div>""")
    with c2:
        html("""
        <div class="glass" style="margin-top:1rem">
          <h4 style="margin-top:0;color:#fff">🧰 Tech stack</h4>
          <div class="chips">
            <span class="chip">Python</span><span class="chip">pandas</span><span class="chip">NumPy</span>
            <span class="chip">scikit-learn</span><span class="chip">LightGBM</span><span class="chip">SHAP</span>
            <span class="chip">Plotly</span><span class="chip">Streamlit</span><span class="chip">joblib</span>
          </div>
          <p style="color:#9AA0B8;font-size:.88rem;margin-top:1rem">Dataset: 12,000 orders across 10 Indian cities
          (synthetic, generated to mirror the public Food Delivery dataset schema).</p>
        </div>""")

html("""<div class="footer">Built with ❤️ by <b>Ayushi Shukla</b> · AI & ML Internship Capstone ·
<a href="https://github.com/" target="_blank">GitHub</a></div>""")
