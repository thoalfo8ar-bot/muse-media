# MUSE / Elham design kit (rebuilt 2026-12-28)
Core engine: muse.py (Arabic RTL text, pills, QR, product cut-out, price badge, brand kits) + adkit.py (paste helper, store pills, Elham product fetch).
Renderers: cards.py (tip/routine/question), muse_lux.py (premium reel), story5.py (story).
Assets: brand logos (white/blue-ink alpha masks) + Cairo/Tajawal fonts.
Pillow here has libraqm -> native Arabic shaping; draw raw text (no reshape/bidi).
Restore: pip install -r requirements.txt --break-system-packages ; copy kit/ to /home/claude/kit
