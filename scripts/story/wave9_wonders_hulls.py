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
            "I buy Pale Drift bio-scans plus verified coordinates of any rare anomalous worlds you find!\n"
            "Rainbow Beacons pay +500 Credits and +2,500 Lantern RU each.\n"
            "Prism-Diamond Worlds pay +750 Credits and +4,000 RU each.\n"
            "Obsidian Black Worlds pay +1,000 Credits and +5,500 RU each.\n"
            "I don't know where they hide or how many exist -- that's why I pay explorers like you to find them!"
        ),
        "SOLD_RAINBOW_LOCATIONS3": (
            " Credits -- plus a direct 2,500 RU Lantern wire for every Rainbow Beacon logged!"
        ),
    },
}
