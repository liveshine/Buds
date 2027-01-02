import React, { useEffect, useState } from 'react';
import { Play, RotateCcw, Square, Volume2, X } from 'lucide-react';
import { EQ_FREQUENCIES_FULL, EQ_PRESETS } from '../data/defaults';
import { BudsState, EqBands, EqPresetId } from '../types/buds';
import { audioEngine } from '../utils/audioEngine';
import { getActiveEqBands, updateEqBand } from '../utils/budsLogic';
import { ToggleSwitch } from './ToggleSwitch';

interface EqSheetModalProps {
  open: boolean;
  state: BudsState;
  onClose: () => void;
  onUpdate: (updater: (prev: BudsState) => BudsState) => void;
}

export const EqSheetModal: React.FC<EqSheetModalProps> = ({
  open,
  state,
  onClose,
  onUpdate,
}) => {
  const [previewPlaying, setPreviewPlaying] = useState(false);
  const activeBands = getActiveEqBands(state);

  useEffect(() => {
    if (previewPlaying && open) {
      audioEngine.updateEqPreview(
        activeBands,
        state.dynamicBass,
        state.volumeEnhancer
      );
    }
  }, [previewPlaying, open, activeBands, state.dynamicBass, state.volumeEnhancer]);

  useEffect(() => {
    if (!open && previewPlaying) {
      audioEngine.stopEqPreview();
      setPreviewPlaying(false);
    }
  }, [open, previewPlaying]);

  useEffect(() => {
    return () => {
      audioEngine.stopEqPreview();
    };
  }, []);

  if (!open) return null;

  const togglePreview = () => {
    if (previewPlaying) {
      audioEngine.stopEqPreview();
      setPreviewPlaying(false);
    } else {
      audioEngine.startEqPreview(
        activeBands,
        state.dynamicBass,
        state.volumeEnhancer
      );
      setPreviewPlaying(true);
    }
  };

  const selectPreset = (preset: EqPresetId) => {
    if (preset === 'custom') {
      onUpdate((prev) => ({ ...prev, eqPreset: 'custom' }));
      return;
    }
    onUpdate((prev) => ({
      ...prev,
      eqPreset: preset,
      customEq: [...EQ_PRESETS[preset].bands] as EqBands,
    }));
  };

  const resetEq = () => {
    onUpdate((prev) => ({
      ...prev,
      eqPreset: 'original',
      customEq: [0, 0, 0, 0, 0, 0],
      dynamicBass: 0,
      volumeEnhancer: false,
    }));
  };

  const curveWidth = 460;
  const curveHeight = 96;
  const points = activeBands.map((db, idx) => {
    const x = 28 + (idx * (curveWidth - 56)) / (activeBands.length - 1);
    const y = curveHeight / 2 - (db / 6) * (curveHeight / 2 - 12);
    return { x, y };
  });

  const pathData = points.reduce((acc, pt, i) => {
    if (i === 0) return `M ${pt.x} ${pt.y}`;
    const prev = points[i - 1];
    const cx = (prev.x + pt.x) / 2;
    return `${acc} C ${cx} ${prev.y}, ${cx} ${pt.y}, ${pt.x} ${pt.y}`;
  }, '');

  return (
    <div
      className="fixed inset-0 z-50 flex items-end justify-center bg-black/75 p-0 backdrop-blur-xs sm:items-center sm:p-6"
      role="dialog"
      aria-modal="true"
      aria-label="Equalizer Studio"
      onClick={(e) => {
        if (e.target === e.currentTarget) onClose();
      }}
    >
      <div className="max-h-[92vh] w-full max-w-xl overflow-y-auto rounded-t-3xl border border-white/[0.1] bg-[#121214] p-5 text-[#f5f5f7] shadow-2xl sm:rounded-2xl sm:p-6">
        <div className="mx-auto mb-4 h-1 w-10 rounded-full bg-white/20 sm:hidden" />

        <div className="flex items-start justify-between gap-4 border-b border-white/[0.08] pb-4">
          <div>
            <h2 className="text-lg font-semibold tracking-tight text-white">
              Equalizer Studio
            </h2>
            <p className="mt-0.5 text-xs text-[#8e8e93]">
              6-band tuning and Dynamic Bass for realme Buds Air7
            </p>
          </div>
          <button
            type="button"
            onClick={onClose}
            aria-label="Close Equalizer Studio"
            className="flex h-9 w-9 items-center justify-center rounded-full bg-white/[0.06] text-white/80 hover:bg-white/15"
          >
            <X className="h-4 w-4" />
          </button>
        </div>

        {/* Presets */}
        <div className="mt-4 flex flex-wrap gap-2">
          {(Object.keys(EQ_PRESETS) as Exclude<EqPresetId, 'custom'>[]).map(
            (key) => {
              const active = state.eqPreset === key;
              return (
                <button
                  key={key}
                  type="button"
                  onClick={() => selectPreset(key)}
                  className={`rounded-full px-3.5 py-1.5 text-xs font-medium transition-colors whitespace-nowrap shrink-0 ${
                    active
                      ? 'bg-white text-[#0a0a0a]'
                      : 'border border-white/10 bg-[#1b1b1e] text-white/80 hover:bg-[#252529]'
                  }`}
                >
                  {EQ_PRESETS[key].label}
                </button>
              );
            }
          )}
          <button
            type="button"
            onClick={() => selectPreset('custom')}
            className={`rounded-full px-3.5 py-1.5 text-xs font-medium transition-colors whitespace-nowrap shrink-0 ${
              state.eqPreset === 'custom'
                ? 'bg-white text-[#0a0a0a]'
                : 'border border-white/10 bg-[#1b1b1e] text-white/80 hover:bg-[#252529]'
            }`}
          >
            Custom
          </button>
        </div>

        {/* Interactive 6-band visual chart + sliders */}
        <div className="mt-5 rounded-xl border border-white/[0.08] bg-[#0b0b0c] p-4">
          <svg
            viewBox={`0 0 ${curveWidth} ${curveHeight}`}
            className="h-24 w-full"
            aria-label="6-band EQ response curve"
          >
            <line
              x1="16"
              y1={curveHeight / 2}
              x2={curveWidth - 16}
              y2={curveHeight / 2}
              stroke="rgba(255,255,255,0.14)"
              strokeDasharray="3 4"
            />
            <path
              d={pathData}
              fill="none"
              stroke="rgba(255,255,255,0.85)"
              strokeWidth="2"
              strokeLinecap="round"
            />
            {points.map((pt, idx) => (
              <circle
                key={EQ_FREQUENCIES_FULL[idx]}
                cx={pt.x}
                cy={pt.y}
                r="3.5"
                fill="#ffffff"
              />
            ))}
          </svg>

          <div className="mt-3 grid grid-cols-6 gap-2">
            {EQ_FREQUENCIES_FULL.map((freq, idx) => {
              const val = activeBands[idx];
              return (
                <div key={freq} className="flex flex-col items-center gap-2">
                  <span className="font-mono text-[11px] tabular-nums text-white/90">
                    {val > 0 ? `+${val}` : val}
                  </span>
                  <input
                    type="range"
                    min={-6}
                    max={6}
                    step={1}
                    value={val}
                    aria-label={`${freq} band gain`}
                    onChange={(e) =>
                      onUpdate((prev) =>
                        updateEqBand(prev, idx, Number(e.target.value))
                      )
                    }
                    className="eq-vertical-slider h-24 w-6 [writing-mode:vertical-lr] [direction:rtl]"
                  />
                  <span className="font-mono text-[10px] text-[#8e8e93]">
                    {freq}
                  </span>
                </div>
              );
            })}
          </div>
        </div>

        {/* Dynamic Bass */}
        <div className="mt-4 rounded-xl border border-white/[0.08] bg-[#18181b] p-4">
          <div className="flex items-center justify-between text-xs">
            <span className="font-medium tracking-wider text-white/80">
              DYNAMIC BASS
            </span>
            <span className="font-mono font-semibold tabular-nums text-white">
              {state.dynamicBass > 0 ? `+${state.dynamicBass}` : state.dynamicBass}
            </span>
          </div>
          <input
            type="range"
            min={-5}
            max={5}
            step={1}
            value={state.dynamicBass}
            aria-label="Dynamic Bass level"
            onChange={(e) =>
              onUpdate((prev) => ({
                ...prev,
                dynamicBass: Number(e.target.value),
              }))
            }
            className="oled-scrubber mt-3 w-full"
            style={{
              background: `linear-gradient(to right, #ffffff 0%, #ffffff ${
                ((state.dynamicBass + 5) / 10) * 100
              }%, #2e2e32 ${((state.dynamicBass + 5) / 10) * 100}%, #2e2e32 100%)`,
            }}
          />
          <div className="mt-2 flex justify-between font-mono text-[10px] text-[#8e8e93]">
            <span>-5 Subtle</span>
            <span>0 Neutral</span>
            <span>+5 Punch</span>
          </div>
        </div>

        {/* Volume Enhancer */}
        <div className="mt-3 flex items-center justify-between rounded-xl border border-white/[0.08] bg-[#18181b] px-4 py-3.5">
          <div className="flex items-center gap-3">
            <Volume2 className="h-4 w-4 text-white/70" />
            <div>
              <div className="text-sm font-medium text-white">Volume Enhancer</div>
              <div className="text-xs text-[#8e8e93]">
                Extra output headroom for quiet tracks
              </div>
            </div>
          </div>
          <ToggleSwitch
            checked={state.volumeEnhancer}
            onChange={() =>
              onUpdate((prev) => ({
                ...prev,
                volumeEnhancer: !prev.volumeEnhancer,
              }))
            }
            label="Toggle Volume Enhancer"
          />
        </div>

        {/* Action buttons */}
        <div className="mt-5 flex items-center gap-3">
          <button
            type="button"
            onClick={togglePreview}
            className={`inline-flex flex-1 items-center justify-center gap-2 rounded-full py-2.5 text-xs font-semibold transition-colors whitespace-nowrap ${
              previewPlaying
                ? 'bg-[#07b552] text-white hover:bg-[#069e47]'
                : 'bg-white text-[#0a0a0a] hover:bg-white/90'
            }`}
          >
            {previewPlaying ? (
              <>
                <Square className="h-3.5 w-3.5 fill-current" />
                Stop Preview
              </>
            ) : (
              <>
                <Play className="h-3.5 w-3.5 fill-current" />
                Audition EQ Curve
              </>
            )}
          </button>
          <button
            type="button"
            onClick={resetEq}
            className="inline-flex items-center gap-1.5 rounded-full border border-white/15 bg-[#1b1b1e] px-4 py-2.5 text-xs font-medium text-white/85 hover:bg-[#252529] whitespace-nowrap shrink-0"
          >
            <RotateCcw className="h-3.5 w-3.5" />
            Reset
          </button>
        </div>
      </div>
    </div>
  );
};
