import { expect, test } from '@playwright/test';
import { execFileSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';
import type { GameHandle } from '../src/engine';

declare global { interface Window { dreamcraft: GameHandle } }

test('a goal aligned after fractional image scaling is valid and reachable in Phaser', async ({ page }) => {
  const result = JSON.parse(execFileSync(process.env.DREAMCRAFT_PYTHON || 'python3', ['-c',
    'import json; from sketch.tests.test_alignment import scaled_level; from sketch.automatic import repair_level; print(json.dumps(repair_level(scaled_level())))',
  ], { cwd: fileURLToPath(new URL('../../', import.meta.url)), encoding: 'utf8' }));
  expect(result.problem).toBeNull();
  expect(result.assessment.status).toBe('reachable');
  expect(result.assessment.verified_in_game).toBe(false);
  await page.goto('/?test=1');
  await page.waitForFunction(() => window.dreamcraft?.snapshot());
  await page.evaluate(level => window.dreamcraft.loadLevel(level), result.level);
  await page.evaluate(() => new Promise<void>(r => requestAnimationFrame(() => requestAnimationFrame(() => r()))));
  await page.waitForFunction(() => window.dreamcraft.snapshot()?.state === 'ready');
  const final = await page.evaluate(path => {
    window.dreamcraft.start();
    for (const action of path) window.dreamcraft.step(action.frames, action);
    return window.dreamcraft.snapshot();
  }, result.assessment.path);
  expect(final?.state).toBe('completed');
});
