"""Pale Drift 9.0 ("Wonders & Hulls") Dialogue Overlays.

Updates Trader Krell's trading introduction and Rainbow Beacon payout confirmation
so the in-game voiced dialogue explains:
  - 10 Rainbow Worlds (+500 Cr & +2,500 RU)
  - 8 Prism-Diamond Worlds (+750 Cr & +4,000 RU)
  - 8 Obsidian Black Worlds (+1,000 Cr & +5,500 RU)
  - Credit -> Lantern RU Exchange & Sector Clues ([WONDERS & RU])
  - Swappable Flagship Chassis ([HULL BAY]: Wraith-Drifter, Aegis Bastion, Prism Sovereign)
"""

WAVE9_DIALOGUE_OVERLAYS = {
    "MELNORME_OVERRIDES": {
        "TRADING_INFO": (
            "I buy Pale Drift bio-scans plus all twenty-six rare survey worlds: ten Rainbow Beacons "
            "(+500 Credits and +2,500 Lantern RU), eight Prism-Diamond Worlds (+750 Credits and +4,000 RU), "
            "and eight Obsidian Black Worlds (+1,000 Credits and +5,500 RU). Open WONDERS & RU to sell "
            "Diamond or Black coordinates, buy Starmap clues, or convert Credits straight into Lantern RU -- "
            "and open HULL BAY to buy my Wraith-Drifter stealth chassis or swap flagship hulls anytime!"
        ),
        "SOLD_RAINBOW_LOCATIONS3": (
            " Credits -- plus a direct 2,500 RU Lantern wire for every Rainbow Beacon logged!"
        ),
    },
}
