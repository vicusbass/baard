/** Recordings in src/assets/kit-sounds, by piece. "kick.2" is a second take of "kick". */
const files = import.meta.glob<string>('../assets/kit-sounds/*.flac', {
  eager: true,
  query: '?url',
  import: 'default',
});

/** How loud each piece is next to the kick, in dB. All the files peak at the same level. */
const levels: Record<string, number> = {
  kick: 0,
  'tom-10': -2,
  'tom-12': -2,
  'tom-13': -2,
  'floor-16': -2,
  'floor-18': -2,
  'snare-brass': -1,
  'snare-maple': -1,
  'snare-piccolo': -3,
  'hi-hat': -9,
  'splash-ozone': -8,
  crash: -8,
  stack: -7,
  ride: -7,
  ozone: -7,
  'ozone-dark': -8,
  china: -7,
};

let context: AudioContext | undefined;
let output: AudioNode;
const takes = new Map<string, Promise<AudioBuffer>[]>();
const hits = new Map<string, number>();
let held: AudioNode | undefined;

/** Browsers only allow sound after a tap or key press, so call this from one. */
export function wake() {
  if (!context) {
    context = new AudioContext({ latencyHint: 'interactive' });
    // Rounds off the peaks, so a fast roll over the whole kit does not crackle. (A compressor
    // needs a moment to settle, which swallows the very first hit.)
    const curve = Float32Array.from({ length: 1025 }, (_, i) => Math.tanh((i / 512 - 1) * 3));
    output = new GainNode(context, { gain: 1 / 3 });
    output
      .connect(new WaveShaperNode(context, { curve, oversample: '2x' }))
      .connect(new GainNode(context, { gain: 0.8 }))
      .connect(context.destination);
  }
  if (context.state !== 'running') context.resume();
  return context;
}

/** Loads the recordings before the first hit. Decoding works without a tap; playing does not. */
export function prepare() {
  if (takes.size) return;
  const decoder = new OfflineAudioContext(1, 1, 48000);
  for (const [path, url] of Object.entries(files)) {
    const id = path.replace(/^.*\/|\..*$/g, '');
    const take = fetch(url)
      .then((response) => response.arrayBuffer())
      .then((data) => decoder.decodeAudioData(data));
    take.catch((error) => console.warn(`${path} did not load.`, error));
    takes.set(id, [...(takes.get(id) ?? []), take]);
  }
}

export async function hit(id: string) {
  const audio = wake();
  prepare();
  const count = hits.get(id) ?? 0;
  hits.set(id, count + 1);
  const recordings = takes.get(id);
  if (!recordings) return;
  const buffer = await recordings[count % recordings.length];
  // No two real hits are the same.
  const playbackRate = 0.985 + Math.random() * 0.03;
  const source = new AudioBufferSourceNode(audio, { buffer, playbackRate });
  source.connect(new GainNode(audio, { gain: 10 ** (levels[id] / 20) })).connect(output);
  // Until a finger lifts, phones hold every sound back. Keep only the last, or they all go off together.
  if (audio.state !== 'running') {
    held?.disconnect();
    held = source;
  }
  source.start();
}
