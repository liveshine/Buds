import React, { useState } from 'react';
import { Gamepad2, Hand, Info, PhoneCall } from 'lucide-react';
import { GESTURE_LABELS } from '../data/defaults';
import { BudsState, GestureAction, NoiseMode } from '../types/buds';
import { stepNoiseMode, toggleAncCycleMode } from '../utils/budsLogic';
import { ToggleSwitch } from './ToggleSwitch';

interface SystemTabProps {
  state: BudsState;
  onUpdate: (updater: (prev: BudsState) => BudsState) => void;
}

const TAP_ACTIONS: GestureAction[] = [
  'play_pause',
  'next_track',
  'prev_track',
  'voice_assistant',
  'noise_control',
  'game_mode',
  'find_phone',
  'none',
];

const HOLD_ACTIONS: {
  id: 'noise_control' | 'voice_assistant' | 'none';
  label: string;
}[] = [
  { id: 'noise_control', label: 'Switch Noise Control' },
  { id: 'voice_assistant', label: 'Voice Assistant' },
  { id: 'none', label: 'Disabled' },
];

const CYCLE_OPTIONS: { id: NoiseMode; label: string }[] = [
  { id: 'anc', label: 'ANC' },
  { id: 'transparency', label: 'Ambient' },
  { id: 'off', label: 'Off' },
];

export const SystemTab: React.FC<SystemTabProps> = ({ state, onUpdate }) => {
  const [selectedSide, setSelectedSide] = useState<'left' | 'right'>('left');
  const [tipSide, setTipSide] = useState<'left' | 'right' | null>(null);
  const [gestureFeedback, setGestureFeedback] = useState<string | null>(null);

  const selectedData = state.gestures[selectedSide];

  const simulateGesture = (gestureLabel: string, action: GestureAction) => {
    const sideTitle = selectedSide === 'left' ? 'Left' : 'Right';
    if (action === 'noise_control') {
      onUpdate((prev) => {
        const next = stepNoiseMode(prev);
        const modeName =
          next.noiseMode === 'anc'
            ? 'Noise Canceling'
            : next.noiseMode === 'transparency'
            ? 'Ambient Sound'
            : 'Off';
        setGestureFeedback(`${sideTitle} ${gestureLabel} → ${modeName}`);
        return next;
      });
      return;
    }

    if (action === 'game_mode') {
      onUpdate((prev) => {
        const nextGame = !prev.gameMode;
        setGestureFeedback(
          `${sideTitle} ${gestureLabel} → Game Mode ${nextGame ? 'On' : 'Off'}`
        );
        return { ...prev, gameMode: nextGame };
      });
      return;
    }

    setGestureFeedback(`${sideTitle} ${gestureLabel} → ${GESTURE_LABELS[action]}`);
  };

  return (
    <div className="space-y-4 pb-6">
      {/* Automatic In-Ear Detection */}
      <section>
        <div className="flex items-center justify-between gap-4 rounded-[22px] border border-white/[0.06] bg-[#161618] px-5 py-3.5">
          <h2 className="text-[14.5px] font-semibold text-white">
            Automatic In-Ear Detection
          </h2>
          <ToggleSwitch
            checked={state.autoWearDetection}
            accent="green"
            onChange={() =>
              onUpdate((prev) => ({
                ...prev,
                autoWearDetection: !prev.autoWearDetection,
              }))
            }
            label="Toggle Automatic In-Ear Detection"
          />
        </div>
        <p className="mt-2 px-1.5 text-[11.5px] leading-relaxed text-[#8e8e93]">
          Automatically pauses playback when removed and resumes when placed in
          your ear.
        </p>
      </section>

      {/* Touch Sensor Function — real transparent realme Buds Air7 L/R renders */}
      <section className="pt-1">
        <div className="mb-3 flex items-center justify-between gap-2 px-0.5">
          <h2 className="text-[15.5px] font-semibold text-white">
            Touch Sensor Function
          </h2>
          {gestureFeedback && (
            <span className="truncate rounded-full bg-white/10 px-2.5 py-1 text-[11px] font-medium text-white/90">
              {gestureFeedback}
            </span>
          )}
        </div>

        <div className="grid grid-cols-2 gap-3">
          {(['left', 'right'] as const).map((side) => {
            const isSelected = selectedSide === side;
            const imgSrc =
              side === 'left'
                ? '/assets/buds-air7-left.png'
                : '/assets/buds-air7-right.png';
            const primaryAction = state.gestures[side].touchAndHold;
            return (
              <div
                key={side}
                className={`relative flex flex-col items-center rounded-[22px] border bg-[#161618] p-3.5 transition-all duration-150 ${
                  isSelected
                    ? 'border-[#d93025] shadow-[0_0_0_1px_rgba(217,48,37,0.3)]'
                    : 'border-white/[0.06] hover:border-white/20'
                }`}
              >
                <div className="flex w-full items-center justify-between">
                  <span
                    className={`flex h-[24px] w-[24px] items-center justify-center rounded-full text-[12px] font-semibold text-white ${
                      side === 'left' ? 'bg-[#48484c]' : 'bg-[#d93025]'
                    }`}
                  >
                    {side === 'left' ? 'L' : 'R'}
                  </span>
                  <button
                    type="button"
                    onClick={() => setTipSide(tipSide === side ? null : side)}
                    aria-label={`${
                      side === 'left' ? 'Left' : 'Right'
                    } earbud touch zone info`}
                    className="flex h-7 w-7 items-center justify-center rounded-full text-[#8e8e93] transition-colors hover:bg-white/10 hover:text-white"
                  >
                    <Info className="h-[17px] w-[17px]" />
                  </button>
                </div>

                <button
                  type="button"
                  onClick={() => setSelectedSide(side)}
                  className="mt-1 flex w-full flex-col items-center focus-visible:outline-none"
                  aria-label={`Configure ${
                    side === 'left' ? 'Left' : 'Right'
                  } earbud touch gestures`}
                  aria-pressed={isSelected}
                >
                  <div className="flex h-[116px] w-full items-center justify-center">
                    <img
                      src={imgSrc}
                      alt={`realme Buds Air7 ${side} earbud`}
                      className="h-[108px] w-auto select-none object-contain drop-shadow-[0_10px_18px_rgba(0,0,0,0.65)]"
                    />
                  </div>
                  <span className="mt-1.5 text-center text-[12.5px] font-semibold text-white">
                    {GESTURE_LABELS[primaryAction]}
                  </span>
                </button>
              </div>
            );
          })}
        </div>

        {tipSide && (
          <div className="mt-2.5 rounded-[16px] border border-white/10 bg-[#141416] px-3.5 py-2.5 text-[12px] text-[#a1a1a6]">
            Tap or hold the flat outer metallic stem area of the{' '}
            <span className="font-semibold text-white">
              {tipSide === 'left' ? 'Left' : 'Right'}
            </span>{' '}
            realme Buds Air7 earbud.
          </div>
        )}

        {/* Tap Gestures Card */}
        <div className="mt-3 overflow-hidden rounded-[22px] border border-white/[0.06] bg-[#161618]">
          <div className="flex items-center justify-between border-b border-white/[0.06] px-4 py-3">
            <div className="flex items-center gap-2 text-[13.5px] font-semibold text-white">
              <Hand className="h-4 w-4 text-[#8e8e93]" />
              <span>
                Tap Gestures on {selectedSide === 'left' ? 'Left' : 'Right'}
              </span>
            </div>
            <span
              className={`rounded-full px-2 py-0.5 text-[10px] font-semibold uppercase tracking-wide ${
                selectedSide === 'left'
                  ? 'bg-[#3a3a3d] text-white'
                  : 'bg-[#d93025] text-white'
              }`}
            >
              {selectedSide}
            </span>
          </div>

          <div className="divide-y divide-white/[0.06] px-4">
            {/* Double tap */}
            <div className="flex items-center justify-between gap-3 py-3">
              <div>
                <div className="text-[13.5px] font-medium text-white">
                  Two times
                </div>
                <button
                  type="button"
                  onClick={() =>
                    simulateGesture('Double Tap', selectedData.doubleTap)
                  }
                  className="text-[11px] font-medium text-[#8e8e93] hover:text-white"
                >
                  Test gesture
                </button>
              </div>
              <select
                aria-label={`${selectedSide} double tap action`}
                value={selectedData.doubleTap}
                onChange={(e) =>
                  onUpdate((prev) => ({
                    ...prev,
                    gestures: {
                      ...prev.gestures,
                      [selectedSide]: {
                        ...prev.gestures[selectedSide],
                        doubleTap: e.target.value as GestureAction,
                      },
                    },
                  }))
                }
                className="rounded-lg border border-white/10 bg-[#0d0d0f] px-2.5 py-1.5 text-right text-[12px] font-medium text-white/95 focus:border-white/30 focus:outline-none"
              >
                {TAP_ACTIONS.map((act) => (
                  <option key={act} value={act}>
                    {GESTURE_LABELS[act]}
                  </option>
                ))}
              </select>
            </div>

            {/* Triple tap */}
            <div className="flex items-center justify-between gap-3 py-3">
              <div>
                <div className="text-[13.5px] font-medium text-white">
                  Three times
                </div>
                <button
                  type="button"
                  onClick={() =>
                    simulateGesture('Triple Tap', selectedData.tripleTap)
                  }
                  className="text-[11px] font-medium text-[#8e8e93] hover:text-white"
                >
                  Test gesture
                </button>
              </div>
              <select
                aria-label={`${selectedSide} triple tap action`}
                value={selectedData.tripleTap}
                onChange={(e) =>
                  onUpdate((prev) => ({
                    ...prev,
                    gestures: {
                      ...prev.gestures,
                      [selectedSide]: {
                        ...prev.gestures[selectedSide],
                        tripleTap: e.target.value as GestureAction,
                      },
                    },
                  }))
                }
                className="rounded-lg border border-white/10 bg-[#0d0d0f] px-2.5 py-1.5 text-right text-[12px] font-medium text-white/95 focus:border-white/30 focus:outline-none"
              >
                {TAP_ACTIONS.map((act) => (
                  <option key={act} value={act}>
                    {GESTURE_LABELS[act]}
                  </option>
                ))}
              </select>
            </div>

            {/* Hold 2-3s */}
            <div className="flex items-center justify-between gap-3 py-3">
              <div>
                <div className="text-[13.5px] font-medium text-white">
                  Hold 2–3s
                </div>
                <button
                  type="button"
                  onClick={() =>
                    simulateGesture('Touch & Hold', selectedData.touchAndHold)
                  }
                  className="text-[11px] font-medium text-[#8e8e93] hover:text-white"
                >
                  Test gesture
                </button>
              </div>
              <select
                aria-label={`${selectedSide} touch and hold action`}
                value={selectedData.touchAndHold}
                onChange={(e) =>
                  onUpdate((prev) => ({
                    ...prev,
                    gestures: {
                      ...prev.gestures,
                      [selectedSide]: {
                        ...prev.gestures[selectedSide],
                        touchAndHold: e.target.value as
                          | 'noise_control'
                          | 'voice_assistant'
                          | 'none',
                      },
                    },
                  }))
                }
                className="rounded-lg border border-white/10 bg-[#0d0d0f] px-2.5 py-1.5 text-right text-[12px] font-medium text-white/95 focus:border-white/30 focus:outline-none"
              >
                {HOLD_ACTIONS.map((act) => (
                  <option key={act.id} value={act.id}>
                    {act.label}
                  </option>
                ))}
              </select>
            </div>

            {/* ANC Hold Cycle */}
            <div className="flex flex-wrap items-center justify-between gap-2 py-3">
              <span className="text-[12px] text-[#8e8e93]">
                ANC Hold Cycle (min. 2)
              </span>
              <div className="flex items-center gap-1.5">
                {CYCLE_OPTIONS.map((opt) => {
                  const active = state.gestures.ancCycleModes.includes(opt.id);
                  return (
                    <button
                      key={opt.id}
                      type="button"
                      onClick={() =>
                        onUpdate((prev) => toggleAncCycleMode(prev, opt.id))
                      }
                      className={`rounded-full px-2.5 py-1 text-[11px] font-medium transition-colors ${
                        active
                          ? 'bg-white text-[#0a0a0a]'
                          : 'border border-white/10 bg-[#0d0d0f] text-[#8e8e93] hover:text-white'
                      }`}
                    >
                      {opt.label}
                    </button>
                  );
                })}
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* Real Air7 Controls Only (Game Mode & Auto-Answer Calls) */}
      <section className="divide-y divide-white/[0.06] overflow-hidden rounded-[22px] border border-white/[0.06] bg-[#161618]">
        <div className="flex items-center justify-between px-5 py-3.5">
          <div className="flex items-center gap-3">
            <Gamepad2 className="h-4 w-4 text-[#8e8e93]" />
            <div>
              <div className="text-[14px] font-medium text-white">
                Game Mode (45ms)
              </div>
              <div className="text-[11px] text-[#8e8e93]">
                Low-latency Bluetooth audio link
              </div>
            </div>
          </div>
          <ToggleSwitch
            checked={state.gameMode}
            accent="green"
            onChange={() =>
              onUpdate((prev) => ({ ...prev, gameMode: !prev.gameMode }))
            }
            label="Toggle Game Mode"
          />
        </div>

        <div className="flex items-center justify-between px-5 py-3.5">
          <div className="flex items-center gap-3">
            <PhoneCall className="h-4 w-4 text-[#8e8e93]" />
            <div>
              <div className="text-[14px] font-medium text-white">
                Auto-Answer Calls
              </div>
              <div className="text-[11px] text-[#8e8e93]">
                Answer incoming calls when placed in ear
              </div>
            </div>
          </div>
          <ToggleSwitch
            checked={state.autoAnswer}
            accent="green"
            onChange={() =>
              onUpdate((prev) => ({ ...prev, autoAnswer: !prev.autoAnswer }))
            }
            label="Toggle Auto-Answer Calls"
          />
        </div>
      </section>
    </div>
  );
};
