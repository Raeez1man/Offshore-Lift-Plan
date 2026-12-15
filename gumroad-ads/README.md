# Gumroad ads

Short vertical ads (1080x1920) for the Daily Needs Gumroad shop, made with code: free, no editing app needed.

- `payday-sorted/`: the first ad. `script.md` is the plan and caption, `ad.html` is the video, `payday-sorted-ad.mp4` is the finished file.
- `all-products/`: one 53-second 3D ad for all 7 products, with hooks and captions in `script.md`.
- `shop-review.md`: review of the Gumroad shop with fixes.
- `render.cjs`: turns an `ad.html` into an MP4.

To make a new ad, copy the `payday-sorted` folder, change the text and cover image in `ad.html`, then ask Claude to render it:

    node gumroad-ads/render.cjs gumroad-ads/<folder>/ad.html gumroad-ads/<folder>/<name>.mp4

Open `ad.html` in a browser to preview it playing.
