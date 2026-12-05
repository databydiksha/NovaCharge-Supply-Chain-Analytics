import os
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.tri as mtri
from matplotlib import font_manager
from matplotlib.colors import ListedColormap, LinearSegmentedColormap
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch, Circle, Patch
from scipy.optimize import linprog
from scipy.stats import norm

os.makedirs("charts", exist_ok=True)
pd.set_option("display.float_format", lambda v: f"{v:,.2f}")

BLUE, ORANGE, AQUA, YELLOW = "#257de0", "#f47230", "#00b894", "#f2a600"
MAGENTA, GREEN, VIOLET, RED = "#ee7fac", "#008a17", "#6a4ce2", "#ec4647"
GOOD, WARN, SERIOUS, CRIT = "#0aac23", "#fbb315", "#f18a59", "#dc3c3d"
INK, INK2, GRID, MUTED = "#191919", "#666666", "#ececec", "#c4c4c4"
BLUES = LinearSegmentedColormap.from_list("blues", ["#eef5fe", "#9dc8f7", "#338ced", "#1757ac", "#0e3d7e"])

installed = {f.name for f in font_manager.fontManager.ttflist}
plt.rcParams.update({
    "font.family": "Inter" if "Inter" in installed else "DejaVu Sans",
    "font.size": 10, "text.color": INK,
    "axes.spines.top": False, "axes.spines.right": False,
    "axes.edgecolor": "#cfcfcf", "axes.linewidth": 0.8,
    "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.8, "axes.axisbelow": True,
    "axes.labelcolor": INK2, "xtick.color": INK2, "ytick.color": INK2,
    "xtick.major.size": 0, "ytick.major.size": 0,
    "legend.frameon": False, "figure.dpi": 110, "savefig.dpi": 220,
})


def titles(fig, title, subtitle=None, note=None):
    fig.text(0.012, 1.0, title, fontsize=14.5, fontweight="bold", va="bottom", ha="left")
    if subtitle:
        fig.text(0.012, 0.985, subtitle, fontsize=10.5, color=INK2, va="top", ha="left")
    if note:
        fig.text(0.012, -0.01, note, fontsize=8.5, color=INK2, va="top", ha="left")


def save(fig, name):
    fig.savefig(f"charts/{name}.png", bbox_inches="tight", facecolor="white", pad_inches=0.25)
    plt.show()


def rupees(v, unit="cr"):
    return f"₹{v:,.1f} {unit}" if unit else f"₹{v:,.0f}"

plants = ["Pune", "Chennai"]
regions = ["North", "South", "East"]
ship_cost = pd.DataFrame([[420, 380, 560], [610, 150, 390]], index=plants, columns=regions)
capacity = pd.Series({"Pune": 8000, "Chennai": 6000})
demand = pd.Series({"North": 5000, "South": 4000, "East": 3000})

sites = pd.DataFrame({"fixed_cost_cr": [4.2, 5.0, 3.6],
                      "delivery_days": [2.1, 1.6, 2.8],
                      "carbon_index": [100, 90, 120]},
                     index=["Nagpur", "Hyderabad", "Kolkata"])

suppliers = pd.DataFrame({"country": ["South Korea", "China", "China", "India"],
                          "share": [0.25, 0.40, 0.25, 0.10],
                          "cost_index": [115, 100, 98, 125],
                          "otif": [0.96, 0.73, 0.85, 0.90],
                          "lead_days": [21, 28, 30, 7]},
                         index=["K", "C1", "C2", "I"])

revenue_cr = 1850
gross_margin_now, gross_margin_before = 0.17, 0.21
cogs_cr = revenue_cr * (1 - gross_margin_now)
dio, dso, dpo = 78, 71, 45
mape, stockout, otif_now = 0.34, 0.11, 0.82
outage_days, outage_loss_cr = 9, 60
print(ship_cost, "\n")
print(suppliers)

revenue_per_day = revenue_cr / 365
cogs_per_day = cogs_cr / 365
loss_per_outage_day = outage_loss_cr / outage_days
chennai_share = capacity["Chennai"] / capacity.sum()

margin_lost_cr = (gross_margin_before - gross_margin_now) * revenue_cr
usd_imports_cr = 800 * 0.80
fx_hit_cr = usd_imports_cr * 0.06
fx_hit_pts = fx_hit_cr / revenue_cr * 100

print(f"Average revenue per day: ₹{revenue_per_day:.2f} cr")
print(f"Lost sales per day of the Chennai stop: ₹{loss_per_outage_day:.2f} cr")
print(f"A Chennai-only stop cost {loss_per_outage_day / (revenue_per_day * chennai_share):.1f}x the plant's normal daily sales")
print(f"Margin lost (4 points): ₹{margin_lost_cr:.0f} cr a year")
print(f"Rupee fall of 6% on ₹{usd_imports_cr:.0f} cr dollar imports: ₹{fx_hit_cr:.1f} cr = {fx_hit_pts:.1f} margin points")

steps = [("Gross margin\ntwo years ago", 21.0, "total"),
         ("Rupee fall (6% on\nunhedged imports)", -fx_hit_pts, "down"),
         ("Expedited freight, rework\nand write-offs", -(4 - fx_hit_pts), "down"),
         ("FY2026 gross\nmargin", 17.0, "total")]
fig, ax = plt.subplots(figsize=(9, 4.6))
running = 0
for i, (label, val, kind) in enumerate(steps):
    if kind == "total":
        ax.bar(i, val, color=BLUE, width=0.55)
        ax.text(i, val + 0.25, f"{val:.0f}%", ha="center", fontweight="bold", fontsize=11)
        running = val
    else:
        ax.bar(i, -val, bottom=running + val, color=CRIT, width=0.55)
        ax.text(i, running + 0.25, f"−{-val:.1f} pts", ha="center", fontweight="bold", fontsize=11, color=CRIT)
        running += val
ax.set_xticks(range(len(steps)), [s[0] for s in steps])
ax.set_ylim(14, 22.5)
ax.set_ylabel("Gross margin (%)")
ax.grid(axis="x", visible=False)
titles(fig, "Half of the margin fall can be traced to the rupee",
       f"Four points of margin is about ₹{margin_lost_cr:.0f} crore a year; the unhedged dollar bill alone explains {fx_hit_pts:.1f} points",
       "Assumption: ₹800 cr of imports a year, 80% priced in USD (case). The remaining fall is the case's expedited freight, rework and write-offs.")
save(fig, "01_margin_bridge")

c2c_now = dio + dso - dpo
targets = {"dio": 50, "dso": 55, "dpo": 60}
c2c_target = targets["dio"] + targets["dso"] - targets["dpo"]
cash_inventory = (dio - targets["dio"]) * cogs_per_day
cash_receivables = (dso - targets["dso"]) * revenue_per_day
cash_payables = (targets["dpo"] - dpo) * cogs_per_day
cash_total = cash_inventory + cash_receivables + cash_payables
print(f"Cash-to-cash cycle now: {c2c_now} days, target: {c2c_target} days")
print(f"Cash released – inventory ₹{cash_inventory:.0f} cr, receivables ₹{cash_receivables:.0f} cr, payables ₹{cash_payables:.0f} cr")
print(f"Total ₹{cash_total:.0f} cr")

fig, axes = plt.subplots(1, 2, figsize=(11, 4.6), sharey=True, gridspec_kw={"wspace": 0.08})
for ax, (name, d1, d2, d3, colour) in zip(axes, [("Today", dio, dso, dpo, ORANGE),
                                                  ("18-month target", targets["dio"], targets["dso"], targets["dpo"], BLUE)]):
    parts = [("Inventory\ndays", d1, 0), ("+ Dealer\ncollection", d2, d1), ("− Supplier\npayment", -d3, d1 + d2), ("= Cash\ncycle", d1 + d2 - d3, 0)]
    for i, (lab, v, base) in enumerate(parts):
        if i == 3:
            ax.bar(i, v, color=colour, width=0.55)
            ax.text(i, v + 3, f"{v} days", ha="center", fontweight="bold", fontsize=11.5)
        elif v < 0:
            ax.bar(i, -v, bottom=base + v, color=MUTED, width=0.55)
            ax.text(i, base + 3, f"−{-v}", ha="center", color=INK2)
        else:
            ax.bar(i, v, bottom=base, color=MUTED, width=0.55)
            ax.text(i, base + v + 3, f"+{v}", ha="center", color=INK2)
    ax.set_xticks(range(4), [p[0] for p in parts])
    ax.set_title(name, loc="left", fontsize=11.5, fontweight="bold", color=colour)
    ax.grid(axis="x", visible=False)
axes[0].set_ylabel("Days")
axes[0].set_ylim(0, 175)
titles(fig, f"Cutting the cash cycle from {c2c_now} to {c2c_target} days releases about ₹{cash_total:.0f} crore",
       "Dealers take 71 days to pay while NovaCharge pays suppliers in 45 – the business finances its own channel",
       "Inventory valued at cost of goods sold (83% of sales). Targets assume channel finance for dealers and reverse factoring for suppliers.")
save(fig, "02_cash_cycle")

fig, ax = plt.subplots(figsize=(9, 3.6))
levers = pd.Series({"Inventory 78 → 50 days": cash_inventory,
                    "Dealer collection 71 → 55 days": cash_receivables,
                    "Supplier payment 45 → 60 days": cash_payables}).sort_values()
ax.barh(levers.index, levers.values, color=BLUE, height=0.5)
for y, v in enumerate(levers.values):
    ax.text(v + 3, y, f"₹{v:.0f} cr", va="center", fontweight="bold")
ax.set_xlim(0, levers.max() * 1.25)
ax.set_xlabel("Cash released (₹ crore)")
ax.grid(axis="y", visible=False)
titles(fig, "Where the working capital comes from",
       f"Inventory alone frees ₹{cash_inventory:.0f} crore – enough to fund the whole technology roadmap several times over")
save(fig, "03_cash_levers")

kpis = pd.DataFrame([
    ("Aftermarket forecast error (MAPE)", 34, 20, "%", "lower"),
    ("Inventory days", 78, 50, " days", "lower"),
    ("Stockout rate", 11, 4, "%", "lower"),
    ("OTIF to customers", 82, 95, "%", "higher"),
    ("Cash-to-cash cycle", 104, 45, " days", "lower"),
    ("Casing defects (PPM)", 4200, 233, "", "lower"),
    ("Cells on one sea route", 65, 15, "%", "lower"),
    ("Outbound freight (% of sales)", 9, 7, "%", "lower"),
], columns=["kpi", "now", "target", "unit", "better"])
kpis["change_needed_%"] = ((kpis["target"] - kpis["now"]) / kpis["now"] * 100).round(0)
print(kpis)

fig, axes = plt.subplots(len(kpis), 1, figsize=(9.5, 6.2), gridspec_kw={"hspace": 0.35})
for ax, row in zip(axes, kpis.itertuples()):
    lo, hi = min(row.now, row.target), max(row.now, row.target)
    pad = (hi - lo) * 0.35
    ax.set_xlim((lo - pad, hi + pad) if row.better == "higher" else (hi + pad, lo - pad))
    ax.set_ylim(-1, 1)
    ax.plot([row.now, row.target], [0, 0], color=MUTED, lw=2.5, solid_capstyle="round", zorder=1)
    ax.scatter(row.now, 0, s=70, color=CRIT, zorder=3)
    ax.scatter(row.target, 0, s=70, color=GOOD, zorder=3)
    fmt = lambda v: f"{v:,.0f}{row.unit}"
    ax.text(row.now, 0.45, fmt(row.now), ha="center", va="bottom", fontsize=9, color=INK2)
    ax.text(row.target, 0.45, fmt(row.target), ha="center", va="bottom", fontsize=9, fontweight="bold")
    ax.text(-0.02, 0.5, row.kpi, transform=ax.transAxes, ha="right", va="center", fontsize=10)
    ax.axis("off")
fig.text(0.62, 0.92, "●", color=CRIT, fontsize=10); fig.text(0.64, 0.92, "Today", fontsize=9, color=INK2)
fig.text(0.72, 0.92, "●", color=GOOD, fontsize=10); fig.text(0.74, 0.92, "18-month target", fontsize=9, color=INK2)
titles(fig, "Eight KPIs the control tower should track",
       "Today (red) on the left, 18-month target (green) on the right – the board sees all eight on one page")
save(fig, "04_kpi_targets")

fig, ax = plt.subplots(figsize=(12, 6.4))
ax.set_xlim(-0.1, 12.3); ax.set_ylim(0, 7.6); ax.axis("off")
nodes = [("Suppliers\n46 (cells, graphite,\nBMS chips, casings)", 1.3), ("Plants\nPune · Chennai", 4.6),
         ("Warehouses\nPune · Chennai · Delhi", 7.9), ("Customers\n4 OEMs · 1,200 dealers\n· exports", 11.1)]
for label, x in nodes:
    ax.add_patch(FancyBboxPatch((x - 1.05, 6.35), 2.1, 1.05, boxstyle="round,pad=0.02,rounding_size=0.12",
                                fc="#f4f8fe", ec=BLUE, lw=1.2))
    ax.text(x, 6.87, label, ha="center", va="center", fontsize=9.5, fontweight="bold")
flows = [("Material", "→", BLUE, "65% of cells on one 28-day route · casing defects 4,200 PPM · WIP queue at pack test · empty truck returns"),
         ("Information", "←", VIOLET, "Monthly backward-looking reports · OEM changes weekly but suppliers hear late · forecast error 34%"),
         ("Money", "←", AQUA, "Dealers pay in 71 days, suppliers paid in 45 · 104-day cash cycle · 80% of imports unhedged in USD"),
         ("Ownership", "→", ORANGE, "Consignment-stock disputes with OEMs · untagged pallets · counterfeit cells in the aftermarket")]
for i, (name, direction, colour, issue) in enumerate(flows):
    y = 5.2 - i * 1.35
    start, end = (0.3, 11.9) if direction == "→" else (11.9, 0.3)
    ax.add_patch(FancyArrowPatch((start, y), (end, y), arrowstyle="-|>", mutation_scale=18, lw=2.4, color=colour))
    ax.text(0.3, y + 0.22, f"{name} flow", fontsize=10.5, fontweight="bold", color=colour, va="bottom")
    ax.text(0.3, y - 0.22, issue, fontsize=9.2, color=INK, va="top")
titles(fig, "Every one of the four flows has a break point",
       "Material and ownership move toward the customer; information and money flow back – and all four lack visibility")
save(fig, "05_four_flows")

suppliers["risk_adj_cost"] = suppliers["cost_index"] / suppliers["otif"]
blend_list_now = (suppliers["share"] * suppliers["cost_index"]).sum()
blend_adj_now = (suppliers["share"] * suppliers["risk_adj_cost"]).sum()
print(suppliers[["share", "cost_index", "otif", "lead_days", "risk_adj_cost"]].round({"risk_adj_cost": 1}))
print(f"\nCurrent mix – list cost {blend_list_now:.1f}, reliability-adjusted {blend_adj_now:.1f}")

fig, ax = plt.subplots(figsize=(9, 5.2))
otif_grid = np.linspace(0.70, 0.99, 100)
for level in [110, 120, 130, 140]:
    ax.plot(otif_grid * 100, level * otif_grid, color="#dcdcdc", lw=1, zorder=1)
    if level * 0.99 < 133:
        ax.text(99.6, level * 0.996 + 0.7, f"adjusted {level}", fontsize=8, color="#9a9a9a", ha="right", va="bottom")
colours = {"K": BLUE, "C1": ORANGE, "C2": AQUA, "I": VIOLET}
for name, r in suppliers.iterrows():
    ax.scatter(r.otif * 100, r.cost_index, s=r.share * 4200, color=colours[name], alpha=0.85, edgecolor="white", lw=2, zorder=3)
    dx, dy, ha = {"C1": (2.2, 0, "left"), "K": (0, 3.4, "right"), "C2": (0, -5.2, "center"), "I": (0, 3.0, "center")}[name]
    ax.text(r.otif * 100 + dx, r.cost_index + dy, f"{name} ({r.country})\n{r.share:.0%} share · {r.lead_days}-day lead",
            ha=ha if name != "K" else "center", va="center", fontsize=9, fontweight="bold")
ax.set_xlim(69, 100); ax.set_ylim(88, 133)
ax.set_xlabel("OTIF (%)"); ax.set_ylabel("Cost index (lower is cheaper)")
titles(fig, "The supplier with the biggest share is the least reliable",
       "Bubble size = share of cells. Grey curves join points of equal reliability-adjusted cost (cost ÷ OTIF)")
save(fig, "06_supplier_bubble")

fig, ax = plt.subplots(figsize=(9, 4.4))
x = np.arange(len(suppliers))
ax.bar(x - 0.19, suppliers["cost_index"], width=0.36, color=MUTED, label="Price on paper (cost index)")
ax.bar(x + 0.19, suppliers["risk_adj_cost"], width=0.36, color=BLUE, label="Reliability-adjusted cost")
for i, (a, b) in enumerate(zip(suppliers["cost_index"], suppliers["risk_adj_cost"])):
    ax.text(i - 0.19, a + 1.5, f"{a:.0f}", ha="center", fontsize=9, color=INK2)
    ax.text(i + 0.19, b + 1.5, f"{b:.0f}", ha="center", fontsize=10, fontweight="bold")
ax.set_xticks(x, [f"{n}\n{c}" for n, c in zip(suppliers.index, suppliers["country"])])
ax.set_ylim(0, 160); ax.grid(axis="x", visible=False)
ax.legend(loc="upper left", ncol=2)
titles(fig, "“Cheapest” C1 turns out to be one of the most expensive",
       "C1's price of 100 becomes 137 once its 73% OTIF is priced in; C2 is the real cost leader at 115")
save(fig, "07_supplier_true_cost")

max_share = np.array([0.40, 0.60, 0.40, 0.25])
is_china = np.array([0, 1, 1, 0])

def best_mix(china_cap, objective):
    res = linprog(objective, A_ub=[is_china], b_ub=[china_cap], A_eq=[np.ones(4)], b_eq=[1],
                  bounds=list(zip(np.zeros(4), max_share)), method="highs")
    return res.x if res.success else None

frontier = []
for cap in np.arange(0.30, 0.66, 0.01):
    mix = best_mix(cap, suppliers["risk_adj_cost"].values)
    if mix is not None:
        frontier.append((cap, mix @ suppliers["risk_adj_cost"].values, mix @ suppliers["cost_index"].values))
frontier = pd.DataFrame(frontier, columns=["china_cap", "adj_cost", "list_cost"])

proposed = pd.Series({"K": 0.35, "C1": 0.15, "C2": 0.30, "I": 0.20})
adj_prop = (proposed * suppliers["risk_adj_cost"]).sum()
list_prop = (proposed * suppliers["cost_index"]).sum()
print(f"Proposed mix {proposed.to_dict()}")
print(f"China share {proposed[['C1','C2']].sum():.0%}, reliability-adjusted {adj_prop:.1f} (now {blend_adj_now:.1f}), list {list_prop:.1f} (now {blend_list_now:.1f})")
print(f"List price premium: {(list_prop / blend_list_now - 1):.1%}")
print(frontier.iloc[::5])

fig, ax = plt.subplots(figsize=(9, 4.8))
ax.plot(frontier["china_cap"] * 100, frontier["adj_cost"], color=BLUE, lw=2.2, label="Best possible mix (LP frontier)")
ax.scatter(65, blend_adj_now, s=110, color=CRIT, zorder=4)
ax.annotate(f"Today: 65% China\nadjusted cost {blend_adj_now:.1f}", (65, blend_adj_now), (55.5, 128.2),
            fontsize=9.5, fontweight="bold", color=CRIT, arrowprops=dict(arrowstyle="-", color=CRIT, lw=1))
ax.scatter(45, adj_prop, s=110, color=GOOD, zorder=4)
ax.annotate(f"Proposed: 45% China\nadjusted cost {adj_prop:.1f}", (45, adj_prop), (33, 126.3),
            fontsize=9.5, fontweight="bold", color=GREEN, arrowprops=dict(arrowstyle="-", color=GREEN, lw=1))
ax.set_xlabel("Maximum share of cells from China (%)")
ax.set_ylabel("Reliability-adjusted cost index")
ax.set_ylim(119, 130); ax.set_xlim(29, 67)
ax.legend(loc="lower left")
titles(fig, "Less China is not more expensive once reliability is priced in",
       "Today's mix sits well above the frontier; cutting China from 65% to 45% lowers the adjusted cost",
       "Assumed capacity caps: K 40%, C1 60%, C2 40%, I 25%. Proposed mix: K 35%, C1 15%, C2 30%, I 20%.")
save(fig, "08_sourcing_frontier")

geo_risk = pd.Series({"K": 0.2, "C1": 0.7, "C2": 0.7, "I": 0.1})
score = pd.DataFrame({
    "OTIF": suppliers["otif"] / suppliers["otif"].max() * 100,
    "Cost": suppliers["cost_index"].min() / suppliers["cost_index"] * 100,
    "Lead time": suppliers["lead_days"].min() / suppliers["lead_days"] * 100,
    "Geo-risk": (1 - geo_risk) / (1 - geo_risk).max() * 100,
})
weights = pd.Series({"OTIF": 0.35, "Cost": 0.25, "Lead time": 0.15, "Geo-risk": 0.25})
score["Overall"] = score[weights.index].mul(weights).sum(axis=1)
score = score.round(0)
print(score.sort_values("Overall", ascending=False))

ordered = score.sort_values("Overall", ascending=False)
fig, ax = plt.subplots(figsize=(8.5, 3.6))
ax.imshow(ordered.values, cmap=BLUES, vmin=0, vmax=110, aspect="auto")
for i in range(ordered.shape[0]):
    for j in range(ordered.shape[1]):
        v = ordered.values[i, j]
        ax.text(j, i, f"{v:.0f}", ha="center", va="center", fontsize=11,
                fontweight="bold" if j == ordered.shape[1] - 1 else "normal", color="white" if v > 70 else INK)
ax.set_xticks(range(ordered.shape[1]), [f"{c}\n({weights[c]:.0%})" if c in weights else c for c in ordered.columns])
ax.set_yticks(range(len(ordered)), [f"{n} – {suppliers.loc[n, 'country']}" for n in ordered.index])
ax.xaxis.tick_top(); ax.grid(False)
for s in ax.spines.values(): s.set_visible(False)
titles(fig, "Supplier scorecard: Korea and India lead, C1 comes last",
       "Scores out of 100 (best supplier on each measure = 100); weights shown under each measure")
fig.subplots_adjust(top=0.78)
save(fig, "09_supplier_scorecard")

segments = pd.DataFrame([
    ("Cells", 0.85, 0.88, 4, "Strategic"),
    ("Graphite anode", 0.78, 0.70, 2, "Strategic"),
    ("Taiwan BMS chips", 0.88, 0.38, 3, "Bottleneck"),
    ("Thermal pads, fuses", 0.65, 0.22, 2, "Bottleneck"),
    ("Plastic casings", 0.30, 0.62, 5, "Leverage"),
    ("Busbars, cables, connectors", 0.22, 0.75, 10, "Leverage"),
    ("Packaging, labels, MRO", 0.18, 0.20, 20, "Non-critical"),
], columns=["category", "supply_risk", "profit_impact", "suppliers", "segment"])
print(segments.groupby("segment")["suppliers"].sum(), "\nTotal:", segments["suppliers"].sum())

fig, ax = plt.subplots(figsize=(9, 6))
for (x0, y0, name, action) in [(0, 0.5, "LEVERAGE", "Compete on price, e-auctions,\nquality gates (casings)"),
                               (0.5, 0.5, "STRATEGIC", "Partnerships, dual sourcing,\nCPFR, joint risk plans"),
                               (0, 0, "NON-CRITICAL", "Automate buying,\ncatalogues, fewer vendors"),
                               (0.5, 0, "BOTTLENECK", "Secure supply: buffers,\nlong-term contracts, 2nd source")]:
    ax.add_patch(plt.Rectangle((x0, y0), 0.5, 0.5, fc="#f7f9fc" if (x0 + y0) % 1 == 0 else "white", ec="#e2e2e2", lw=1))
    ax.text(x0 + 0.03, y0 + 0.465, name, fontsize=10.5, fontweight="bold", color=BLUE, va="top")
    ax.text(x0 + 0.03, y0 + 0.415, action, fontsize=8.8, color=INK2, va="top")
for r in segments.itertuples():
    ax.scatter(r.supply_risk, r.profit_impact, s=r.suppliers * 60 + 60, color=BLUE, alpha=0.75, edgecolor="white", lw=1.5, zorder=3)
    ax.text(r.supply_risk, r.profit_impact - 0.065, f"{r.category} ({r.suppliers})", ha="center", fontsize=8.8, zorder=4)
ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.grid(False)
ax.set_xticks([0.25, 0.75], ["Low supply risk", "High supply risk"])
ax.set_yticks([0.25, 0.75], ["Low profit\nimpact", "High profit\nimpact"])
titles(fig, "Not every supplier deserves the same review",
       "Kraljic matrix of NovaCharge's 46 suppliers; bubble size = number of suppliers in the category",
       "Positions and supplier counts are analyst assumptions from the case; they add up to 46.")
save(fig, "10_kraljic")

def sigma_level(dpmo):
    return norm.ppf(1 - dpmo / 1e6) + 1.5

def dpmo_at(sigma):
    return (1 - norm.cdf(sigma - 1.5)) * 1e6

packs_per_month = demand.sum()
for label, ppm in [("Today", 4200), ("4.5 sigma", dpmo_at(4.5)), ("5 sigma", dpmo_at(5))]:
    print(f"{label:10s} {ppm:7,.0f} PPM  sigma {sigma_level(ppm):.2f}  defective casings/month {ppm / 1e6 * packs_per_month:5.1f}")

fig, ax = plt.subplots(figsize=(9, 4.6))
s = np.linspace(3, 6, 200)
ax.plot(s, dpmo_at(s), color=BLUE, lw=2)
ax.set_yscale("log")
for sig, ppm, lab, col in [(sigma_level(4200), 4200, f"Today: 4,200 PPM ≈ {sigma_level(4200):.1f}σ\n≈ {4200e-6 * packs_per_month:.0f} bad casings a month", CRIT),
                           (5, dpmo_at(5), f"Target: 233 PPM = 5σ\n≈ {dpmo_at(5) * 1e-6 * packs_per_month:.0f} bad casings a month", GOOD)]:
    ax.scatter(sig, ppm, s=80, color=col, zorder=3)
    ax.annotate(lab, (sig, ppm), (sig + 0.18, ppm * 2.2), fontsize=9.5, fontweight="bold", color=col)
ax.set_xlabel("Sigma level"); ax.set_ylabel("Defects per million (log scale)")
titles(fig, "The casing supplier runs at about 4.1 sigma",
       "Moving to 5 sigma cuts defects 18-fold and takes rework out of the queue at the pack-test bottleneck")
save(fig, "11_six_sigma")

fig, ax = plt.subplots(figsize=(9, 4.4))
u = np.linspace(0.5, 0.975, 300)
ax.plot(u * 100, u / (1 - u), color=BLUE, lw=2)
for uu, col, lab in [(0.95, CRIT, "Today ≈ 95% busy\nwait = 19× test time"), (0.85, GOOD, "After fixes ≈ 85%\nwait = 5.7× test time")]:
    ax.scatter(uu * 100, uu / (1 - uu), s=80, color=col, zorder=3)
    ax.annotate(lab, (uu * 100, uu / (1 - uu)), (uu * 100 - 16, uu / (1 - uu) + 6), fontsize=9.5, fontweight="bold", color=col,
                arrowprops=dict(arrowstyle="-", color=col, lw=1))
ax.set_xlabel("Utilisation of the pack-test step (%)"); ax.set_ylabel("Queue time ÷ test time")
ax.set_ylim(0, 40)
titles(fig, "Why work-in-process piles up before pack testing",
       "Near full utilisation, small extra load (like casing rework) makes the queue explode",
       "Illustrative queueing model; utilisation figures are assumptions, the bottleneck itself is from the case.")
save(fig, "12_bottleneck_queue")

after_demand = 0.40 * demand.sum()
service = np.linspace(0.85, 0.99, 100)

def safety_stock(mape_value, service_level, lead_months=1):
    return norm.ppf(service_level) * 1.25 * mape_value * after_demand * np.sqrt(lead_months)

now_point = (1 - stockout, safety_stock(0.34, 1 - stockout))
target_point = (0.96, safety_stock(0.20, 0.96))
print(f"Today: {now_point[0]:.0%} service needs {now_point[1]:,.0f} packs of safety stock")
print(f"Target: {target_point[0]:.0%} service with 20% MAPE needs {target_point[1]:,.0f} packs")

fig, ax = plt.subplots(figsize=(9, 4.8))
for m, col, lab in [(0.34, ORANGE, "Forecast error 34% (today)"), (0.25, YELLOW, "Forecast error 25%"), (0.20, BLUE, "Forecast error 20% (target)")]:
    ax.plot(service * 100, safety_stock(m, service), color=col, lw=2.2, label=lab)
ax.scatter(now_point[0] * 100, now_point[1], s=90, color=CRIT, zorder=4)
ax.annotate(f"Today: 89% service\n{now_point[1]:,.0f} packs buffer", (now_point[0] * 100, now_point[1]), (85.3, 3350),
            fontsize=9.5, fontweight="bold", color=CRIT, arrowprops=dict(arrowstyle="-", color=CRIT, lw=1))
ax.scatter(target_point[0] * 100, target_point[1], s=90, color=GOOD, zorder=4)
ax.annotate(f"Target: 96% service\n{target_point[1]:,.0f} packs buffer", (target_point[0] * 100, target_point[1]), (93.4, 600),
            fontsize=9.5, fontweight="bold", color=GREEN, arrowprops=dict(arrowstyle="-", color=GREEN, lw=1))
ax.set_xlabel("Service level (% of orders met from stock)"); ax.set_ylabel("Safety stock (packs)")
ax.set_ylim(0, 5200); ax.legend(loc="upper left")
titles(fig, "Better forecasts buy higher service and less stock at the same time",
       "Cutting aftermarket forecast error from 34% to 20% moves the whole trade-off curve down")
save(fig, "13_inventory_frontier")

def solve_transport(costs, caps, dems):
    c = costs.values.flatten()
    n_p, n_r = costs.shape
    a_cap = np.zeros((n_p, n_p * n_r))
    for i in range(n_p):
        a_cap[i, i * n_r:(i + 1) * n_r] = 1
    a_dem = np.zeros((n_r, n_p * n_r))
    for j in range(n_r):
        a_dem[j, j::n_r] = 1
    res = linprog(c, A_ub=a_cap, b_ub=caps.values, A_eq=a_dem, b_eq=dems.values, method="highs")
    if not res.success:
        return None
    plan = pd.DataFrame(res.x.reshape(n_p, n_r), index=costs.index, columns=costs.columns).round(0)
    return {"plan": plan, "cost": res.fun,
            "capacity_shadow": pd.Series(-res.ineqlin.marginals, index=caps.index),
            "demand_shadow": pd.Series(res.eqlin.marginals, index=dems.index)}

base = solve_transport(ship_cost, capacity, demand)
print("Optimal plan (packs per month):\n", base["plan"], "\n")
print(f"Minimum cost: ₹{base['cost']:,.0f} per month (₹{base['cost'] * 12 / 1e7:.2f} cr a year)")
print("Value of one extra pack of capacity (₹):", base["capacity_shadow"].to_dict())
print("Marginal cost of serving one more pack (₹):", base["demand_shadow"].to_dict())

u_p = -base["capacity_shadow"]
v_r = base["demand_shadow"]
reduced = ship_cost - (u_p.values[:, None] + v_r.values[None, :])
print(reduced.round(0))

share = capacity / capacity.sum()
manual_plan = pd.DataFrame(np.outer(share, demand), index=plants, columns=regions)
manual_cost = (manual_plan * ship_cost).values.sum()
print(f"Manual proportional plan: ₹{manual_cost:,.0f} a month")
print(f"Optimised plan saves ₹{manual_cost - base['cost']:,.0f} a month ({(manual_cost - base['cost']) / manual_cost:.0%}), ₹{(manual_cost - base['cost']) * 12 / 1e7:.2f} cr a year")

cap_low = capacity.copy(); cap_low["Chennai"] = 4000
stress = solve_transport(ship_cost, cap_low, demand)
print("Plan with Chennai at 4,000:\n", stress["plan"], "\n")
print(f"Cost: ₹{stress['cost']:,.0f} (+₹{stress['cost'] - base['cost']:,.0f} a month, +{stress['cost'] / base['cost'] - 1:.1%})")
print(f"Spare capacity left in the network: {cap_low.sum() - demand.sum():,} packs")

sweep = []
for ch in range(0, 8001, 100):
    caps = capacity.copy(); caps["Chennai"] = ch
    r = solve_transport(ship_cost, caps, demand)
    sweep.append((ch, r["cost"] if r else np.nan, caps.sum() - demand.sum()))
sweep = pd.DataFrame(sweep, columns=["chennai_cap", "cost", "spare"])

fig, axes = plt.subplots(2, 1, figsize=(9.5, 6.4), sharex=True, gridspec_kw={"height_ratios": [2.2, 1], "hspace": 0.12})
ax = axes[0]
ok = sweep.dropna()
ax.plot(ok["chennai_cap"], ok["cost"] / 1e5, color=BLUE, lw=2.2)
ax.axvspan(0, 3950, color="#f6f6f6", zorder=0)
ax.text(1950, 44.6, "Demand cannot be met\n(stockouts)", ha="center", color=INK2, fontsize=10)
for capv, res, col, lab in [(6000, base, BLUE, "Today: ₹40.4 lakh"), (4000, stress, CRIT, "Chennai at 4,000: ₹43.8 lakh")]:
    ax.scatter(capv, res["cost"] / 1e5, s=80, color=col, zorder=3)
    ax.annotate(lab, (capv, res["cost"] / 1e5), (capv + 250, res["cost"] / 1e5 + 0.5), fontsize=9.5, fontweight="bold", color=col)
ax.set_ylabel("Monthly shipping cost (₹ lakh)"); ax.set_ylim(38.5, 45.5)
ax2 = axes[1]
ax2.fill_between(sweep["chennai_cap"], sweep["spare"].clip(lower=0), color=AQUA, alpha=0.35, lw=0)
ax2.plot(sweep["chennai_cap"], sweep["spare"].clip(lower=0), color=AQUA, lw=2)
ax2.scatter([4000], [0], s=80, color=CRIT, zorder=3)
ax2.axvspan(0, 3950, color="#f6f6f6", zorder=0)
ax2.annotate("Zero spare capacity at 4,000", (4000, 0), (1300, 2300), fontsize=9.5, fontweight="bold", color=CRIT,
             arrowprops=dict(arrowstyle="-", color=CRIT, lw=1))
ax2.set_ylabel("Spare capacity\n(packs)"); ax2.set_xlabel("Chennai monthly capacity (packs)"); ax2.set_ylim(0, 4300)
titles(fig, "The cost rise is small – the real shock is that the buffer disappears",
       "Each pack of lost Chennai capacity adds ₹170 of freight; below 4,000 packs the network can no longer meet demand")
save(fig, "14_lp_sensitivity")

grid_p = np.arange(4000, 10001, 250)
grid_c = np.arange(2000, 8001, 250)
heat = np.full((len(grid_c), len(grid_p)), np.nan)
for i, cc in enumerate(grid_c):
    for j, pp in enumerate(grid_p):
        r = solve_transport(ship_cost, pd.Series({"Pune": pp, "Chennai": cc}), demand)
        if r:
            heat[i, j] = r["cost"] / 1e5
fig, ax = plt.subplots(figsize=(9, 5.6))
mesh = ax.pcolormesh(grid_p, grid_c, np.ma.masked_invalid(heat), cmap=BLUES, shading="nearest")
ax.contour(grid_p, grid_c, np.nan_to_num(heat, nan=0) > 0, levels=[0.5], colors=[INK2], linewidths=1)
ax.text(5000, 3000, "Cannot meet\ndemand", ha="center", fontsize=11, color=INK2, fontweight="bold")
for (pp, cc, lab, col) in [(8000, 6000, "Today", INK), (8000, 4000, "Chennai\nat 4,000", CRIT)]:
    ax.scatter(pp, cc, s=90, color="white", edgecolor=col, lw=2, zorder=3)
    ax.text(pp - 220, cc, lab, va="center", ha="right", fontsize=9.5, fontweight="bold", color=col)
cb = fig.colorbar(mesh, ax=ax, pad=0.02); cb.set_label("Monthly cost (₹ lakh)"); cb.outline.set_visible(False)
ax.set_xlabel("Pune capacity (packs/month)"); ax.set_ylabel("Chennai capacity (packs/month)"); ax.grid(False)
titles(fig, "Every capacity combination, solved",
       "The LP was re-run 625 times; the outlined area is where the two plants together cannot cover 12,000 packs")
save(fig, "15_lp_heatmap")

geo = {"Pune": (73.9, 18.5), "Chennai": (80.3, 13.1), "North": (77.2, 28.6), "South": (80.3, 13.1), "East": (88.4, 22.6)}
names = {"North": "North (Delhi)\ndemand 5,000", "South": "South (Chennai)\ndemand 4,000", "East": "East (Kolkata)\ndemand 3,000"}
fig, axes = plt.subplots(1, 2, figsize=(12, 6.2))
for ax, res, ttl in [(axes[0], base, f"Today – ₹{base['cost'] / 1e5:.1f} lakh a month"),
                     (axes[1], stress, f"Chennai at 4,000 – ₹{stress['cost'] / 1e5:.1f} lakh a month")]:
    ax.set_xlim(70.5, 91.5); ax.set_ylim(10.5, 31); ax.axis("off")
    for p in plants:
        for r in regions:
            q = res["plan"].loc[p, r]
            if q <= 0:
                continue
            if p == "Chennai" and r == "South":
                ax.add_patch(Circle(geo[p], 1.35, fc="none", ec=AQUA, lw=1 + q / 900))
                ax.text(geo[p][0] + 1.6, geo[p][1] - 1.3, f"{q:,.0f} local\n@ ₹150", fontsize=9, color=INK, fontweight="bold")
                continue
            col = BLUE if p == "Pune" else AQUA
            ax.add_patch(FancyArrowPatch(geo[p], geo[r], arrowstyle="-|>", mutation_scale=16, lw=1 + q / 900, color=col,
                                         connectionstyle="arc3,rad=0.12", shrinkA=14, shrinkB=14))
            mx, my = (geo[p][0] + geo[r][0]) / 2, (geo[p][1] + geo[r][1]) / 2
            ax.text(mx + 0.3, my + 0.4, f"{q:,.0f} @ ₹{ship_cost.loc[p, r]}", fontsize=9, fontweight="bold")
    for r in ["North", "East"]:
        ax.scatter(*geo[r], s=140, color="white", edgecolor=INK, lw=1.5, zorder=4)
        ax.text(geo[r][0], geo[r][1] + 1.0, names[r], ha="center", fontsize=9, color=INK2)
    for p, col in [("Pune", BLUE), ("Chennai", AQUA)]:
        ax.scatter(*geo[p], s=230, marker="s", color=col, zorder=5)
        capv = capacity[p] if res is base else cap_low[p]
        used = res["plan"].loc[p].sum()
        ax.text(geo[p][0] - 0.3 if p == "Pune" else geo[p][0] - 1.6, geo[p][1] - (2.2 if p == "Pune" else 1.0),
                f"{p} plant\n{used:,.0f} of {capv:,} used", ha="center" if p == "Pune" else "right", fontsize=9, fontweight="bold", color=col)
    ax.set_title(ttl, loc="left", fontsize=11.5, fontweight="bold")
titles(fig, "Optimal monthly shipping plan",
       "Arrow width = packs shipped. Chennai serves the South and tops up the East; Pune serves the North",
       "Schematic map (positions approximate). Solved with scipy.optimize.linprog (HiGHS).")
save(fig, "16_lp_network")

fig, ax = plt.subplots(figsize=(8.5, 3.8))
vals = pd.Series({"Manual rule\n(split by capacity)": manual_cost / 1e5, "Optimised LP\n(today)": base["cost"] / 1e5,
                  "Optimised LP\n(Chennai at 4,000)": stress["cost"] / 1e5})
cols = [MUTED, BLUE, ORANGE]
ax.bar(range(3), vals.values, color=cols, width=0.5)
for i, v in enumerate(vals.values):
    ax.text(i, v + 0.8, f"₹{v:.1f} lakh", ha="center", fontweight="bold")
ax.set_xticks(range(3), vals.index); ax.set_ylim(0, 60); ax.set_ylabel("₹ lakh per month"); ax.grid(axis="x", visible=False)
titles(fig, f"Optimisation saves {(manual_cost - base['cost']) / manual_cost:.0%} of outbound freight on these lanes",
       f"≈ ₹{(manual_cost - base['cost']) * 12 / 1e7:.2f} crore a year versus a simple manual split – and still wins even after the Chennai cut")
save(fig, "17_lp_vs_manual")

km = pd.DataFrame([[1420, 1180, 1900], [2180, 40, 1670]], index=plants, columns=regions)
green = solve_transport(km, capacity, demand)
same = (green["plan"] == base["plan"]).all().all()
print("Lowest pack-km plan:\n", green["plan"])
print("Same as lowest-cost plan:", same)
print(f"Pack-km of the optimal plan: {(base['plan'] * km).values.sum() / 1e6:.2f} million; manual plan: {(manual_plan * km).values.sum() / 1e6:.2f} million")

norm_sites = pd.DataFrame({
    "Cost": sites["fixed_cost_cr"].min() / sites["fixed_cost_cr"],
    "Responsiveness": sites["delivery_days"].min() / sites["delivery_days"],
    "Sustainability": sites["carbon_index"].min() / sites["carbon_index"],
})
w_site = pd.Series({"Cost": 0.40, "Responsiveness": 0.35, "Sustainability": 0.25})
norm_sites["Weighted score"] = norm_sites[w_site.index].mul(w_site).sum(axis=1)
extra_cost = sites.loc["Hyderabad", "fixed_cost_cr"] - sites.loc["Nagpur", "fixed_cost_cr"]
print(norm_sites.round(3))
print(f"\nHyderabad costs ₹{extra_cost:.1f} cr a year more than Nagpur for {sites.loc['Nagpur','delivery_days'] - sites.loc['Hyderabad','delivery_days']:.1f} days faster delivery and 10% lower carbon")

fig, axes = plt.subplots(1, 4, figsize=(12, 3.8), sharey=True, gridspec_kw={"wspace": 0.12})
site_cols = {"Nagpur": BLUE, "Hyderabad": ORANGE, "Kolkata": AQUA}
raw = {"Cost": ("fixed_cost_cr", "₹{:.1f} cr"), "Responsiveness": ("delivery_days", "{:.1f} days"), "Sustainability": ("carbon_index", "index {:.0f}")}
for ax, crit in zip(axes, ["Cost", "Responsiveness", "Sustainability", "Weighted score"]):
    v = norm_sites[crit]
    ax.barh(range(3), v.values, color=[site_cols[s] for s in v.index], height=0.55)
    for i, s in enumerate(v.index):
        label = raw[crit][1].format(sites.loc[s, raw[crit][0]]) if crit in raw else f"{v[s]:.3f}"
        ax.text(v[s] + 0.02, i, label, va="center", fontsize=9, fontweight="bold" if v[s] == v.max() else "normal")
    ax.set_xlim(0, 1.35); ax.set_title(crit + (f" ({w_site[crit]:.0%})" if crit in w_site else ""), loc="left", fontsize=10.5, fontweight="bold")
    ax.set_xticks([]); ax.grid(False)
axes[0].set_yticks(range(3), norm_sites.index); axes[0].invert_yaxis()
titles(fig, "Hyderabad wins on speed and carbon; Kolkata only on cost",
       "Bar length = score relative to the best site (1.0 = best); labels show the Exhibit 2 values")
fig.subplots_adjust(top=0.78)
save(fig, "18_warehouse_scores")

pts, winners = [], []
step = 0.01
for wc in np.arange(0, 1 + 1e-9, step):
    for wr in np.arange(0, 1 - wc + 1e-9, step):
        wg = 1 - wc - wr
        sc = norm_sites["Cost"] * wc + norm_sites["Responsiveness"] * wr + norm_sites["Sustainability"] * wg
        winners.append(list(norm_sites.index).index(sc.idxmax()))
        pts.append((wr + wg / 2, wg * np.sqrt(3) / 2))
pts, winners = np.array(pts), np.array(winners)
win_share = pd.Series(np.bincount(winners, minlength=3) / len(winners), index=norm_sites.index)
print("Share of all weightings won:\n", win_share.round(3))

fig, ax = plt.subplots(figsize=(8, 7))
tri = mtri.Triangulation(pts[:, 0], pts[:, 1])
face = np.round(winners[tri.triangles].mean(axis=1)).astype(int)
ax.tripcolor(tri, facecolors=face, cmap=ListedColormap([BLUE, ORANGE, AQUA]), alpha=0.85, edgecolors="none")
corners = {"100% cost": (0, 0), "100% speed": (1, 0), "100% carbon": (0.5, np.sqrt(3) / 2)}
for lab, (cx, cy) in corners.items():
    ax.text(cx, cy + (0.04 if "carbon" in lab else -0.06), lab, ha="center", fontsize=10, fontweight="bold")
chosen = (w_site["Responsiveness"] + w_site["Sustainability"] / 2, w_site["Sustainability"] * np.sqrt(3) / 2)
ax.scatter(*chosen, s=120, color="white", edgecolor=INK, lw=2, zorder=4)
ax.annotate("Our weights\ncost 40 / speed 35 / carbon 25", chosen, (0.86, 0.42), fontsize=9.5, fontweight="bold",
            arrowprops=dict(arrowstyle="-", color=INK, lw=1))
ax.text(0.66, 0.16, f"Hyderabad\nwins {win_share['Hyderabad']:.0%}", ha="center", fontsize=12, fontweight="bold", color="white")
ax.text(0.2, 0.08, f"Kolkata\nwins {win_share['Kolkata']:.0%}", ha="center", fontsize=12, fontweight="bold", color="white")
nag = pts[winners == 0].mean(axis=0)
ax.annotate(f"Nagpur wins {win_share['Nagpur']:.0%}", nag, (0.02, 0.55), fontsize=10, fontweight="bold", color=BLUE,
            arrowprops=dict(arrowstyle="-", color=BLUE, lw=1))
ax.set_xlim(-0.08, 1.15); ax.set_ylim(-0.12, 0.95); ax.axis("off"); ax.set_aspect("equal")
titles(fig, "The Hyderabad choice survives almost any weighting",
       "Every point is one way of weighting cost, speed and carbon; colour shows the winning site")
save(fig, "19_warehouse_weights")

rng = np.random.default_rng(7)
n_dealers = 20
angles = rng.uniform(0, 2 * np.pi, n_dealers)
radius = rng.uniform(8, 60, n_dealers)
dealers = pd.DataFrame({"x": radius * np.cos(angles), "y": radius * np.sin(angles),
                        "packs": rng.integers(15, 61, n_dealers)})
depot = np.array([0.0, 0.0])
truck_cap = 200
pts_all = np.vstack([depot, dealers[["x", "y"]].values])
dist = np.linalg.norm(pts_all[:, None, :] - pts_all[None, :, :], axis=2)

def route_km(route):
    path = [0] + route + [0]
    return sum(dist[a, b] for a, b in zip(path[:-1], path[1:]))

def manual_routes():
    routes, current, load = [], [], 0
    for d in range(1, n_dealers + 1):
        q = dealers.loc[d - 1, "packs"]
        if load + q > truck_cap:
            routes.append(current); current, load = [], 0
        current.append(d); load += q
    routes.append(current)
    return routes

def clarke_wright():
    routes = {i: [i] for i in range(1, n_dealers + 1)}
    loads = {i: dealers.loc[i - 1, "packs"] for i in routes}
    where = {i: i for i in routes}
    savings = sorted(((dist[0, i] + dist[0, j] - dist[i, j], i, j)
                      for i in range(1, n_dealers + 1) for j in range(i + 1, n_dealers + 1)), reverse=True)
    for s, i, j in savings:
        ri, rj = where[i], where[j]
        if ri == rj or loads[ri] + loads[rj] > truck_cap:
            continue
        a, b = routes[ri], routes[rj]
        if a[-1] == i and b[0] == j:
            merged = a + b
        elif a[0] == i and b[-1] == j:
            merged = b + a
        elif a[-1] == i and b[-1] == j:
            merged = a + b[::-1]
        elif a[0] == i and b[0] == j:
            merged = a[::-1] + b
        else:
            continue
        routes[ri] = merged; loads[ri] += loads[rj]
        for k in b:
            where[k] = ri
        del routes[rj], loads[rj]
    return list(routes.values())

def two_opt(route):
    best, improved = route[:], True
    while improved:
        improved = False
        for i in range(len(best) - 1):
            for j in range(i + 1, len(best)):
                trial = best[:i] + best[i:j + 1][::-1] + best[j + 1:]
                if route_km(trial) < route_km(best) - 1e-9:
                    best, improved = trial, True
    return best

manual = manual_routes()
smart = [two_opt(r) for r in clarke_wright()]
km_manual = sum(route_km(r) for r in manual)
km_smart = sum(route_km(r) for r in smart)
print(f"Manual: {len(manual)} trucks, {km_manual:,.0f} km")
print(f"Savings + 2-opt: {len(smart)} trucks, {km_smart:,.0f} km  ({1 - km_smart / km_manual:.0%} fewer km)")

fig, axes = plt.subplots(1, 2, figsize=(12, 5.8))
route_cols = [BLUE, ORANGE, AQUA, VIOLET, YELLOW, MAGENTA, GREEN, RED]
for ax, routes, ttl in [(axes[0], manual, f"Manual: {len(manual)} trucks, {km_manual:,.0f} km"),
                        (axes[1], smart, f"Clarke–Wright + 2-opt: {len(smart)} trucks, {km_smart:,.0f} km")]:
    for k, r in enumerate(routes):
        path = pts_all[[0] + r + [0]]
        ax.plot(path[:, 0], path[:, 1], color=route_cols[k % 8], lw=1.8, alpha=0.9)
    ax.scatter(dealers["x"], dealers["y"], s=dealers["packs"] * 2.2, color="white", edgecolor=INK, lw=1.2, zorder=3)
    ax.scatter(0, 0, s=200, marker="s", color=INK, zorder=4)
    ax.text(2.5, -5, "Delhi\nwarehouse", fontsize=9, fontweight="bold")
    ax.set_title(ttl, loc="left", fontsize=11.5, fontweight="bold")
    ax.set_aspect("equal"); ax.set_xticks([]); ax.set_yticks([]); ax.grid(False)
    for s in ax.spines.values(): s.set_visible(False)
titles(fig, f"A savings heuristic cuts route distance by {1 - km_smart / km_manual:.0%}",
       "One line colour per truck; circle size = dealer order. Return legs can then carry backhaul loads instead of running empty",
       "Illustrative dealer locations and order sizes (random seed 7); the method runs unchanged on real dealer coordinates.")
save(fig, "20_routing")

nodes = pd.DataFrame([
    ("Taiwan BMS chips (single region)", 30, 90, 1.00),
    ("Graphite anode (China licences)", 12, 60, 0.60),
    ("C1 cells, China (40%)", 12, 45, 0.40),
    ("Shanghai–Nhava Sheva lane", 12, 35, 0.65),
    ("Chennai plant", 5, 30, 0.43),
    ("Plastic casings (single source)", 10, 21, 1.00),
    ("C2 cells, China (25%)", 12, 40, 0.25),
    ("K cells, Korea (25%)", 12, 30, 0.25),
    ("I cells, India (10%)", 12, 10, 0.10),
], columns=["node", "tts", "ttr", "share"])
nodes["gap_days"] = (nodes["ttr"] - nodes["tts"]).clip(lower=0)
nodes["exposure_cr"] = nodes["gap_days"] * nodes["share"] * revenue_per_day
nodes = nodes.sort_values("exposure_cr", ascending=True).reset_index(drop=True)
print(nodes.sort_values("exposure_cr", ascending=False))

fig, axes = plt.subplots(1, 2, figsize=(11.5, 5.2), sharey=True, gridspec_kw={"width_ratios": [1.6, 1], "wspace": 0.06})
ax = axes[0]
for i, r in nodes.iterrows():
    col = CRIT if r.ttr > r.tts else GOOD
    ax.plot([r.tts, r.ttr], [i, i], color=col, lw=2.5, alpha=0.6, solid_capstyle="round")
    ax.scatter(r.tts, i, s=60, color=INK, zorder=3)
    ax.scatter(r.ttr, i, s=60, color=col, zorder=3)
ax.set_yticks(range(len(nodes)), nodes["node"]); ax.set_xlabel("Days"); ax.grid(axis="y", visible=False)
ax.scatter([], [], color=INK, s=50, label="Time-to-survive (stock cover)")
ax.scatter([], [], color=CRIT, s=50, label="Time-to-recover")
ax.legend(loc="lower right", fontsize=9)
ax2 = axes[1]
ax2.barh(range(len(nodes)), nodes["exposure_cr"], color=[CRIT if v > 0 else GOOD for v in nodes["exposure_cr"]], height=0.55)
for i, v in enumerate(nodes["exposure_cr"]):
    ax2.text(v + 4, i, f"₹{v:,.0f} cr" if v > 0 else "safe", va="center", fontsize=9, fontweight="bold")
ax2.set_xlim(0, nodes["exposure_cr"].max() * 1.3); ax2.set_xlabel("Sales at risk per event (₹ crore)"); ax2.grid(axis="y", visible=False)
titles(fig, "Where a single failure would hurt most",
       "Red gaps = the node takes longer to recover than the stock lasts. Only the Indian cell supplier recovers in time",
       "TTS/TTR are analyst assumptions. Value at risk uses average daily revenue (₹5.1 cr); the Q3 stop actually cost ~3x that per day, so these are floors.")
save(fig, "21_tts_ttr")

rng = np.random.default_rng(42)
years = 10_000

def lane_losses(rate, share, cover):
    total = np.zeros(years)
    counts = rng.poisson(rate, years)
    for y in np.nonzero(counts)[0]:
        durations = rng.lognormal(np.log(18), 0.55, counts[y])
        total[y] = np.clip(durations - cover, 0, None).sum() * share * revenue_per_day
    return total

def graphite_losses(share, cover):
    hit = rng.random(years) < 0.35
    durations = rng.lognormal(np.log(30), 0.5, years)
    return hit * np.clip(durations - cover, 0, None) * share * revenue_per_day

fx_move = rng.normal(0.01, 0.06, years)

def simulate(lanes, graphite_share, graphite_cover, hedge):
    sea = sum(lane_losses(rate, share, cover) for rate, share, cover in lanes)
    graphite = graphite_losses(graphite_share, graphite_cover)
    fx = fx_move * usd_imports_cr * (1 - hedge) + 0.005 * usd_imports_cr * hedge
    return pd.DataFrame({"Sea-lane disruption": sea, "Graphite licensing": graphite, "Currency": fx})

today = simulate([(0.8, 0.65, 12)], 0.60, 12, 0.0)
plan = simulate([(0.8, 0.15, 20), (0.8, 0.30, 20)], 0.35, 25, 0.60)
today_total, plan_total = today.sum(axis=1), plan.sum(axis=1)

cell_spend_cr = 800
extra_buffer_cost = 8 / 365 * cell_spend_cr * 0.18
list_premium_cr = (list_prop / blend_list_now - 1) * cell_spend_cr
reliability_saving_cr = (1 - adj_prop / blend_adj_now) * cell_spend_cr

summary = pd.DataFrame({
    "Today": [today_total.mean(), np.percentile(today_total, 95), today_total[today_total >= np.percentile(today_total, 95)].mean(), today_total.std()],
    "Proposed": [plan_total.mean(), np.percentile(plan_total, 95), plan_total[plan_total >= np.percentile(plan_total, 95)].mean(), plan_total.std()],
}, index=["Expected annual loss (₹ cr)", "1-in-20-year loss, P95 (₹ cr)", "Average of worst 5% (₹ cr)", "Volatility, s.d. (₹ cr)"])
print(summary.round(1))
print(f"\nExpected loss avoided: ₹{today_total.mean() - plan_total.mean():.1f} cr a year")
print(f"Cost of the plan: list-price premium ₹{list_premium_cr:.1f} cr + extra buffer holding ₹{extra_buffer_cost:.1f} cr")
print(f"Offset: reliability saving (fewer expedites, shortfalls) ₹{reliability_saving_cr:.1f} cr")
net = (today_total.mean() - plan_total.mean()) + reliability_saving_cr - list_premium_cr - extra_buffer_cost
print(f"Net expected benefit: ₹{net:.1f} cr a year")

fig, ax = plt.subplots(figsize=(9.5, 4.8))
bins = np.linspace(-60, 260, 70)
for series, col, lab in [(today_total, ORANGE, "Today"), (plan_total, BLUE, "Proposed strategy")]:
    ax.hist(series, bins=bins, color=col, alpha=0.22, histtype="stepfilled")
    ax.hist(series, bins=bins, color=col, lw=1.8, histtype="step", label=lab)
for series, col, name in [(today_total, ORANGE, "Today"), (plan_total, BLUE, "Proposed")]:
    p95 = np.percentile(series, 95)
    ax.axvline(p95, color=col, lw=1.6)
    ax.text(p95 + 2, ax.get_ylim()[1] * (0.9 if name == "Today" else 0.75), f"{name} 1-in-20 year\n₹{p95:.0f} cr", color=col, fontsize=9, fontweight="bold")
ax.set_xlabel("Annual loss from disruption and currency (₹ crore)"); ax.set_ylabel("Simulated years")
ax.legend(loc="upper center"); ax.grid(axis="x", visible=False)
titles(fig, "The proposed strategy shrinks both the average loss and the bad tail",
       f"10,000 simulated years: expected loss ₹{today_total.mean():.0f} cr → ₹{plan_total.mean():.0f} cr; 1-in-20-year loss ₹{np.percentile(today_total, 95):.0f} cr → ₹{np.percentile(plan_total, 95):.0f} cr",
       "Simulated data – parameters are stated assumptions listed in the notebook and report.")
save(fig, "22_monte_carlo_hist")

fig, ax = plt.subplots(figsize=(9.5, 4.6))
xs = np.linspace(0, 250, 300)
for series, col, name in [(today_total, ORANGE, "Today"), (plan_total, BLUE, "Proposed strategy")]:
    ax.plot(xs, [(series > x).mean() * 100 for x in xs], color=col, lw=2.2, label=name)
for x in [60, 100]:
    pt, pp = (today_total > x).mean() * 100, (plan_total > x).mean() * 100
    ax.scatter([x, x], [pt, pp], color=[ORANGE, BLUE], s=50, zorder=3)
    ax.text(x + 3, pt + 2, f"{pt:.0f}%", color=ORANGE, fontweight="bold", fontsize=9.5)
    ax.text(x + 3, pp + 2, f"{pp:.0f}%", color=BLUE, fontweight="bold", fontsize=9.5)
ax.axvline(60, color="#dcdcdc", lw=1); ax.text(61, 92, "Size of the\nQ3 FY26 loss", fontsize=8.5, color=INK2)
ax.set_xlabel("Annual loss (₹ crore)"); ax.set_ylabel("Chance of losing more than this (%)")
ax.set_ylim(0, 100); ax.legend(loc="upper right")
titles(fig, "How likely is another ₹60-crore year?",
       "Exceedance curve: chance that one year's losses go above each amount", "Simulated data.")
save(fig, "23_monte_carlo_exceedance")

fig, ax = plt.subplots(figsize=(9, 4))
parts = pd.DataFrame({"Today": today.mean(), "Proposed": plan.mean()}).T
left = np.zeros(2)
for col_name, col in zip(parts.columns, [VIOLET, YELLOW, AQUA]):
    ax.barh(range(2), parts[col_name], left=left, color=col, height=0.5, label=col_name, edgecolor="white", lw=2)
    for i, v in enumerate(parts[col_name]):
        if v > 4:
            ax.text(left[i] + v / 2, i, f"₹{v:.0f}", ha="center", va="center", color="white", fontweight="bold", fontsize=9.5)
    left += parts[col_name].values
for i, v in enumerate(left):
    ax.text(v + 1.5, i, f"₹{v:.0f} cr", va="center", fontweight="bold")
ax.set_yticks(range(2), parts.index); ax.invert_yaxis(); ax.set_xlabel("Expected annual loss (₹ crore)")
ax.set_xlim(0, left.max() * 1.18); ax.legend(loc="upper center", ncol=3, bbox_to_anchor=(0.5, -0.22)); ax.grid(axis="y", visible=False)
titles(fig, "Where the expected loss comes from", "Average of 10,000 simulated years, split by risk source", "Simulated data.")
save(fig, "24_monte_carlo_sources")

fig, ax = plt.subplots(figsize=(9, 4.4))
move = np.linspace(-0.05, 0.15, 100)
for h, col in [(0, ORANGE), (0.3, YELLOW), (0.6, BLUE)]:
    ax.plot(move * 100, move * usd_imports_cr * (1 - h), color=col, lw=2.2, label=f"{h:.0%} hedged")
ax.axvline(6, color="#dcdcdc", lw=1)
ax.scatter([6, 6], [0.06 * usd_imports_cr, 0.06 * usd_imports_cr * 0.4], color=[ORANGE, BLUE], s=60, zorder=3)
ax.text(5.6, 0.06 * usd_imports_cr + 3, f"FY26 fall of 6%:\n₹{0.06 * usd_imports_cr:.0f} cr unhedged", ha="right", fontsize=9.5, fontweight="bold", color=ORANGE)
ax.text(6.4, 0.06 * usd_imports_cr * 0.4 - 8, f"₹{0.06 * usd_imports_cr * 0.4:.0f} cr at 60% hedged", fontsize=9.5, fontweight="bold", color=BLUE)
ax.axhline(0, color="#bdbdbd", lw=0.8)
ax.set_xlabel("Rupee depreciation against the dollar (%)"); ax.set_ylabel("Extra cost (₹ crore a year)")
ax.legend(loc="upper left")
titles(fig, "A 60% hedge turns a ₹38-crore shock into ₹15 crore",
       "Effect of rupee moves on ₹640 crore of dollar-priced imports")
save(fig, "25_fx_hedge")

roadmap = pd.DataFrame([
    ("Barcodes + GS1 IDs on every pack", 0, 3, "Foundation", "Counterfeits, untracked stock"),
    ("Battery passport (EU) + BPAN (India)", 0, 1.5, "Foundation", "EU exports need it from 18 Feb 2027"),
    ("RFID on pallets & consignment stock", 1, 6, "Foundation", "Ownership disputes with OEMs"),
    ("IoT trackers on containers, temp sensors", 2, 7, "Foundation", "Untracked imports, cell safety"),
    ("AI demand sensing (aftermarket + OEM)", 3, 9, "Intelligence", "34% forecast error"),
    ("Control tower + OEM order tracking", 5, 12, "Intelligence", "Late reports, OEM requests"),
    ("Blockchain for cell provenance", 7, 13, "Intelligence", "Traceability, counterfeit cells"),
    ("Digital twin of network & plants", 11, 18, "Optimisation", "Test plans before spending"),
    ("Route optimisation + backhaul matching", 4, 9, "Intelligence", "Empty returns, 9% freight"),
], columns=["item", "start", "end", "phase", "solves"])
phase_cols = {"Foundation": BLUE, "Intelligence": ORANGE, "Optimisation": AQUA}
roadmap = roadmap.sort_values(["start", "end"]).reset_index(drop=True)

fig, ax = plt.subplots(figsize=(12, 5.4))
for i, r in roadmap.iterrows():
    ax.barh(i, r.end - r.start, left=r.start, color=phase_cols[r.phase], height=0.55)
    ax.text(r.end + 0.2, i, r.solves, va="center", fontsize=8.8, color=INK2)
ax.set_yticks(range(len(roadmap)), roadmap["item"]); ax.invert_yaxis()
ax.set_xlim(0, 24); ax.set_xticks(range(0, 19, 3), [f"M{m}" for m in range(0, 19, 3)])
ax.axvline(1.6, color=CRIT, lw=1.4)
ax.text(1.7, -0.85, "EU battery passport\nmandatory (Feb 2027)", color=CRIT, fontsize=8.5, fontweight="bold", va="bottom")
ax.legend(handles=[Patch(color=c, label=f"Phase: {p}") for p, c in phase_cols.items()], loc="upper center", ncol=3, bbox_to_anchor=(0.4, -0.08))
ax.grid(axis="y", visible=False)
ax.set_ylim(len(roadmap) - 0.4, -1.6)
titles(fig, "18-month technology roadmap: tag it, see it, then optimise it",
       "Each tool is matched to the case problem it solves (grey text); month 0 = January 2027")
save(fig, "26_tech_roadmap")

plan90 = pd.DataFrame([
    ("Hedge 60% of next 6 months' USD imports", 1, 2, "Global"),
    ("Book 8 extra days of cell buffer", 1, 4, "Global"),
    ("Passport/BPAN data model for export SKUs", 1, 8, "Technology"),
    ("Qualify I and K for +20% cell volume", 2, 12, "Suppliers"),
    ("Casing supplier Six Sigma (DMAIC) project", 2, 12, "Suppliers"),
    ("CPFR pilot with the largest OEM", 3, 10, "Planning"),
    ("Run LP shipping plan every month", 3, 4, "Planning"),
    ("Second graphite source: samples & audit", 4, 13, "Global"),
    ("Pack-test bay + changeover fixes at Chennai", 5, 12, "Operations"),
    ("Pilot savings routing in Delhi region", 6, 11, "Operations"),
    ("Control tower v1 on 8 KPIs", 8, 13, "Technology"),
], columns=["task", "start", "end", "stream"])
stream_cols = {"Global": BLUE, "Suppliers": ORANGE, "Planning": AQUA, "Operations": YELLOW, "Technology": MAGENTA}
fig, ax = plt.subplots(figsize=(12, 5))
for i, r in plan90.iterrows():
    ax.barh(i, r.end - r.start + 1, left=r.start - 0.5, color=stream_cols[r.stream], height=0.55)
ax.set_yticks(range(len(plan90)), plan90["task"]); ax.invert_yaxis()
ax.set_xticks(range(1, 14), [f"W{w}" for w in range(1, 14)]); ax.set_xlim(0.3, 13.7)
for d, lab in [(4.5, "Day 30"), (8.5, "Day 60"), (13.5, "Day 90")]:
    ax.axvline(d, color="#d0d0d0", lw=1); ax.text(d, -1.0, lab, ha="center", fontsize=9, color=INK2, fontweight="bold")
ax.legend(handles=[Patch(color=c, label=k) for k, c in stream_cols.items()], loc="upper center", ncol=5, bbox_to_anchor=(0.45, -0.08)); ax.grid(axis="y", visible=False); ax.set_ylim(len(plan90) - 0.4, -1.5)
titles(fig, "The first 90 days", "Quick wins on currency and buffers first, then suppliers, planning and visibility")
save(fig, "27_plan_90_days")

checks = {
    "Demand met exactly": np.allclose(base["plan"].sum(axis=0), demand),
    "No plant over capacity": (base["plan"].sum(axis=1) <= capacity + 1e-6).all(),
    "Stress plan feasible": np.allclose(stress["plan"].sum(axis=0), demand),
    "Cost check by hand": abs((base["plan"] * ship_cost).values.sum() - base["cost"]) < 1,
    "Shadow price = cost rise per pack": abs((stress["cost"] - base["cost"]) / 2000 - base["capacity_shadow"]["Chennai"]) < 1e-6,
    "Every routing route within truck capacity": all(dealers.loc[[d - 1 for d in r], "packs"].sum() <= truck_cap for r in smart),
    "Every dealer visited once": sorted(d for r in smart for d in r) == list(range(1, n_dealers + 1)),
}
print(pd.Series(checks, name="passed"))
