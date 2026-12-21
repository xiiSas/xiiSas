# Installing xiiSas — The Living Studio

This package is prepared for the special GitHub profile repository:
https://github.com/xiiSas/xiiSas

## Install

1. Extract the ZIP file.
2. Upload **all** its contents into the repository's root folder. Preserve the `.github/workflows` folder, `assets` folder, and `scripts` folder structure.
3. GitHub displays the README automatically at https://github.com/xiiSas. The README contains one continuous visual design: the animated scene plus two seamlessly adjacent, independently clickable image panels for Email and LinkedIn. There is no separate written introduction, list, or badge row.
4. Open your repository's **Actions** tab, choose **Update living studio**, and click **Run workflow** to test the first update.
5. If the workflow can't push its changes, check repository **Settings → Actions → General → Workflow permissions** and ensure appropriate read/write permissions are allowed. The workflow itself requests `contents: write`.

## Time and weather

The image switches according to Europe/Amsterdam time:
- Morning: 07:00–12:00
- Afternoon: 12:00–17:00
- Sunset: 17:00–20:00
- Night: 20:00–07:00

Scheduled updates run at minute 17 on selected hours and may be delayed by GitHub.
It checks current modeled weather in Utrecht using Open-Meteo (cloud cover, rain/snow, clear sky). It does not infer a visitor's location; everyone sees the same Utrecht-based studio.
Weather updates require GitHub Actions to run. Without Actions, the included animated GIF will still be visible as-is.

Weather data: https://open-meteo.com/en/docs (CC BY 4.0 attribution)
Weather illustrations are thematic, not precise measurement of conditions.

## Customization

- `assets/night_source.png`: nighttime pixel-art composition
- `assets/day_source.png`: daytime pixel-art composition
- `scripts/build_studio.py`: colors, time windows, animation, and weather
- `assets/studio.gif`: animated image shown on GitHub (automatically regenerated)
- `assets/contact_email.png` and `assets/contact_linkedin.png`: pixel-art contact regions, rendered side by side and independently clickable
- `README.md`: visual-only GitHub profile, with clickable mailto and LinkedIn anchors

GitHub README doesn't support separately clickable hotspots *inside* a single GIF. For reliable links, the bottom contact control strip is split into two perfectly aligned image regions: the left opens `mailto:sasalin188@hotmail.com`; the right opens `https://www.linkedin.com/in/sasa-lin-a2924b21a/`. Visually, these regions form one contact panel directly attached to the studio. The GIF itself is intentionally not linked. GitHub displays the images responsively, so there may be a tiny seam depending on rendering or screen width.

**Privacy note:** The supplied email address is public in this README and its link. Only commit it if you want recruiters and other visitors to use it.
