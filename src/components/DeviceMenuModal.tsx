import React, { useEffect, useState } from 'react';
import { Check, Edit3, RotateCcw, X } from 'lucide-react';
import { BudsState, CodecMode } from '../types/buds';

interface DeviceMenuModalProps {
  open: boolean;
  state: BudsState;
  onClose: () => void;
  onUpdate: (updater: (prev: BudsState) => BudsState) => void;
  onResetAll: () => void;
}

const CODECS: CodecMode[] = ['LHDC 5.0', 'AAC', 'SBC'];

export const DeviceMenuModal: React.FC<DeviceMenuModalProps> = ({
  open,
  state,
  onClose,
  onUpdate,
  onResetAll,
}) => {
  const [draftName, setDraftName] = useState(state.deviceName);
  const [savedNotice, setSavedNotice] = useState(false);

  useEffect(() => {
    if (open) {
      setDraftName(state.deviceName);
    }
  }, [open, state.deviceName]);

  if (!open) return null;

  const saveName = () => {
    const trimmed = draftName.trim();
    if (!trimmed) {
      setDraftName(state.deviceName);
      return;
    }
    onUpdate((prev) => ({ ...prev, deviceName: trimmed }));
    setSavedNotice(true);
    window.setTimeout(() => setSavedNotice(false), 1500);
  };

  return (
    <div
      className="fixed inset-0 z-50 flex items-end justify-center bg-black/75 p-0 backdrop-blur-xs sm:items-center sm:p-6"
      role="dialog"
      aria-modal="true"
      aria-label="Device Options"
      onClick={(e) => {
        if (e.target === e.currentTarget) onClose();
      }}
    >
      <div className="w-full max-w-[420px] rounded-t-[28px] border border-white/[0.1] bg-[#161618] p-5 text-[#f5f5f7] shadow-2xl sm:rounded-[24px]">
        <div className="mx-auto mb-4 h-1 w-10 rounded-full bg-white/20 sm:hidden" />

        <div className="flex items-center justify-between border-b border-white/[0.08] pb-3.5">
          <h2 className="text-[16px] font-semibold text-white">
            Device Options
          </h2>
          <button
            type="button"
            onClick={onClose}
            aria-label="Close Device Options"
            className="flex h-8 w-8 items-center justify-center rounded-full bg-white/[0.06] text-white/80 hover:bg-white/15"
          >
            <X className="h-4 w-4" />
          </button>
        </div>

        {/* Rename */}
        <div className="mt-4">
          <label
            htmlFor="device-nickname-input"
            className="flex items-center gap-1.5 text-xs font-medium text-[#8e8e93]"
          >
            <Edit3 className="h-3.5 w-3.5" />
            Device Name
          </label>
          <div className="mt-2 flex items-center gap-2">
            <input
              id="device-nickname-input"
              type="text"
              value={draftName}
              maxLength={32}
              onChange={(e) => setDraftName(e.target.value)}
              onKeyDown={(e) => {
                if (e.key === 'Enter') saveName();
              }}
              className="flex-1 rounded-[14px] border border-white/10 bg-[#0d0d0f] px-3.5 py-2.5 text-sm text-white focus:border-white/40 focus:outline-none"
            />
            <button
              type="button"
              onClick={saveName}
              className="inline-flex items-center gap-1 rounded-[14px] bg-white px-4 py-2.5 text-xs font-semibold text-[#0a0a0a] hover:bg-white/90 whitespace-nowrap shrink-0"
            >
              <Check className="h-3.5 w-3.5" />
              {savedNotice ? 'Saved' : 'Save'}
            </button>
          </div>
        </div>

        {/* Codec */}
        <div className="mt-5">
          <span className="text-xs font-medium text-[#8e8e93]">
            Bluetooth Audio Codec
          </span>
          <div className="mt-2 grid grid-cols-3 gap-1.5 rounded-[14px] bg-[#0d0d0f] p-1">
            {CODECS.map((codec) => (
              <button
                key={codec}
                type="button"
                onClick={() => onUpdate((prev) => ({ ...prev, codec }))}
                className={`rounded-[10px] py-2 text-xs font-semibold transition-colors whitespace-nowrap ${
                  state.codec === codec
                    ? 'bg-white text-[#0a0a0a]'
                    : 'text-[#8e8e93] hover:text-white'
                }`}
              >
                {codec}
              </button>
            ))}
          </div>
        </div>

        {/* Reset */}
        <div className="mt-6 border-t border-white/[0.08] pt-4">
          <button
            type="button"
            onClick={() => {
              onResetAll();
              onClose();
            }}
            className="flex w-full items-center justify-center gap-2 rounded-[14px] border border-[#d93025]/40 bg-[#d93025]/10 py-2.5 text-xs font-semibold text-[#ff6b61] transition-colors hover:bg-[#d93025]/20"
          >
            <RotateCcw className="h-3.5 w-3.5" />
            Restore Factory Settings
          </button>
        </div>
      </div>
    </div>
  );
};
