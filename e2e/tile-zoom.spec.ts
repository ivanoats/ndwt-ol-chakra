import { expect, test } from '@playwright/test';

// Each zoom level gets its own flat color, so any tile left over from
// another zoom is easy to find.
const red = (zoom: number) => zoom * 10;
const START_ZOOM = 7;
const ZOOM_OUTS = 2;

test.describe('map tiles on a phone-size screen', () => {
  test.use({
    serviceWorkers: 'block',
    viewport: { width: 390, height: 844 },
    deviceScaleFactor: 2,
  });

  test('no tiles from a closer zoom stay after zooming out twice', async ({
    page,
  }) => {
    await page.route(/tiles\.openseamap\.org/, (route) => route.abort());
    await page.route(/tile\.openstreetmap\.org/, async (route) => {
      const zoom = Number(
        new URL(route.request().url()).pathname.split('/')[1]
      );
      await route.fulfill({
        contentType: 'image/svg+xml',
        headers: { 'access-control-allow-origin': '*' },
        body: `<svg xmlns="http://www.w3.org/2000/svg" width="256" height="256"><rect width="256" height="256" fill="rgb(${red(zoom)},0,200)"/></svg>`,
      });
    });
    await page.goto('/');
    await page.waitForFunction(() =>
      Boolean((globalThis as unknown as { __ndwtMap?: unknown }).__ndwtMap)
    );
    await page.waitForTimeout(1500);

    for (let click = 0; click < ZOOM_OUTS; click++) {
      await page.locator('.ol-zoom-out').click();
      await page.waitForTimeout(500);
    }
    await page.waitForTimeout(1500);

    const shades = await page.evaluate(() => {
      const canvas = document.querySelector<HTMLCanvasElement>('#map canvas');
      const context = canvas?.getContext('2d');
      if (!canvas || !context) throw new Error('The map has no canvas');
      const { data } = context.getImageData(0, 0, canvas.width, canvas.height);
      const counts: Record<string, number> = {};
      for (let i = 0; i < data.length; i += 4) {
        if (data[i + 1] === 0 && data[i + 2] === 200 && data[i + 3] === 255) {
          const key = String(data[i]);
          counts[key] = (counts[key] ?? 0) + 1;
        }
      }
      return Object.fromEntries(
        Object.entries(counts).filter(([, count]) => count > 500)
      );
    });
    expect(Object.keys(shades), JSON.stringify(shades)).toEqual([
      String(red(START_ZOOM - ZOOM_OUTS)),
    ]);
  });
});
