"""Ultra-realistic synthetic supermarket demand generator.

The demo store carries 36 SKUs across 12 departments. Each SKU has a realistic
price, margin, supplier lead time, shelf life and demand velocity. Daily demand
is built from:

    base demand * growth trend * weekday pattern * annual season
    * holiday ramp * payday bump * promo price elasticity * temperature effect
    * multiplicative noise

Occasional stockouts censor recorded sales (the product had demand but could not
be sold), which makes the series behave like real retail data instead of a clean
curve. Everything is deterministic for a given seed and needs no external files.
"""
import numpy as np
import pandas as pd

# Re-exported for backwards compatibility; the single source of truth is config.py.
from config import HORIZON, HOLDOUT, SEED

# ---------------------------------------------------------------------------
# Department-level weekday shapes (Mon..Sun). Individual SKUs inherit one and
# can still override any parameter through _product().
# ---------------------------------------------------------------------------
W_DAIRY = [1.10, 0.95, 0.92, 0.95, 1.02, 1.12, 1.14]
W_BAKERY = [1.05, 0.95, 0.93, 0.95, 1.00, 1.15, 1.10]
W_PRODUCE = [0.95, 0.90, 0.92, 0.95, 1.05, 1.25, 1.20]
W_MEAT = [0.82, 0.84, 0.90, 0.98, 1.12, 1.28, 1.30]
W_FROZEN = [0.90, 0.88, 0.92, 0.96, 1.08, 1.30, 1.24]
W_BEVERAGES = [0.90, 0.86, 0.90, 0.96, 1.10, 1.28, 1.20]
W_SNACKS = [0.86, 0.84, 0.90, 0.96, 1.10, 1.34, 1.30]
W_STAPLES = [0.88, 0.88, 0.92, 0.96, 1.02, 1.20, 1.16]
W_HOUSEHOLD = [0.92, 0.93, 0.95, 0.98, 1.00, 1.12, 1.10]
W_CARE = [0.95, 0.94, 0.96, 0.98, 1.00, 1.08, 1.07]
W_PET = [0.95, 0.94, 0.95, 0.97, 1.00, 1.08, 1.07]
W_SEASONAL = [0.90, 0.86, 0.90, 0.95, 1.05, 1.30, 1.25]


def _product(pid, name, category, base, price, cost, lead, shelf, stock_days, max_cover,
             weekly, season, temp, promo, holiday, noise, stockout=0.010, growth=0.05):
    """Build a complete SKU spec from realistic retail attributes."""
    return dict(
        id=pid, name=name, category=category, legacy_model=None,
        base=base, price=price, cost=cost, lead=lead, shelf=shelf,
        stock_days=stock_days, max_cover=max_cover, on_order=0,
        weekly=weekly, season=season, temp=temp, promo=promo,
        holiday=holiday, noise=noise, stockout=stockout, growth=growth,
    )


PRODUCTS = [
    # --- Dairy -------------------------------------------------------------
    _product("milk", "Fresh Milk 1L", "Dairy", 240, 1.20, 0.85, 2, 5, 1.6, 6,
             W_DAIRY, 0.03, 0.000, 0.30, 0.05, 0.060, stockout=0.008),
    _product("yogurt", "Greek Yogurt 500g", "Dairy", 82, 3.60, 2.20, 3, 21, 2.3, 12,
             W_DAIRY, 0.08, 0.006, 0.80, 0.16, 0.110, stockout=0.012),
    _product("eggs", "Free Range Eggs 12 Pack", "Dairy", 125, 4.20, 2.75, 2, 28, 4.5, 18,
             W_DAIRY, 0.03, 0.000, 0.45, 0.12, 0.080, stockout=0.010),
    # --- Bakery ------------------------------------------------------------
    _product("bread", "Sliced Bread", "Bakery", 310, 1.80, 1.05, 1, 3, 3.8, 3,
             W_BAKERY, 0.02, 0.000, 0.50, 0.10, 0.110, stockout=0.010),
    _product("croissants", "Butter Croissants 4 Pack", "Bakery", 65, 3.20, 1.80, 1, 4, 2.0, 4,
             W_BAKERY, 0.05, 0.000, 0.70, 0.12, 0.120, stockout=0.015),
    _product("bagels", "Whole Wheat Bagels 6 Pack", "Bakery", 48, 2.90, 1.60, 2, 7, 5.0, 7,
             W_BAKERY, 0.03, 0.000, 0.50, 0.10, 0.100, stockout=0.012),
    # --- Produce -----------------------------------------------------------
    _product("apples", "Gala Apples 1kg", "Produce", 105, 3.40, 2.00, 2, 18, 3.2, 12,
             W_PRODUCE, 0.16, 0.003, 0.60, 0.12, 0.100, stockout=0.015),
    _product("bananas", "Bananas 1kg", "Produce", 190, 1.30, 0.70, 2, 7, 2.5, 7,
             W_PRODUCE, 0.10, 0.002, 0.50, 0.10, 0.120, stockout=0.018),
    _product("spinach", "Fresh Baby Spinach 250g", "Produce", 55, 3.20, 1.80, 1, 4, 1.2, 4,
             W_PRODUCE, 0.20, -0.004, 0.40, 0.10, 0.130, stockout=0.020),
    # --- Meat & Seafood ----------------------------------------------------
    _product("chicken", "Chicken Breast 1kg", "Meat & Seafood", 74, 8.90, 6.10, 2, 5, 1.4, 4,
             W_MEAT, 0.04, 0.000, 0.55, 0.20, 0.120, stockout=0.018),
    _product("beef", "Lean Ground Beef 500g", "Meat & Seafood", 52, 7.50, 5.20, 3, 5, 1.6, 4,
             W_MEAT, 0.05, 0.000, 0.50, 0.18, 0.130, stockout=0.018),
    _product("salmon", "Atlantic Salmon Fillet 250g", "Meat & Seafood", 34, 12.50, 8.80, 3, 3, 1.3, 3,
             W_MEAT, 0.06, 0.000, 0.45, 0.22, 0.140, stockout=0.020),
    # --- Frozen ------------------------------------------------------------
    _product("icecream", "Ice Cream Tub 1L", "Frozen", 70, 4.80, 3.00, 3, 180, 2.0, 14,
             W_FROZEN, 0.55, 0.045, 0.90, 0.15, 0.100, stockout=0.012),
    _product("peas", "Frozen Garden Peas 1kg", "Frozen", 60, 2.40, 1.30, 4, 365, 8.0, 30,
             W_FROZEN, 0.20, 0.000, 0.60, 0.12, 0.100, stockout=0.012),
    _product("pizza", "Frozen Margherita Pizza", "Frozen", 55, 5.50, 3.40, 3, 270, 5.0, 14,
             W_FROZEN, 0.10, 0.000, 1.00, 0.15, 0.110, stockout=0.014),
    # --- Beverages ---------------------------------------------------------
    _product("soda", "Soft Drink 2L", "Beverages", 180, 2.10, 1.30, 3, 270, 2.4, 14,
             W_BEVERAGES, 0.20, 0.030, 1.60, 0.25, 0.080, stockout=0.010),
    _product("oj", "Orange Juice 1L", "Beverages", 90, 3.50, 2.10, 2, 10, 1.8, 10,
             W_BEVERAGES, 0.12, 0.010, 0.90, 0.15, 0.100, stockout=0.014),
    _product("coffee", "Ground Coffee 250g", "Beverages", 46, 6.80, 4.20, 5, 270, 8.0, 30,
             W_BEVERAGES, 0.06, 0.000, 1.10, 0.30, 0.120, stockout=0.012),
    # --- Snacks ------------------------------------------------------------
    _product("chips", "Potato Chips 150g", "Snacks", 210, 1.90, 1.10, 3, 120, 13.0, 12,
             W_SNACKS, 0.06, 0.000, 1.40, 0.30, 0.090, stockout=0.012),
    _product("chocolate", "Milk Chocolate Bar 100g", "Snacks", 140, 1.60, 0.90, 4, 180, 10.0, 18,
             W_SNACKS, 0.10, 0.000, 1.20, 0.35, 0.100, stockout=0.014),
    _product("peanuts", "Salted Peanuts 300g", "Snacks", 45, 3.10, 1.80, 5, 270, 12.0, 30,
             W_SNACKS, 0.04, 0.000, 0.80, 0.20, 0.100, stockout=0.014),
    # --- Staples -----------------------------------------------------------
    _product("rice", "Basmati Rice 5kg", "Staples", 95, 9.50, 7.10, 4, 365, 9.0, 30,
             W_STAPLES, 0.04, 0.000, 0.50, 0.08, 0.070, stockout=0.008),
    _product("pasta", "Pasta 500g", "Staples", 68, 1.70, 0.95, 4, 365, 12.0, 35,
             W_STAPLES, 0.04, 0.000, 0.90, 0.18, 0.090, stockout=0.010),
    _product("oliveoil", "Extra Virgin Olive Oil 750ml", "Staples", 40, 8.90, 6.20, 6, 540, 15.0, 45,
             W_STAPLES, 0.05, 0.000, 0.60, 0.15, 0.100, stockout=0.012),
    # --- Household ---------------------------------------------------------
    _product("detergent", "Laundry Detergent 2L", "Household", 31, 8.50, 5.60, 7, 730, 18.0, 60,
             W_HOUSEHOLD, 0.03, 0.000, 1.25, 0.35, 0.100, stockout=0.012),
    _product("papertowels", "Paper Towels 6 Roll Pack", "Household", 39, 5.20, 3.10, 5, 730, 9.0, 40,
             W_HOUSEHOLD, 0.02, 0.000, 0.85, 0.25, 0.090, stockout=0.010),
    _product("dishsoap", "Dish Soap 500ml", "Household", 44, 2.70, 1.50, 4, 540, 10.0, 40,
             W_HOUSEHOLD, 0.04, 0.000, 0.80, 0.20, 0.100, stockout=0.012),
    # --- Personal Care -----------------------------------------------------
    _product("toothpaste", "Toothpaste 100ml", "Personal Care", 48, 3.90, 2.20, 5, 730, 14.0, 45,
             W_CARE, 0.04, 0.000, 0.70, 0.15, 0.090, stockout=0.010),
    _product("shampoo", "Shampoo 400ml", "Personal Care", 36, 5.50, 3.20, 6, 730, 12.0, 45,
             W_CARE, 0.05, 0.000, 0.80, 0.18, 0.100, stockout=0.012),
    _product("soap", "Bar Soap 4 Pack", "Personal Care", 30, 2.40, 1.30, 5, 730, 16.0, 50,
             W_CARE, 0.03, 0.000, 0.60, 0.12, 0.090, stockout=0.010),
    # --- Pet ---------------------------------------------------------------
    _product("dogfood", "Dry Dog Food 3kg", "Pet", 26, 12.90, 9.10, 7, 365, 15.0, 45,
             W_PET, 0.04, 0.000, 0.60, 0.20, 0.090, stockout=0.010),
    _product("catpouches", "Cat Food Pouches 12 Pack", "Pet", 40, 8.50, 5.90, 6, 270, 9.0, 30,
             W_PET, 0.05, 0.000, 0.70, 0.22, 0.100, stockout=0.012),
    _product("catlitter", "Clumping Cat Litter 10L", "Pet", 18, 7.50, 4.80, 8, 730, 20.0, 60,
             W_PET, 0.03, 0.000, 0.50, 0.15, 0.090, stockout=0.010),
    # --- Seasonal ----------------------------------------------------------
    _product("sweets", "Festive Sweets Box", "Seasonal", 38, 12.00, 7.50, 5, 60, 20.0, 35,
             W_SEASONAL, 0.15, 0.000, 0.80, 1.80, 0.120, stockout=0.025, growth=0.03),
    _product("hotcross", "Hot Cross Buns 6 Pack", "Seasonal", 30, 2.50, 1.30, 2, 7, 4.0, 7,
             W_SEASONAL, 0.10, 0.000, 0.50, 1.20, 0.120, stockout=0.020, growth=0.03),
    _product("cider", "Sparkling Cider 750ml", "Seasonal", 22, 6.90, 4.30, 5, 270, 8.0, 30,
             W_SEASONAL, 0.12, 0.000, 0.70, 1.00, 0.110, stockout=0.018, growth=0.03),
]


def _nth_weekday(year, month, weekday, n):
    d = pd.Timestamp(year=year, month=month, day=1)
    d += pd.Timedelta(days=(weekday - d.weekday()) % 7)
    return d + pd.Timedelta(weeks=n - 1)


def _last_weekday(year, month, weekday):
    d = pd.Timestamp(year=year, month=month, day=1) + pd.offsets.MonthEnd(0)
    return d - pd.Timedelta(days=(d.weekday() - weekday) % 7)


def holiday_table(years):
    """US calendar of holidays and retail events used for enrichment.

    Each row is (name, date). The demand-lift derived from this table feeds the
    models automatically for both synthetic data and any CSV source.
    """
    rows = []
    for y in years:
        thanksgiving = _nth_weekday(y, 11, 3, 4)
        rows += [
            ("New Year", pd.Timestamp(y, 1, 1)),
            ("Martin Luther King Jr. Day", _nth_weekday(y, 1, 0, 3)),
            ("Valentine's Day", pd.Timestamp(y, 2, 14)),
            ("Presidents' Day", _nth_weekday(y, 2, 0, 3)),
            ("Memorial Day", _last_weekday(y, 5, 0)),
            ("Juneteenth", pd.Timestamp(y, 6, 19)),
            ("Independence Day", pd.Timestamp(y, 7, 4)),
            ("Labor Day", _nth_weekday(y, 9, 0, 1)),
            ("Halloween", pd.Timestamp(y, 10, 31)),
            ("Columbus Day", _nth_weekday(y, 10, 0, 2)),
            ("Veterans Day", pd.Timestamp(y, 11, 11)),
            ("Thanksgiving", thanksgiving),
            ("Black Friday", thanksgiving + pd.Timedelta(days=1)),
            ("Cyber Monday", thanksgiving + pd.Timedelta(days=4)),
            ("Christmas", pd.Timestamp(y, 12, 25)),
            ("New Year's Eve", pd.Timestamp(y, 12, 31)),
        ]
    return pd.DataFrame(rows, columns=["holiday", "ds"])


def _holiday_lift(dates, hol):
    """Ramp-up before the holiday (7 days), spike on the day, small dip after."""
    out = np.zeros(len(dates))
    for d in hol["ds"]:
        delta = (dates - d).days.values
        out += np.where((delta >= -7) & (delta <= 0), np.exp(delta / 3.0), 0)
        out -= np.where((delta > 0) & (delta <= 2), 0.15, 0)
    return out


def generate(seed=SEED, products=None):
    """Return the full timeline (3 years of history + HORIZON future days)."""
    products = products or PRODUCTS
    rng = np.random.default_rng(seed)
    end = pd.Timestamp.today().normalize() - pd.Timedelta(days=1)
    dates = pd.date_range(end - pd.Timedelta(days=3 * 365 - 1), end + pd.Timedelta(days=HORIZON))
    n = len(dates)
    hol = holiday_table(range(dates[0].year, dates[-1].year + 1))
    hl = _holiday_lift(dates, hol)
    doy = dates.dayofyear.values
    # Temperature: annual cycle plus realistic day-to-day weather noise.
    temp = 22 + 9 * np.sin(2 * np.pi * (doy - 110) / 365) + rng.normal(0, 2.2, n)
    # Payday: households spend a little more at the start and middle of the month.
    day_of_month = dates.day.values
    payday = np.where((day_of_month == 1) | (day_of_month == 15), 1.06,
                      np.where((day_of_month == 2) | (day_of_month == 16), 1.02, 1.0))
    elapsed_years = np.arange(n) / 365.0
    frames = []

    for p in products:
        # Planned promotions: blocks of 3-7 days, ~14% of days, 10-30% off.
        disc = np.zeros(n)
        i = int(rng.integers(5, 20))
        while i < n:
            length = int(rng.integers(3, 8))
            disc[i:i + length] = rng.choice([0.10, 0.15, 0.20, 0.25, 0.30])
            i += length + int(rng.integers(14, 40))

        season = 1 + p["season"] * np.sin(2 * np.pi * (doy - 100) / 365)
        growth = 1 + p.get("growth", 0.05) * elapsed_years
        weekly = np.array(p["weekly"])[dates.dayofweek.values]
        tempfx = np.exp(p["temp"] * (temp - 22))
        # Shelf prices drift up slowly over time and fall with each promotion.
        price = np.round(p["price"] * (1 - disc) * (1 + 0.03 * elapsed_years), 2)

        lam = (p["base"] * growth * weekly * season * tempfx
               * (1 + p["holiday"] * hl) * payday
               * (1 + p["promo"] * disc * 3)
               * rng.lognormal(0, p["noise"], n))
        sales = rng.poisson(np.maximum(lam, 1)).astype(float)

        # Stockouts: on a small share of days the shelf is empty, so recorded
        # sales are censored (the customer demand existed but was not served).
        stockout_days = rng.random(n) < float(p.get("stockout", 0.01))
        censored = stockout_days & (rng.random(n) < 0.75)
        sales = np.where(censored, np.floor(sales * rng.uniform(0, 0.4, n)), sales)

        frames.append(pd.DataFrame(dict(
            date=dates, product=p["id"], sales=sales, discount=disc,
            price=price, temp=np.round(temp, 1), holiday_lift=hl,
            stockout=censored.astype(int),
        )))

    df = pd.concat(frames, ignore_index=True)
    return df, end, hol
