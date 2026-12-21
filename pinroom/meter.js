// AudioWorklet. Average the channels and reduce to 12 kHz, posting 100 ms blocks.
// The output remains silent. There is no microphone input or audio recorder.
class MonoMeter extends AudioWorkletProcessor {
  constructor() {
    super();
    this.phase = this.sum = this.count = this.at = 0;
    this.chunk = new Int16Array(1200);
  }
  process(inputs) {
    const channels = inputs[0];
    if (!channels.length) return true;
    for (let i = 0; i < channels[0].length; i++) {
      for (const ch of channels) this.sum += ch[i];
      this.count += channels.length;
      this.phase += 12000;
      if (this.phase >= sampleRate) {
        this.phase -= sampleRate;
        this.chunk[this.at++] = Math.max(
          -32768,
          Math.min(32767, Math.round((32768 * this.sum) / this.count)),
        );
        this.sum = this.count = 0;
        if (this.at === this.chunk.length) {
          this.port.postMessage(this.chunk, [this.chunk.buffer]);
          this.chunk = new Int16Array(1200);
          this.at = 0;
        }
      }
    }
    return true;
  }
}
registerProcessor("mono-meter", MonoMeter);
