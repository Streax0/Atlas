import { pl } from "./locales/pl";

export function t(key: keyof typeof pl): string {
  return pl[key];
}
