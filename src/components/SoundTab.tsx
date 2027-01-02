import React from 'react';
import {
  AudioLines,
  Circle,
  CircleDot,
  SlidersHorizontal,
  Sparkles,
  SunMedium,
  Volume2,
  Wind,
} from 'lucide-react';
import {
  ANC_LEVEL_OPTIONS,
  EQ_DIAL_ORDER,
  EQ_PRESETS,
} from '../data/defaults';
import { BudsState, EqPresetId, NoiseMode } from '../types/buds';
import { ToggleSwitch } from './ToggleSwitch';

interface SoundTabProps {
  state: BudsState;
  onUpdate: (updater: (prev: BudsState) => BudsState) => void;
  onOpenEq: () => void;
}

const NOISE_NODES: {
  id: NoiseMode;
  label: string;
  sublabel?: string;
  icon: React.ComponentType<{ className?: string }>;
}[] = [
  { id: 'anc', label: 'Active Noise', sublabel: 'Canceling', icon: CircleDot },
  { id: 'off', label: 'Off', icon: Circle },
  {
    id: 'transparency',
    label: 'Ambient',
    sublabel: 'Sound',
    icon: SunMedium,
  },
];

// Preset positions arranged around the top half of the Samsung One UI circular EQ dial
const DIAL_POSITIONS: Record<
  EqPresetId,
  { angleDeg: number; label: string; alignClass: string }
> = {
  pure_bass: {
    angleDeg: -146,
    label: 'Pure Bass',
    alignClass: 'left-0 bottom-[26px] text-left',
  },
  original: {
    angleDeg: -116,
    label: 'Original',
    alignClass: 'left-[22px] top-[18px] text-left',
  },
  serenade: {
    angleDeg: -90,
    label: 'Serenade',
    alignClass: 'left-1/2 -translate-x-1/2 top-0 text-center',
  },
  clear_vocals: {
    angleDeg: -64,
    label: 'Clear',
    alignClass: 'right-[22px] top-[18px] text-right',
  },
  custom: {
    angleDeg: -34,
    label: 'Custom',
    alignClass: 'right-0 bottom-[26px] text-right',
  },
};

export const SoundTab: React.FC<SoundTabProps> = ({
  state,
  onUpdate,
  onOpenEq,
}) => {
  const activePreset = state.eqPreset;
  const activeAngleRad = (DIAL_POSITIONS[activePreset].angleDeg * Math.PI) / 180;
  const dialRadius = 56;
  const dotX = 76 + dialRadius * Math.cos(activeAngleRad);
  const dotY = 76 + dialRadius * Math.sin(activeAngleRad);

  const selectPreset = (preset: EqPresetId) => {
    if (preset === 'custom') {
      onUpdate((prev) => ({ ...prev, eqPreset: 'custom' }));
      return;
    }
    onUpdate((prev) => ({
      ...prev,
      eqPreset: preset,
      customEq: [...EQ_PRESETS[preset].bands],
    }));
  };

  return (
    <div className="space-y-3.5 pb-6">
      {/* Samsung One UI Noise Controls Card */}
      <section className="overflow-hidden rounded-[24px] border border-white/[0.06] bg-[#161618]">
        <div className="px-5 pt-4 pb-4">
          <div className="flex items-center justify-between">
            <h2 className="text-[16px] font-semibold tracking-[-0.01em] text-white">
              Noise Controls
            </h2>
            <AudioLines className="h-[18px] w-[18px] text-[#8e8e93]" />
          </div>

          {/* 3-Node Connected Rail matching Samsung Galaxy Buds Pro One UI */}
          <div className="relative mt-5 flex items-start justify-between px-2">
            {/* Horizontal connecting track behind nodes */}
            <div
              aria-hidden="true"
              className="pointer-events-none absolute left-[46px] right-[46px] top-[23px] h-[1.5px] bg-white/[0.16]"
            />

            {NOISE_NODES.map((node) => {
              const Icon = node.icon;
              const active = state.noiseMode === node.id;
              return (
                <button
                  key={node.id}
                  type="button"
                  onClick={() =>
                    onUpdate((prev) => ({ ...prev, noiseMode: node.id }))
                  }
                  aria-pressed={active}
                  className="relative z-10 flex w-[84px] flex-col items-center gap-2 focus-visible:outline-none"
                >
                  <span
                    className={`flex h-[46px] w-[46px] items-center justify-center rounded-full border transition-all duration-200 ${
                      active
                        ? 'border-white bg-white text-[#0a0a0a] shadow-[0_0_20px_rgba(255,255,255,0.22)]'
                        : 'border-white/[0.12] bg-[#0d0d0f] text-[#8e8e93] hover:border-white/25 hover:text-white'
                    }`}
                  >
                    <Icon className="h-[19px] w-[19px]" />
                  </span>
                  <span
                    className={`text-center text-[11.5px] leading-[1.25] transition-colors ${
                      active ? 'font-semibold text-white' : 'text-[#8e8e93]'
                    }`}
                  >
                    {node.label}
                    {node.sublabel && (
                      <>
                        <br />
                        {node.sublabel}
                      </>
                    )}
                  </span>
                </button>
              );
            })}
          </div>

          {/* Real 4-level ANC Strength selector (Mild / Moderate / Deep / Smart) */}
          {state.noiseMode === 'anc' && (
            <div className="mt-4 grid grid-cols-4 gap-1 rounded-[14px] border border-white/[0.06] bg-[#0d0d0f] p-1">
              {ANC_LEVEL_OPTIONS.map((opt) => {
                const selected = state.ancLevel === opt.id;
                return (
                  <button
                    key={opt.id}
                    type="button"
                    onClick={() =>
                      onUpdate((prev) => ({ ...prev, ancLevel: opt.id }))
                    }
                    className={`rounded-[10px] py-2 text-[11.5px] font-semibold transition-all whitespace-nowrap ${
                      selected
                        ? 'bg-[#2a2a2f] text-white shadow-sm'
                        : 'text-[#8e8e93] hover:text-white/90'
                    }`}
                  >
                    {opt.shortLabel}
                  </button>
                );
              })}
            </div>
          )}
        </div>

        {/* Hairline divider + Wind Noise Reduction toggle (real 064812 flag) */}
        <div className="flex items-center justify-between border-t border-white/[0.06] px-5 py-3.5">
          <div className="flex items-center gap-3">
            <Wind className="h-4 w-4 text-[#8e8e93]" />
            <div>
              <div className="text-[14px] font-medium text-white">
                Wind Noise Reduction
              </div>
              <div className="text-[11px] text-[#8e8e93]">
                Filters outdoor airflow turbulence
              </div>
            </div>
          </div>
          <ToggleSwitch
            checked={state.windNoiseReduction}
            accent="blue"
            onChange={() =>
              onUpdate((prev) => ({
                ...prev,
                windNoiseReduction: !prev.windNoiseReduction,
              }))
            }
            label="Toggle Wind Noise Reduction"
          />
        </div>
      </section>

      {/* Samsung Galaxy Buds Pro-inspired Equalizer Rotary Dial Card */}
      <section className="overflow-hidden rounded-[24px] border border-white/[0.06] bg-[#161618] px-5 pt-4 pb-5">
        <div className="flex items-center justify-between">
          <h2 className="text-[16px] font-semibold tracking-[-0.01em] text-white">
            Equalizer
          </h2>
          <button
            type="button"
            onClick={onOpenEq}
            aria-label="Open 6-band Equalizer Studio"
            className="flex h-8 w-8 items-center justify-center rounded-full text-[#8e8e93] transition-colors hover:bg-white/10 hover:text-white"
          >
            <SlidersHorizontal className="h-[17px] w-[17px]" />
          </button>
        </div>

        {/* Rotary Dial Stage */}
        <div className="relative mx-auto mt-3 h-[172px] w-full max-w-[310px]">
          {EQ_DIAL_ORDER.map((preset) => {
            const cfg = DIAL_POSITIONS[preset];
            const active = activePreset === preset;
            return (
              <button
                key={preset}
                type="button"
                onClick={() => selectPreset(preset)}
                className={`absolute z-10 text-[12px] transition-colors whitespace-nowrap ${
                  cfg.alignClass
                } ${
                  active
                    ? 'font-semibold text-[#4d97ff]'
                    : 'font-medium text-[#8e8e93] hover:text-white'
                }`}
              >
                {cfg.label}
              </button>
            );
          })}

          {/* Centered Circular Dial SVG */}
          <div className="absolute bottom-0 left-1/2 h-[152px] w-[152px] -translate-x-1/2">
            <svg viewBox="0 0 152 152" className="h-[152px] w-[152px]">
              {/* Subtle outer ring */}
              <circle
                cx="76"
                cy="76"
                r={dialRadius}
                fill="#0d0d0f"
                stroke="rgba(255,255,255,0.08)"
                strokeWidth="1.5"
              />
              {/* Active inner ring */}
              <circle
                cx="76"
                cy="76"
                r="34"
                fill="#1b1c20"
                stroke="rgba(45,130,255,0.55)"
                strokeWidth="1.5"
              />
              {/* Active preset indicator dot on outer arc */}
              <circle
                cx={dotX}
                cy={dotY}
                r="5.5"
                fill="#0d0d0f"
                stroke="#2d82ff"
                strokeWidth="2.5"
                style={{ transition: 'cx 220ms ease, cy 220ms ease' }}
              />
            </svg>

            {/* Center ••• button opens full 6-band Equalizer Studio */}
            <button
              type="button"
              onClick={onOpenEq}
              aria-label="Open 6-band Equalizer Studio"
              className="absolute left-1/2 top-[76px] flex h-[60px] w-[60px] -translate-x-1/2 -translate-y-1/2 items-center justify-center rounded-full text-[16px] tracking-[0.2em] text-white/90 transition-transform hover:scale-105 focus-visible:outline-none"
            >
              •••
            </button>
          </div>
        </div>

        <p className="mt-1 text-center text-[11.5px] text-[#8e8e93]">
          {activePreset === 'custom'
            ? 'Custom 6-band curve active · tap ••• to fine-tune'
            : `${EQ_PRESETS[activePreset].description}`}
        </p>
      </section>

      {/* Real 064812 Audio Enhancements Card (No fake Spatial Music/Cinema modes) */}
      <section className="divide-y divide-white/[0.06] overflow-hidden rounded-[24px] border border-white/[0.06] bg-[#161618]">
        <div className="flex items-center justify-between px-5 py-3.5">
          <div className="flex items-center gap-3">
            <Sparkles className="h-4 w-4 text-[#8e8e93]" />
            <div>
              <div className="text-[14px] font-medium text-white">
                Spatial Audio
              </div>
              <div className="text-[11px] text-[#8e8e93]">
                360° wide soundstage processing
              </div>
            </div>
          </div>
          <ToggleSwitch
            checked={state.spatialAudio}
            accent="blue"
            onChange={() =>
              onUpdate((prev) => ({
                ...prev,
                spatialAudio: !prev.spatialAudio,
              }))
            }
            label="Toggle Spatial Audio"
          />
        </div>

        <div className="flex items-center justify-between px-5 py-3.5">
          <div className="flex items-center gap-3">
            <AudioLines className="h-4 w-4 text-[#8e8e93]" />
            <div>
              <div className="text-[14px] font-medium text-white">
                Golden Sound
              </div>
              <div className="text-[11px] text-[#8e8e93]">
                Ear-canal frequency compensation
              </div>
            </div>
          </div>
          <ToggleSwitch
            checked={state.goldenSound}
            accent="blue"
            onChange={() =>
              onUpdate((prev) => ({
                ...prev,
                goldenSound: !prev.goldenSound,
              }))
            }
            label="Toggle Golden Sound"
          />
        </div>

        <div className="flex items-center justify-between px-5 py-3.5">
          <div className="flex items-center gap-3">
            <Volume2 className="h-4 w-4 text-[#8e8e93]" />
            <div>
              <div className="text-[14px] font-medium text-white">
                Volume Enhancer
              </div>
              <div className="text-[11px] text-[#8e8e93]">
                Voice boost and extra output headroom
              </div>
            </div>
          </div>
          <ToggleSwitch
            checked={state.volumeEnhancer}
            accent="blue"
            onChange={() =>
              onUpdate((prev) => ({
                ...prev,
                volumeEnhancer: !prev.volumeEnhancer,
              }))
            }
            label="Toggle Volume Enhancer"
          />
        </div>
      </section>
    </div>
  );
};
