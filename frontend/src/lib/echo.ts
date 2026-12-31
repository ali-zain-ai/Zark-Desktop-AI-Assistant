/**
 * Heard text that is Ultron's own recent words coming back through a mic.
 * An echo repeats its words in order, so a heard word counts only inside a run
 * of 3+ consecutive words that Ultron also said in a row (first 4 letters is
 * enough: recognizers mishear a little). Echo = 4+ words, 70% of them in such
 * runs. You reusing a few of its words in your own sentence is not an echo.
 * Same rule as the server's is_own_echo.
 */
export function isPastEcho(heard: string, said: string[]): boolean {
  const words = (s: string) => s.toLowerCase().match(/[a-z0-9']+/g) ?? [];
  const h = words(heard);
  const p = words(said.join(' '));
  if (h.length < 4) return false;
  const same = (a: string, b: string) => a === b || (a.length >= 4 && b.startsWith(a.slice(0, 4)));
  const cut = new Array(h.length).fill(false);
  for (let i = 0; i < h.length; i++) {
    for (let j = 0; j < p.length; j++) {
      let k = 0;
      while (i + k < h.length && j + k < p.length && same(h[i + k], p[j + k])) k++;
      if (k >= 3) for (let n = i; n < i + k; n++) cut[n] = true;
    }
  }
  return cut.filter(Boolean).length >= 0.7 * h.length;
}

/** A short, distinct phrase can interrupt, but a repeat of our own words cannot. */
export function isBargeIn(heard: string, speaking: string): boolean {
  const words = (s:string) => s.toLowerCase().match(/[a-z0-9']+/g) ?? [];
  const reply = words(speaking);
  const h = words(heard).filter(w => !/^(uh|um|hmm|ah|er|so)$/.test(w));
  const novel = h.filter(w=>!reply.some(r=>r===w || (w.length>=4 && r.startsWith(w.slice(0,4)))));
  return novel.length > 0 && novel.length >= h.length / 2 &&
    (h.length >= 2 || novel[0].length >= 3);
}

export const STOP_WORDS =
  /^\s*(?:(?:hey|okay?|please|zark|zarc|zarq|zack|ultron)[\s,.!]+)*(?:stop(?: talking| speaking| it)?|wait|hold on|enough|shut up|quiet|be quiet|pause|silence|let me speak)(?:[\s,.!]+(?:please|zark|zarq|zack|ultron))*[\s,.!?]*$/i;

/**
 * Whether live recognition text should cut Ultron off now. Stop words work
 * while it is thinking or speaking; other speech only counts as talking over
 * it while it is actually speaking. During "thinking" a late result of the
 * user's own question must not abort the in-flight reply.
 */
export function shouldBargeIn(
  phase: string,
  heard: string,
  speaking: string,
  enabled: boolean,
): boolean {
  if (!enabled) return false;
  if (STOP_WORDS.test(heard)) return phase === 'speaking' || phase === 'thinking';
  return phase === 'speaking' && isBargeIn(heard, speaking);
}

/**
 * A reply of 1-2 words ("yes", "stop", "cancel it") is too short to tell whose voice
 * it is: its clip is mostly room noise or Ultron's own last words, which made voice ID
 * reject the owner's "yes" while "I said yes" passed. Counted by the recognized
 * words, not the audio, so background noise can't make it look longer.
 */
export function tooShortToJudge(heard: string): boolean {
  return (heard.match(/[\p{L}\p{N}']+/gu) ?? []).length <= 2;
}
