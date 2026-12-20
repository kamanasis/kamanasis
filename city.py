"""Draws your last year of GitHub contributions as a night skyline (city.svg).
One building per week, one window per day. Run with --sample for made-up data."""
import datetime as dt, json, math, os, random, sys, urllib.request

def fetch():
    query = """query($u:String!){user(login:$u){contributionsCollection{contributionCalendar{
      totalContributions weeks{contributionDays{date contributionCount contributionLevel}}}}}}"""
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        json.dumps({"query": query, "variables": {"u": os.environ["GH_USER"]}}).encode(),
        {"Authorization": "bearer " + os.environ["GH_TOKEN"]})
    data = json.load(urllib.request.urlopen(req, timeout=30))
    if data.get("errors"):
        sys.exit(str(data["errors"]))
    cal = data["data"]["user"]["contributionsCollection"]["contributionCalendar"]
    drawn = sum(d["contributionCount"] for w in cal["weeks"] for d in w["contributionDays"])
    if drawn != cal["totalContributions"]:      # never publish a city that disagrees with GitHub
        sys.exit(f"Calendar mismatch: days add up to {drawn}, GitHub says {cal['totalContributions']}")
    return cal["weeks"]

# GitHub's own shade for each day, so a window always matches the square in your chart
LEVELS = {"NONE": "#0d1230", "FIRST_QUARTILE": "#2f6bd8", "SECOND_QUARTILE": "#58c4ff",
          "THIRD_QUARTILE": "#ffa53d", "FOURTH_QUARTILE": "#fff3b0"}

def sample():
    r, today = random.Random(7), dt.date.today()
    day = today - dt.timedelta(days=364)
    day -= dt.timedelta(days=(day.weekday() + 1) % 7)   # weeks start on Sunday
    weeks = []
    while day <= today:
        if not weeks or day.weekday() == 6:
            weeks.append({"contributionDays": []})
            busy = r.random()
        count = r.randint(1, 9) if r.random() < busy * .8 else 0
        level = list(LEVELS)[(count + 1) // 2 if count < 7 else 4]
        weeks[-1]["contributionDays"].append(
            {"date": day.isoformat(), "contributionCount": count, "contributionLevel": level})
        day += dt.timedelta(days=1)
    return weeks

def moon_phase(now):
    """Real moon phase at a given UTC time: (fraction lit 0..1, is it waxing).
    Uses the formula from Jean Meeus, Astronomical Algorithms, chapter 48."""
    T = (now - dt.datetime(2000, 1, 1, 12, tzinfo=dt.timezone.utc)).total_seconds() / 86400 / 36525
    D = math.radians(297.8501921 + 445267.1114034 * T)    # moon's mean elongation
    M = math.radians(357.5291092 + 35999.0502909 * T)     # sun's mean anomaly
    m = math.radians(134.9633964 + 477198.8675055 * T)    # moon's mean anomaly
    angle = (180 - math.degrees(D) - 6.289 * math.sin(m) + 2.100 * math.sin(M)
             - 1.274 * math.sin(2 * D - m) - 0.658 * math.sin(2 * D)
             - 0.214 * math.sin(2 * m) - 0.110 * math.sin(D))
    lit = (1 + math.cos(math.radians(angle))) / 2
    waxing = (180 - angle) % 360 < 180
    return lit, waxing

CITY, LAT, LON = "Kolkata", 22.5726, 88.3639

# Meeus, Astronomical Algorithms, chapter 47 (Tables 47.A and 47.B main terms)
_MOON_LR = (
    (0, 0, 1, 0, 6288774, -20905355), (2, 0, -1, 0, 1274027, -3699111),
    (2, 0, 0, 0, 658314, -2955968), (0, 0, 2, 0, 213618, -569925),
    (0, 1, 0, 0, -185116, 48888), (0, 0, 0, 2, -114332, -3149),
    (2, 0, -2, 0, 58793, 246158), (2, -1, -1, 0, 57066, -152138),
    (2, 0, 1, 0, 53322, -170733), (2, -1, 0, 0, 45758, -204586),
    (0, 1, -1, 0, -40923, -129620), (1, 0, 0, 0, -34720, 108743),
    (0, 1, 1, 0, -30383, 104755), (2, 0, 0, -2, 15327, 10321),
    (0, 0, 1, 2, -12528, 0), (0, 0, 1, -2, 10980, 79661),
    (4, 0, -1, 0, 10675, -34782), (0, 0, 3, 0, 10034, -23210),
    (4, 0, -2, 0, 8548, -21636), (2, 1, -1, 0, -7888, 24208),
    (2, 1, 0, 0, -6766, 30824), (1, 0, -1, 0, -5163, -8379),
    (1, 1, 0, 0, 4987, -16675), (2, -1, 1, 0, 4036, -12831),
    (2, 0, 2, 0, 3994, -10445), (4, 0, 0, 0, 3861, -11650),
    (2, 0, -3, 0, 3665, 14403), (0, 1, -2, 0, -2689, -7003),
    (2, 0, -1, 2, -2602, 0), (2, -1, -2, 0, 2390, 10056),
)
_MOON_B = (
    (0, 0, 0, 1, 5128122), (0, 0, 1, 1, 280602), (0, 0, 1, -1, 277693),
    (2, 0, 0, -1, 173237), (2, 0, -1, 1, 55413), (2, 0, -1, -1, 46271),
    (2, 0, 0, 1, 32573), (0, 0, 2, 1, 17198), (2, 0, 1, -1, 9266),
    (0, 0, 2, -1, 8822), (2, -1, 0, -1, 8216), (2, 0, -2, -1, 4324),
    (2, 0, 1, 1, 4200), (2, 1, 0, -1, -3359), (2, -1, -1, 1, 2463),
    (2, -1, 0, 1, 2211), (2, -1, -1, -1, 2065), (0, 1, -1, -1, -1870),
    (4, 0, -1, -1, 1828), (0, 1, 0, 1, -1794),
)

def moon_pos(now, lat=LAT, lon=LON):
    """Topocentric apparent (altitude_deg, hour_angle_deg) for (lat, lon) at UTC `now`.
    Uses Jean Meeus, Astronomical Algorithms, chapters 12, 13, 22, 40 and 47."""
    days_j2000 = (now - dt.datetime(2000, 1, 1, 12, tzinfo=dt.timezone.utc)).total_seconds() / 86400.0
    T = (days_j2000 + 69.0 / 86400.0) / 36525.0
    Lp = 218.3164477 + 481267.88123421 * T - 0.0015786 * T**2 + T**3 / 538841 - T**4 / 65194000
    D = math.radians(297.8501921 + 445267.1114034 * T - 0.0018819 * T**2 + T**3 / 545868)
    M = math.radians(357.5291092 + 35999.0502909 * T - 0.0001536 * T**2)
    m = math.radians(134.9633964 + 477198.8675055 * T + 0.0087414 * T**2 + T**3 / 69699)
    F = math.radians(93.2720950 + 483202.0175233 * T - 0.0036539 * T**2)
    E = 1.0 - 0.002516 * T - 0.0000074 * T**2
    A1 = math.radians(119.75 + 131.849 * T)
    A2 = math.radians(53.09 + 479264.290 * T)
    A3 = math.radians(313.45 + 481266.484 * T)

    sl = 3958 * math.sin(A1) + 1962 * math.sin(math.radians(Lp) - F) + 318 * math.sin(A2)
    sr = 0
    for d, cm, cm_, cf, cl, cr in _MOON_LR:
        e_fac = E if abs(cm) == 1 else (E * E if abs(cm) == 2 else 1.0)
        arg = d * D + cm * M + cm_ * m + cf * F
        sl += cl * e_fac * math.sin(arg)
        if cr:
            sr += cr * e_fac * math.cos(arg)
    sb = -2235 * math.sin(math.radians(Lp)) + 382 * math.sin(A3) + 175 * math.sin(A1 - F) + 175 * math.sin(A1 + F) + 127 * math.sin(math.radians(Lp) - m) - 115 * math.sin(math.radians(Lp) + m)
    for d, cm, cm_, cf, cb in _MOON_B:
        e_fac = E if abs(cm) == 1 else (E * E if abs(cm) == 2 else 1.0)
        sb += cb * e_fac * math.sin(d * D + cm * M + cm_ * m + cf * F)

    lam = math.radians(Lp + sl / 1e6)
    beta = math.radians(sb / 1e6)
    dist_km = 385000.56 + sr / 1000.0
    eps = math.radians(23.4392911 - 0.0130042 * T)

    ra = math.atan2(math.sin(lam) * math.cos(eps) - math.tan(beta) * math.sin(eps), math.cos(lam))
    dec = math.asin(math.sin(beta) * math.cos(eps) + math.cos(beta) * math.sin(eps) * math.sin(lam))

    gmst = (280.46061837 + 360.98564736629 * days_j2000 + 0.000387933 * (days_j2000 / 36525.0)**2) % 360.0
    ha = math.radians(((gmst + lon - math.degrees(ra) + 180.0) % 360.0) - 180.0)
    phi = math.radians(lat)

    sin_h = math.sin(phi) * math.sin(dec) + math.cos(phi) * math.cos(dec) * math.cos(ha)
    h_geo = math.asin(max(-1.0, min(1.0, sin_h)))
    pi = math.asin(6378.14 / dist_km)
    h_topo = math.degrees(h_geo - pi * math.cos(h_geo))
    if h_topo > -0.6:
        # Bennett atmospheric refraction (degrees)
        h_topo += 1.02 / math.tan(math.radians(h_topo + 10.3 / (h_topo + 5.11))) / 60.0
    return h_topo, math.degrees(ha)

def moon(now, cx=812, cy=46, r=18):
    """The moon, fixed in the upper right corner, showing the real phase at `now`.
    Lit on the right while waxing (northern hemisphere). The label says if it is up over CITY."""
    lit, waxing = moon_phase(now)
    alt, _ = moon_pos(now)
    side = "waxing" if waxing else "waning"
    if lit < .01: name = "new moon"
    elif lit > .99: name = "full moon"
    elif .46 <= lit <= .54: name = "first quarter" if waxing else "last quarter"
    else: name = f"{side} {'crescent' if lit < .5 else 'gibbous'}"
    where = f"up over {CITY}" if alt > 0 else f"below {CITY}'s horizon"
    flip = "" if waxing else f' transform="translate({2 * cx} 0) scale(-1 1)"'
    shape = (f"M{cx} {cy - r}A{r} {r} 0 0 1 {cx} {cy + r}"
             f"A{r * abs(1 - 2 * lit):.2f} {r} 0 0 {int(lit > .5)} {cx} {cy - r}Z")
    disc = (f'<circle cx="{cx}" cy="{cy}" r="40" fill="url(#glow)" opacity="{.45 + .55 * lit:.2f}"/>'
            f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="#2b3357" stroke="#6b74a8" stroke-width="1"/>'
            f'<path d="{shape}" fill="#f0e6c0"{flip}/>')
    if name != "new moon":      # a fine bright edge, so a very thin crescent can still be seen
        disc += (f'<path d="M{cx} {cy - r}A{r} {r} 0 0 1 {cx} {cy + r}" fill="none" stroke="#f0e6c0" '
                 f'stroke-width="1.5" stroke-linecap="round"{flip}/>')
    label = "".join(f'<text x="{cx - 28}" y="{y}" text-anchor="end" style="font-size:11px">{text}</text>'
                    for y, text in ((34, f"{name} · {lit:.0%} lit"), (50, where)))
    return disc, label

# spots the contribution city must keep clear of stars: spire tips and the bridge
SPIRES = ((332, 62), (596, 46), (462, 76), (84, 44))
def star_blocked(sx, sy):
    return (98 < sx < 310 and sy > 88) or any(abs(sx - cx) < 14 and sy > top - 8 for cx, top in SPIRES)

def nyc_skyline():
    """New York backdrop (Liberty, Brooklyn Bridge, Empire State, Chrysler, One WTC) drawn behind the contribution city."""
    G = 240                       # the waterline, same as the real drawing
    FAR, NEAR = "#0f1429", "#151b36"

    # ---- landmarks (all drawn from simple shapes, standing on the waterline) ----
    def empire_state(cx):
        return (f'<path fill="{NEAR}" d="M{cx-17} {G}V132H{cx-12}V118H{cx-8}V106H{cx-4}V98H{cx-1.5}V70H{cx+1.5}V98H{cx+4}'
                f'V106H{cx+8}V118H{cx+12}V132H{cx+17}V{G}Z"/>'
                f'<circle class="beacon" cx="{cx}" cy="68" r="1.6" fill="#ff5f57"/>')

    def one_wtc(cx):
        return (f'<path fill="{NEAR}" d="M{cx-15} {G}V150L{cx-2.5} 100L{cx-1} 52H{cx+1}L{cx+2.5} 100L{cx+15} 150V{G}Z"/>'
                f'<circle class="beacon" cx="{cx}" cy="51" r="1.6" fill="#ff5f57"/>')

    def chrysler(cx):
        tiers = "".join(f'<path fill="{NEAR}" d="M{cx-w} {y1}Q{cx} {y0-6} {cx+w} {y1}V{y1+7}H{cx-w}Z"/>'
                        for w, y0, y1 in ((10, 134, 142), (8, 126, 134), (6, 119, 127), (4.2, 112, 120)))
        return (f'<rect x="{cx-11}" y="142" width="22" height="{G-142}" fill="{NEAR}"/>{tiers}'
                f'<path fill="{NEAR}" d="M{cx-1} 108L{cx} 80L{cx+1} 108Z"/>')

    def liberty(cx):
        rays = "".join(f'<path d="M{cx} 80L{cx+dx} {80-dy}" stroke="{NEAR}" stroke-width="1.1"/>'
                       for dx, dy in ((-5, 4), (-3.5, 6.5), (-1.2, 7.5), (1.2, 7.5), (3.5, 6.5), (5, 4)))
        return (f'<rect x="{cx-9}" y="128" width="18" height="{G-128}" fill="{NEAR}"/>'
                f'<path fill="{NEAR}" d="M{cx-8} 128L{cx-6} 98Q{cx-5} 88 {cx-2} 86H{cx+2}Q{cx+5} 88 {cx+6} 98L{cx+8} 128Z"/>'
                f'<circle cx="{cx}" cy="81" r="3.4" fill="{NEAR}"/>{rays}'
                f'<path d="M{cx+4} 90L{cx+9} 70L{cx+9.5} 58" stroke="{NEAR}" stroke-width="2.6" fill="none" stroke-linecap="round"/>'
                f'<rect x="{cx+7.6}" y="55" width="3.6" height="4" fill="{NEAR}"/>'
                f'<path class="flame" d="M{cx+9.4} 48Q{cx+12} 53 {cx+9.4} 55.5Q{cx+6.8} 53 {cx+9.4} 48Z" fill="#ffc857"/>'
                f'<rect x="{cx-9.5}" y="93" width="4.5" height="7" fill="{NEAR}"/>')

    def water_tank(x, top):
        return (f'<path d="M{x+1} {top}v7M{x+9} {top}v7" stroke="{NEAR}" stroke-width="1.2"/>'
                f'<rect x="{x}" y="{top-11}" width="10" height="11" fill="{NEAR}"/>'
                f'<path d="M{x-1} {top-11}L{x+5} {top-17}L{x+11} {top-11}Z" fill="{NEAR}"/>')

    LAND = {"liberty": (84, 14), "esb": (332, 18), "chrysler": (462, 13), "wtc": (596, 16)}   # centre, half-width
    keep_clear = [(c - w - 4, c + w + 4) for c, w in LAND.values()]
    bridge_clear = [(102, 306)]


    BR = "#1d2550"
    def brooklyn_bridge(a=104, b=302, t1=140, t2=245, deck=148, top=98):
        def tower(cx):
            # two stone piers with pointed gothic arches, evenodd so the sky shows through
            o = f"M{cx-9} {deck+6}V{top+8}L{cx-6} {top+8}L{cx-5} {top}H{cx+5}L{cx+6} {top+8}L{cx+9} {top+8}V{deck+6}Z"
            h1 = f"M{cx-3.2} {deck+6}V{top+34}Q{cx-3.2} {top+27} {cx} {top+21}Q{cx+3.2} {top+27} {cx+3.2} {top+34}V{deck+6}Z"
            h2 = f"M{cx-2.6} {top+17}V{top+13}Q{cx-2.6} {top+9} {cx} {top+5}Q{cx+2.6} {top+9} {cx+2.6} {top+13}V{top+17}Z"
            return f'<path fill="{BR}" fill-rule="evenodd" d="{o}{h1}{h2}"/>'
        mid = (t1 + t2) / 2
        cab = (f'<path d="M{a} {deck}Q{(a+t1)/2} {(deck+top+3)/2+7} {t1} {top+3}Q{mid} {top+80} {t2} {top+3}Q{(t2+b)/2} {(deck+top+3)/2+7} {b} {deck}"'
               f' fill="none" stroke="{BR}" stroke-width="1.5"/>')
        stays = []
        for k in range(1, 9):
            dx = k * (t2 - t1) / 18                      # fan across the main span
            stays.append(f"M{t1} {top+4}L{t1+dx:.1f} {deck}M{t2} {top+4}L{t2-dx:.1f} {deck}")
            sx = k * (t1 - a) / 9                        # fan down the side spans
            stays.append(f"M{t1} {top+4}L{t1-sx:.1f} {deck}M{t2} {top+4}L{t2+k*(b-t2)/9:.1f} {deck}")
        stay = f'<path d="{"".join(stays)}" stroke="{BR}" stroke-width=".55" opacity=".85" fill="none"/>'
        road = f'<rect x="{a}" y="{deck-1}" width="{b-a}" height="4" fill="{BR}"/>'
        lamps = "".join(f'<circle cx="{x}" cy="{deck-3}" r=".8" fill="#ffc857" opacity=".75"/>' for x in range(a + 10, b - 4, 14))
        return f'<g id="bridge">{stay}{cab}{road}{tower(t1)}{tower(t2)}{lamps}</g>'

    def blocks(r, lo, hi, wlo, whi, colour, steps):
        out, x = [], 12
        while x < 848:
            w = min(r.randint(wlo, whi), 848 - x); h = r.randint(lo, hi); top = G - h
            if any(a < x + w and x < b for a, b in keep_clear + (bridge_clear if colour == NEAR else [])):
                x += w; continue
            if steps and w > 22 and r.random() < .55:          # stepped setback, the classic Manhattan crown
                out.append(f'<path fill="{colour}" d="M{x} {G}V{top+10}H{x+4}V{top+4}H{x+w-4}V{top+10}H{x+w}V{G}Z"/>')
                if r.random() < .5:
                    out.append(f'<path d="M{x+w/2} {top+4}v-{r.randint(6,12)}" stroke="{colour}" stroke-width="1.2"/>')
            else:
                out.append(f'<rect x="{x}" y="{top}" width="{w}" height="{h}" fill="{colour}"/>')
            if colour == NEAR and h > 100 and w > 18 and r.random() < .34:
                out.append(water_tank(x + w / 2 - 5, top))
            x += w
        return "".join(out)

    r = random.Random(11)
    return ('<g id="nyc">'
            f'<rect x="0" y="120" width="860" height="{G-120}" fill="url(#cityglow)"/>'
            + blocks(r, 58, 104, 16, 34, FAR, False)
            + blocks(r, 96, 132, 20, 44, NEAR, True)
            + brooklyn_bridge() + liberty(LAND["liberty"][0]) + empire_state(LAND["esb"][0]) + chrysler(LAND["chrysler"][0]) + one_wtc(LAND["wtc"][0])
            + '</g>')

def draw(weeks, is_sample, now=None):
    W, H, ground = 860, 340, 240
    days = [d["contributionCount"] for w in weeks for d in w["contributionDays"]]
    totals = [sum(d["contributionCount"] for d in w["contributionDays"]) for w in weeks]
    peak = max(totals) or 1
    streak = best = 0
    for c in days:
        streak = streak + 1 if c else 0
        best = max(best, streak)
    r = random.Random(1)
    out = [f'<rect width="{W}" height="{H}" rx="14" fill="url(#sky)"/>']
    for _ in range(55):
        sx, sy, sr, sd = r.randint(10, W-10), r.randint(42, 118), r.choice([.7,1,1.4]), r.random() * 4
        if not (590 < sx < 836 and sy < 62) and not star_blocked(sx, sy):      # keep stars off the moon's label and the skyline
            out.append(f'<circle class="star" cx="{sx}" cy="{sy}" r="{sr}" style="animation-delay:-{sd:.1f}s"/>')
    x = 12
    while x < W - 12:      # (draws kept so everything random below stays exactly where it was)
        bw, bh = min(r.randint(18, 40), W - 12 - x), r.randint(60, 126)
        x += bw
    out.append(nyc_skyline())
    moon_disc, moon_label = moon(now or dt.datetime.now(dt.timezone.utc))
    if moon_disc:
        out.append(moon_disc)
    step = (W - 36) / len(weeks)
    month = None
    top_week = totals.index(max(totals))
    out.append('<path class="shoot" d="M250 52l42 17" stroke="#fff" stroke-width="1.5" stroke-linecap="round"/>')
    out.append('<g id="town">')
    for i, (week, total) in enumerate(zip(weeks, totals)):
        x = 18 + i * step
        h = 86 + 28 * (total / peak) ** .5
        top = ground - h
        out.append(f'<g class="b" style="animation-delay:{i*.022:.2f}s"><rect x="{x:.1f}" y="{top:.1f}" width="{step-3:.1f}" height="{h:.1f}" rx="1.5" fill="#1c2340" stroke="#2f3a66" stroke-width=".7"/>')
        out.append(f'<g class="lights" style="animation-delay:{.7+i*.022:.2f}s">')
        for d in week["contributionDays"]:
            row = (dt.date.fromisoformat(d["date"]).weekday() + 1) % 7      # 0 = Sunday
            out.append(f'<rect data-date="{d["date"]}" x="{x+2.5:.1f}" y="{ground - 82 + row * 11}" '
                       f'width="{step-8:.1f}" height="8" fill="{LEVELS[d["contributionLevel"]]}"/>')
        out.append('</g>')
        mid = x + (step - 3) / 2
        if i == top_week and max(totals):
            out.append(f'<path d="M{x:.1f} {top:.1f}L{mid:.1f} {top-26:.1f}L{x+step-3:.1f} {top:.1f}Z" fill="#ffc857"/>')
        elif i != len(weeks) - 1 and total:
            roof = i % 4
            if roof == 1:
                out.append(f'<rect x="{x+2.5:.1f}" y="{top-5:.1f}" width="{step-8:.1f}" height="5" fill="#2f3a66"/>')
            elif roof == 2:
                out.append(f'<path d="M{mid:.1f} {top:.1f}v-9" stroke="#2f3a66" stroke-width="1.5"/>')
            elif roof == 3:
                out.append(f'<path d="M{x:.1f} {top:.1f}L{x+step-3:.1f} {top-7:.1f}V{top:.1f}Z" fill="#2f3a66"/>')
        if i == len(weeks) - 1:
            tip = top - 26 if i == top_week and total else top
            cx = x + (step - 3) / 2
            out.append(f'<path d="M{cx:.1f} {tip:.1f}v-16" stroke="#8b949e"/><circle class="beacon" cx="{cx:.1f}" cy="{tip-18:.1f}" r="3" fill="#ff5f57"/>')
        out.append('</g>')
        first = dt.date.fromisoformat(week["contributionDays"][0]["date"])
        if first.month != month and first.day <= 7:
            out.append(f'<text x="{x:.1f}" y="{ground+62}">{first:%b}</text>')
        month = first.month
    out.append('</g>')
    # reflection, and water ripples
    out.append(f'<g clip-path="url(#water)"><use href="#town" opacity=".22" transform="translate(0 {ground*1.4+1:.0f}) scale(1 -.4)"/></g>')
    for k in range(14):
        out.append(f'<path class="ripple" d="M{r.randint(20, W-80)} {ground+8+k*3}h{r.randint(14, 46)}" stroke="#58a6ff" stroke-opacity=".3" style="animation-delay:-{k*.4:.1f}s"/>')
    out.append(f'<path d="M12 {ground+.5}H{W-12}" stroke="#58a6ff" stroke-opacity=".6"/>')
    out.append(f'<text x="20" y="326" class="s">{sum(days):,} contributions · longest streak {best} days · busiest week {max(totals)}</text>')
    out.append('<text x="690" y="326">less</text><text x="796" y="326">more</text>')
    for k, colour in enumerate(list(LEVELS.values())[1:]):
        out.append(f'<rect x="{726 + k * 16}" y="316" width="10" height="10" fill="{colour}"/>')
    stamp = (now or dt.datetime.now(dt.timezone.utc)).astimezone(dt.timezone(dt.timedelta(hours=5, minutes=30)))
    out.append(f'<text x="520" y="326" style="font-size:11px">as of {stamp:%d %b %H:%M} IST</text>')
    out.append('<text x="20" y="30" class="t">COMMIT CITY</text>')
    if is_sample:
        out.append('<text x="345" y="30" class="t" text-anchor="middle" style="fill:#ff7b72;letter-spacing:1px">SAMPLE DATA · NOT YOUR REAL ACTIVITY</text>')
    out.append(moon_label)
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="My contributions as a city skyline">
<defs><clipPath id="water"><rect x="0" y="{ground}" width="{W}" height="48"/></clipPath><radialGradient id="glow"><stop offset=".3" stop-color="#f0e6c0" stop-opacity=".22"/><stop offset="1" stop-color="#f0e6c0" stop-opacity="0"/></radialGradient><linearGradient id="sky" x2="0" y2="1"><stop offset="0" stop-color="#0d1230"/><stop offset="1" stop-color="#0d1117"/></linearGradient><linearGradient id="cityglow" x1="0" x2="0" y1="0" y2="1"><stop offset="0" stop-color="#ff9a4d" stop-opacity="0"/><stop offset="1" stop-color="#ff9a4d" stop-opacity=".16"/></linearGradient></defs>
<style>
text{{font:12px ui-monospace,Menlo,Consolas,monospace;fill:#8b949e}}
.t{{font-weight:700;letter-spacing:2px;fill:#c9d1d9}}.s{{font-size:13px;fill:#c9d1d9}}
.b{{transform-origin:0 {ground}px;animation:rise 1.4s cubic-bezier(.16,1,.3,1) both}}
@keyframes rise{{from{{transform:scaleY(0)}}to{{transform:scaleY(1)}}}}
.star{{fill:#fff;animation:tw 4s ease-in-out infinite}}
.lights{{animation:fade 1.2s ease-out both}}
@keyframes fade{{from{{opacity:0}}to{{opacity:1}}}}
.ripple{{animation:drift 7s ease-in-out infinite alternate}}
@keyframes drift{{from{{transform:translateX(-12px);opacity:.3}}to{{transform:translateX(12px);opacity:1}}}}
.shoot{{opacity:0;animation:shoot 9s 3s ease-in infinite}}
@keyframes shoot{{0%{{opacity:0;transform:translate(0,0)}}3%{{opacity:1}}12%,100%{{opacity:0;transform:translate(150px,60px)}}}}
.beacon{{animation:tw 2.4s ease-in-out infinite}}.flame{{animation:tw 1.6s ease-in-out infinite}}
@keyframes tw{{50%{{opacity:.2}}}}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}
</style>
{chr(10).join(out)}
</svg>
'''

if __name__ == "__main__":
    is_sample = "--sample" in sys.argv
    os.makedirs("dist", exist_ok=True)
    with open("dist/city.svg", "w", encoding="utf-8") as f:
        f.write(draw(sample() if is_sample else fetch(), is_sample))
