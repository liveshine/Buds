import { EQ_NUMERIC_HZ } from '../data/defaults';
import { EqBands } from '../types/buds';

class BudsAudioEngine {
  private ctx: AudioContext | null = null;
  private chimeTimer: number | null = null;
  private chimeSide: 'left' | 'right' | null = null;

  private previewNodes: {
    oscs: OscillatorNode[];
    filters: BiquadFilterNode[];
    bassFilter: BiquadFilterNode;
    masterGain: GainNode;
  } | null = null;

  private fitTimer: number | null = null;

  private ensureContext(): AudioContext {
    if (!this.ctx) {
      this.ctx = new window.AudioContext();
    }
    if (this.ctx.state === 'suspended') {
      void this.ctx.resume();
    }
    return this.ctx;
  }

  public startFindChime(side: 'left' | 'right', onStop?: () => void): void {
    this.stopFindChime();
    const ctx = this.ensureContext();
    this.chimeSide = side;

    const panner = ctx.createStereoPanner();
    panner.pan.value = side === 'left' ? -1 : 1;
    panner.connect(ctx.destination);

    let step = 0;
    const triggerPulse = () => {
      if (this.chimeSide !== side) return;
      const now = ctx.currentTime;
      const osc = ctx.createOscillator();
      const gain = ctx.createGain();

      osc.type = 'sine';
      const baseFreq = step % 2 === 0 ? 1850 : 2240;
      osc.frequency.setValueAtTime(baseFreq, now);
      osc.frequency.exponentialRampToValueAtTime(baseFreq * 1.15, now + 0.14);

      gain.gain.setValueAtTime(0.0001, now);
      gain.gain.linearRampToValueAtTime(0.22, now + 0.02);
      gain.gain.exponentialRampToValueAtTime(0.0001, now + 0.24);

      osc.connect(gain);
      gain.connect(panner);

      osc.start(now);
      osc.stop(now + 0.25);

      step += 1;
      if (step >= 20) {
        this.stopFindChime();
        onStop?.();
      }
    };

    triggerPulse();
    this.chimeTimer = window.setInterval(triggerPulse, 450);
  }

  public stopFindChime(): void {
    if (this.chimeTimer !== null) {
      window.clearInterval(this.chimeTimer);
      this.chimeTimer = null;
    }
    this.chimeSide = null;
  }

  public startEqPreview(
    bands: EqBands,
    dynamicBass: number,
    volumeEnhancer: boolean
  ): void {
    this.stopEqPreview();
    const ctx = this.ensureContext();

    const masterGain = ctx.createGain();
    masterGain.gain.value = volumeEnhancer ? 0.14 : 0.09;
    masterGain.connect(ctx.destination);

    const bassFilter = ctx.createBiquadFilter();
    bassFilter.type = 'lowshelf';
    bassFilter.frequency.value = 105;
    bassFilter.gain.value = dynamicBass * 1.1;
    bassFilter.connect(masterGain);

    const filters: BiquadFilterNode[] = EQ_NUMERIC_HZ.map((freq) => {
      const f = ctx.createBiquadFilter();
      f.type = 'peaking';
      f.frequency.value = freq;
      f.Q.value = 1.2;
      return f;
    });

    filters.forEach((f, idx) => {
      f.gain.value = bands[idx];
      if (idx === filters.length - 1) {
        f.connect(bassFilter);
      } else {
        f.connect(filters[idx + 1]);
      }
    });

    // Warm harmonic chord pad spanning bass to high sparkle so 6-band EQ changes are audible
    const chordFreqs = [110, 164.81, 220, 329.63, 440, 659.25];
    const oscs = chordFreqs.map((freq, idx) => {
      const osc = ctx.createOscillator();
      osc.type = idx < 2 ? 'triangle' : 'sine';
      osc.frequency.value = freq;
      const voiceGain = ctx.createGain();
      voiceGain.gain.value = 1 / chordFreqs.length;
      osc.connect(voiceGain);
      voiceGain.connect(filters[0]);
      osc.start();
      return osc;
    });

    this.previewNodes = { oscs, filters, bassFilter, masterGain };
  }

  public updateEqPreview(
    bands: EqBands,
    dynamicBass: number,
    volumeEnhancer: boolean
  ): void {
    if (!this.previewNodes || !this.ctx) return;
    const now = this.ctx.currentTime;
    this.previewNodes.filters.forEach((filter, idx) => {
      filter.gain.setTargetAtTime(bands[idx], now, 0.04);
    });
    this.previewNodes.bassFilter.gain.setTargetAtTime(dynamicBass * 1.1, now, 0.04);
    this.previewNodes.masterGain.gain.setTargetAtTime(
      volumeEnhancer ? 0.14 : 0.09,
      now,
      0.04
    );
  }

  public stopEqPreview(): void {
    if (!this.previewNodes) return;
    this.previewNodes.oscs.forEach((osc) => {
      try {
        osc.stop();
        osc.disconnect();
      } catch {
        // Ignore already stopped oscillators
      }
    });
    this.previewNodes.masterGain.disconnect();
    this.previewNodes = null;
  }

  public playFitTestTone(): void {
    this.stopFitTestTone();
    const ctx = this.ensureContext();
    const now = ctx.currentTime;

    const osc = ctx.createOscillator();
    const gain = ctx.createGain();
    osc.type = 'sine';
    osc.frequency.setValueAtTime(180, now);
    osc.frequency.exponentialRampToValueAtTime(920, now + 1.4);
    osc.frequency.exponentialRampToValueAtTime(320, now + 2.4);

    gain.gain.setValueAtTime(0.0001, now);
    gain.gain.linearRampToValueAtTime(0.07, now + 0.15);
    gain.gain.setValueAtTime(0.07, now + 2.1);
    gain.gain.exponentialRampToValueAtTime(0.0001, now + 2.45);

    osc.connect(gain);
    gain.connect(ctx.destination);
    osc.start(now);
    osc.stop(now + 2.5);

    this.fitTimer = window.setTimeout(() => {
      this.fitTimer = null;
    }, 2500);
  }

  public stopFitTestTone(): void {
    if (this.fitTimer !== null) {
      window.clearTimeout(this.fitTimer);
      this.fitTimer = null;
    }
  }
}

export const audioEngine = new BudsAudioEngine();
