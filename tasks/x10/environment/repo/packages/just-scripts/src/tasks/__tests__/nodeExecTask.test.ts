import { expect, it } from '@jest/globals';
import { nodeExecTask } from '../nodeExecTask';

it('merges env', async () => {
  const task = nodeExecTask({
    args: ['-e', "require('node:assert/strict').equal(process.env.FOO, 'foo value'); require('node:assert/strict').equal(process.env.BAR, 'bar value')"],
    env: { FOO: 'foo value', BAR: 'bar value' },
    spawnOptions: { stdio: 'pipe' },
  });
  await expect(task()).resolves.toBeUndefined();
});

it('inherits the default environment', async () => {
  const task = nodeExecTask({ args: ['-e', "require('node:assert')(process.env.JEST_WORKER_ID)"] });
  await expect(task()).resolves.toBeUndefined();
});
