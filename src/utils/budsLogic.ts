import { DEFAULT_BUDS_STATE, EQ_PRESETS } from '../data/defaults';
import { BudsState, EqBands, NoiseMode } from '../types/buds';

export function hydrateBudsState(raw: string | null): BudsState {
  if (!raw) return DEFAULT_BUDS_STATE;
  try {
    const parsed = JSON.parse(raw) as Partial<BudsState>;
    const rawBands = parsed.customEq;
    const validBands =
      Array.isArray(rawBands) &&
      rawBands.length === 6 &&
      rawBands.every((n) => typeof n === 'number' && n >= -6 && n <= 6)
        ? (rawBands as EqBands)
        : DEFAULT_BUDS_STATE.customEq;

    const spatial =
      typeof parsed.spatialAudio === 'boolean'
        ? parsed.spatialAudio
        : DEFAULT_BUDS_STATE.spatialAudio;

    const connectionState =
      parsed.connectionState === 'disconnected' ? 'disconnected' : 'connected';

    return {
      ...DEFAULT_BUDS_STATE,
      ...parsed,
      connectionState,
      spatialAudio: spatial,
      customEq: validBands,
      battery: {
        ...DEFAULT_BUDS_STATE.battery,
        ...(parsed.battery ?? {}),
      },
      inEar: {
        ...DEFAULT_BUDS_STATE.inEar,
        ...(parsed.inEar ?? {}),
      },
      gestures: {
        ...DEFAULT_BUDS_STATE.gestures,
        ...(parsed.gestures ?? {}),
        left: {
          ...DEFAULT_BUDS_STATE.gestures.left,
          ...(parsed.gestures?.left ?? {}),
        },
        right: {
          ...DEFAULT_BUDS_STATE.gestures.right,
          ...(parsed.gestures?.right ?? {}),
        },
        ancCycleModes:
          Array.isArray(parsed.gestures?.ancCycleModes) &&
          parsed.gestures.ancCycleModes.length >= 2
            ? parsed.gestures.ancCycleModes
            : DEFAULT_BUDS_STATE.gestures.ancCycleModes,
      },
      pairedDevices:
        Array.isArray(parsed.pairedDevices) && parsed.pairedDevices.length > 0
          ? parsed.pairedDevices
          : DEFAULT_BUDS_STATE.pairedDevices,
    };
  } catch {
    return DEFAULT_BUDS_STATE;
  }
}

export function getActiveEqBands(state: BudsState): EqBands {
  if (state.eqPreset === 'custom') {
    return state.customEq;
  }
  return EQ_PRESETS[state.eqPreset].bands;
}

export function updateEqBand(
  state: BudsState,
  index: number,
  gainDb: number
): BudsState {
  const clamped = Math.max(-6, Math.min(6, Math.round(gainDb)));
  const current = [...getActiveEqBands(state)] as EqBands;
  if (index < 0 || index >= 6) return state;
  current[index] = clamped;
  return {
    ...state,
    eqPreset: 'custom',
    customEq: current,
  };
}

export function toggleAncCycleMode(
  state: BudsState,
  mode: NoiseMode
): BudsState {
  const current = state.gestures.ancCycleModes;
  const exists = current.includes(mode);
  if (exists && current.length <= 2) {
    return state;
  }
  const next = exists ? current.filter((m) => m !== mode) : [...current, mode];
  return {
    ...state,
    gestures: {
      ...state.gestures,
      ancCycleModes: next,
    },
  };
}

export function stepNoiseMode(state: BudsState): BudsState {
  const cycle = state.gestures.ancCycleModes;
  const idx = cycle.indexOf(state.noiseMode);
  const nextMode = cycle[(idx + 1) % cycle.length];
  return {
    ...state,
    noiseMode: nextMode,
  };
}

export function routeAudioToDevice(
  state: BudsState,
  deviceId: string
): BudsState {
  return {
    ...state,
    pairedDevices: state.pairedDevices.map((d) => ({
      ...d,
      connected: d.id === deviceId ? true : d.connected,
      activeAudio: d.id === deviceId,
    })),
  };
}

export function toggleDeviceConnection(
  state: BudsState,
  deviceId: string
): BudsState {
  return {
    ...state,
    pairedDevices: state.pairedDevices.map((d) =>
      d.id === deviceId
        ? {
            ...d,
            connected: !d.connected,
            activeAudio: !d.connected ? d.activeAudio : false,
          }
        : d
    ),
  };
}

export function getActiveDeviceName(state: BudsState): string {
  const active = state.pairedDevices.find((d) => d.activeAudio && d.connected);
  if (active) return active.name;
  const connected = state.pairedDevices.find((d) => d.connected);
  return connected ? connected.name : 'No active source';
}

export function getBatteryBarColor(pct: number): string {
  if (pct <= 20) return '#e03a2e';
  if (pct <= 50) return '#eab308';
  return '#16c75e';
}
