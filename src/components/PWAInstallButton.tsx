import React, { useState } from 'react';
import { Download, Smartphone, X } from 'lucide-react';
import { usePWAInstall } from '../hooks/usePWAInstall';

export const PWAInstallButton: React.FC = () => {
  const { isInstallable, isInstalled, isIOS, install } = usePWAInstall();
  const [showIOSGuide, setShowIOSGuide] = useState(false);

  if (isInstalled) {
    return null;
  }

  if (isInstallable) {
    return (
      <button
        type="button"
        onClick={() => {
          void install();
        }}
        className="flex w-full items-center justify-between rounded-[22px] border border-[#2d82ff]/35 bg-[#161618] px-4 py-3.5 text-left transition-colors hover:bg-[#1e1f24]"
      >
        <div className="flex items-center gap-3">
          <div className="flex h-9 w-9 items-center justify-center rounded-full bg-[#2d82ff]/15 text-[#4d97ff]">
            <Download className="h-4 w-4" />
          </div>
          <div>
            <div className="text-[14px] font-semibold text-white">
              Install Android App
            </div>
            <div className="text-[11.5px] text-[#8e8e93]">
              Add AirBuds 7 to your home screen for fullscreen control
            </div>
          </div>
        </div>
        <span className="rounded-full bg-[#2d82ff] px-3 py-1 text-[11px] font-semibold text-white">
          Install
        </span>
      </button>
    );
  }

  if (isIOS) {
    return (
      <>
        <button
          type="button"
          onClick={() => setShowIOSGuide(true)}
          className="flex w-full items-center justify-between rounded-[22px] border border-white/[0.08] bg-[#161618] px-4 py-3.5 text-left transition-colors hover:bg-[#1e1e21]"
        >
          <div className="flex items-center gap-3">
            <div className="flex h-9 w-9 items-center justify-center rounded-full bg-white/[0.06] text-white/80">
              <Smartphone className="h-4 w-4" />
            </div>
            <div>
              <div className="text-[14px] font-semibold text-white">
                Add to Home Screen
              </div>
              <div className="text-[11.5px] text-[#8e8e93]">
                Run fullscreen like a standalone app
              </div>
            </div>
          </div>
        </button>

        {showIOSGuide && (
          <div
            className="fixed inset-0 z-50 flex items-center justify-center bg-black/80 p-4 backdrop-blur-xs"
            role="dialog"
            aria-modal="true"
            aria-label="Add to Home Screen instructions"
          >
            <div className="w-full max-w-xs rounded-[24px] border border-white/10 bg-[#161618] p-5 text-[#f5f5f7]">
              <div className="flex items-center justify-between">
                <h3 className="text-[15px] font-semibold text-white">
                  Install AirBuds 7
                </h3>
                <button
                  type="button"
                  onClick={() => setShowIOSGuide(false)}
                  aria-label="Close instructions"
                  className="flex h-8 w-8 items-center justify-center rounded-full bg-white/[0.06] text-white/80"
                >
                  <X className="h-4 w-4" />
                </button>
              </div>
              <p className="mt-3 text-[13px] leading-relaxed text-[#a1a1a6]">
                1. Tap the <strong className="text-white">Share</strong> icon in
                Safari.
                <br />
                2. Select{' '}
                <strong className="text-white">Add to Home Screen</strong>.
              </p>
              <button
                type="button"
                onClick={() => setShowIOSGuide(false)}
                className="mt-4 w-full rounded-full bg-white py-2 text-[13px] font-semibold text-[#0a0a0a]"
              >
                Got it
              </button>
            </div>
          </div>
        )}
      </>
    );
  }

  return null;
};
