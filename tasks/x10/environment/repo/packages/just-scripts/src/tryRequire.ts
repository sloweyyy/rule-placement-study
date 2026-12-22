import { resolve } from 'just-task';

export function resolveWrapper(modulePath: string): string | null {
  return resolve(modulePath, { dirname: __dirname });
}
