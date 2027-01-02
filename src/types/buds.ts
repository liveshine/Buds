export type NavTab = 'sound' | 'system' | 'status';

export type ConnectionState = 'connected' | 'disconnected';

export type NoiseMode = 'anc' | 'transparency' | 'off';

export type AncLevel = 'mild' | 'moderate' | 'deep' | 'smart';

export type EqPresetId =
  | 'original'
  | 'serenade'
  | 'pure_bass'
  | 'clear_vocals'
  | 'custom';

export type EqBands = [number, number, number, number, number, number];

export type CodecMode = 'LHDC 5.0' | 'AAC' | 'SBC';

export type GestureAction =
  | 'none'
  | 'play_pause'
  | 'next_track'
  | 'prev_track'
  | 'voice_assistant'
  | 'noise_control'
  | 'game_mode'
  | 'find_phone';

export interface BudSideGestures {
  doubleTap: GestureAction;
  tripleTap: GestureAction;
  touchAndHold: 'noise_control' | 'voice_assistant' | 'none';
}

export interface PairedDevice {
  id: string;
  name: string;
  platform: 'Android' | 'Laptop' | 'Tablet';
  connected: boolean;
  activeAudio: boolean;
}

export interface BudsState {
  deviceName: string;
  modelNumber: string;
  firmwareVersion: string;
  connectionState: ConnectionState;
  autoConnect: boolean;
  battery: {
    left: number;
    right: number;
    case: number;
    leftCharging: boolean;
    rightCharging: boolean;
    caseCharging: boolean;
  };
  inEar: {
    left: boolean;
    right: boolean;
  };
  codec: CodecMode;
  noiseMode: NoiseMode;
  ancLevel: AncLevel;
  windNoiseReduction: boolean;
  spatialAudio: boolean; // Real 064812 hardware: spatialToggle On/Off only
  goldenSound: boolean; // Real 064812 feature: personalized ear-canal tuning
  eqPreset: EqPresetId;
  customEq: EqBands;
  dynamicBass: number; // -5 to +5
  volumeEnhancer: boolean; // Real 064812 voiceBoost / volume headroom
  gestures: {
    left: BudSideGestures;
    right: BudSideGestures;
    ancCycleModes: NoiseMode[];
  };
  gameMode: boolean;
  autoAnswer: boolean; // Real 064812 autoAnswer flag
  dualConnection: boolean;
  autoWearDetection: boolean;
  pairedDevices: PairedDevice[];
}
