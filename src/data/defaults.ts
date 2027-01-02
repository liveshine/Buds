import {
  AncLevel,
  BudsState,
  EqBands,
  EqPresetId,
  GestureAction,
} from '../types/buds';

export const EQ_FREQUENCIES = ['60', '230', '910', '3.6k', '8k', '14k'] as const;
export const EQ_FREQUENCIES_FULL = [
  '60Hz',
  '230Hz',
  '910Hz',
  '3.6kHz',
  '8kHz',
  '14kHz',
] as const;
export const EQ_NUMERIC_HZ = [60, 230, 910, 3600, 8000, 14000] as const;

export const EQ_PRESETS: Record<
  Exclude<EqPresetId, 'custom'>,
  { label: string; shortLabel: string; description: string; bands: EqBands }
> = {
  original: {
    label: 'Original Sound',
    shortLabel: 'Original',
    description: 'Flat reference curve for the 12.4mm titanium driver.',
    bands: [0, 0, 0, 0, 0, 0],
  },
  serenade: {
    label: 'Serenade',
    shortLabel: 'Serenade',
    description: 'Balanced studio tuning with warm midrange presence.',
    bands: [1, 2, 1, 2, 3, 2],
  },
  pure_bass: {
    label: 'Pure Bass',
    shortLabel: 'Pure Bass',
    description: 'Elevated sub-bass and low-end punch for energetic tracks.',
    bands: [5, 3, 0, -1, 1, 2],
  },
  clear_vocals: {
    label: 'Clear Vocals',
    shortLabel: 'Clear',
    description: 'Articulate upper midrange for podcasts and acoustic vocals.',
    bands: [-2, -1, 2, 4, 3, 1],
  },
};

export const EQ_DIAL_ORDER: EqPresetId[] = [
  'original',
  'serenade',
  'pure_bass',
  'clear_vocals',
  'custom',
];

export const ANC_LEVEL_OPTIONS: {
  id: AncLevel;
  shortLabel: string;
  label: string;
  spec: string;
}[] = [
  { id: 'mild', shortLabel: 'Mild', label: 'Mild', spec: 'Low ear pressure' },
  {
    id: 'moderate',
    shortLabel: 'Moderate',
    label: 'Moderate',
    spec: 'Balanced isolation',
  },
  { id: 'deep', shortLabel: 'Deep', label: 'Deep', spec: '52 dB max ANC' },
  {
    id: 'smart',
    shortLabel: 'AUTO',
    label: 'Smart',
    spec: 'Adaptive ambient match',
  },
];

export const GESTURE_LABELS: Record<GestureAction, string> = {
  none: 'Disabled',
  play_pause: 'Play / Pause',
  next_track: 'Next Track',
  prev_track: 'Previous Track',
  voice_assistant: 'Voice Assistant',
  noise_control: 'Switch Noise Control',
  game_mode: 'Toggle Game Mode',
  find_phone: 'Find My Phone',
};

export const DEFAULT_BUDS_STATE: BudsState = {
  deviceName: 'realme Buds Air7',
  modelNumber: 'RMX3892',
  firmwareVersion: '1.1.0.48',
  connectionState: 'connected',
  autoConnect: true,
  battery: {
    left: 72,
    right: 80,
    case: 63,
    leftCharging: false,
    rightCharging: false,
    caseCharging: false,
  },
  inEar: {
    left: true,
    right: true,
  },
  codec: 'LHDC 5.0',
  noiseMode: 'anc',
  ancLevel: 'deep',
  windNoiseReduction: true,
  spatialAudio: false,
  goldenSound: true,
  eqPreset: 'serenade',
  customEq: [1, 2, 1, 2, 3, 2],
  dynamicBass: 3,
  volumeEnhancer: false,
  gestures: {
    left: {
      doubleTap: 'play_pause',
      tripleTap: 'prev_track',
      touchAndHold: 'voice_assistant',
    },
    right: {
      doubleTap: 'play_pause',
      tripleTap: 'next_track',
      touchAndHold: 'noise_control',
    },
    ancCycleModes: ['anc', 'transparency'],
  },
  gameMode: false,
  autoAnswer: false,
  dualConnection: true,
  autoWearDetection: true,
  pairedDevices: [
    {
      id: 'dev-1',
      name: 'Pixel 9 Pro',
      platform: 'Android',
      connected: true,
      activeAudio: true,
    },
    {
      id: 'dev-2',
      name: 'ThinkPad X1 Carbon',
      platform: 'Laptop',
      connected: true,
      activeAudio: false,
    },
    {
      id: 'dev-3',
      name: 'Galaxy Tab S9',
      platform: 'Tablet',
      connected: false,
      activeAudio: false,
    },
  ],
};

export const STORAGE_KEY = 'airbuds7_control_v3';
