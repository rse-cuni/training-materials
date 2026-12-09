# Verifiable goals: an SVG sunset

Goal: write `drawing.svg` that looks as close as possible to `reference.png`.

Score it:

    uv run score.py drawing.svg

The score is PSNR in dB (higher is better). Rules: at most 30 000 bytes,
at most 200 elements, no embedded images, no scripts, no external links.
