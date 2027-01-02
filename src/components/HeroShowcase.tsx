import React from 'react';
import { Zap } from 'lucide-react';
import { BudsState } from '../types/buds';
import { getBatteryBarColor } from '../utils/budsLogic';

interface HeroShowcaseProps {
  state: BudsState;
  onToggleCharging: (
    unit: 'leftCharging' | 'rightCharging' | 'caseCharging'
  ) => void;
}

export const HeroShowcase: React.FC<HeroShowcaseProps> = ({
  state,
  onToggleCharging,
}) => {
  const isConnected = state.connectionState === 'connected';

  const units = [
    {
      key: 'leftCharging' as const,
      label: 'L',
      pct: state.battery.left,
      charging: state.battery.leftCharging,
    },
    {
      key: 'caseCharging' as const,
      label: 'CASE',
      pct: state.battery.case,
      charging: state.battery.caseCharging,
    },
    {
      key: 'rightCharging' as const,
      label: 'R',
      pct: state.battery.right,
      charging: state.battery.rightCharging,
    },
  ];

  return (
    <section className="relative pt-1">
      {/* Real transparent realme Buds Air7 pair floating over the Samsung One UI dark card */}
      <div className="relative z-10 flex justify-center pointer-events-none">
        <img
          src="/assets/buds-air7-pair.png"
          alt="realme Buds Air7 Slate Green earbuds"
          className={`h-[146px] w-auto select-none object-contain drop-shadow-[0_14px_24px_rgba(0,0,0,0.75)] transition-all duration-300 ${
            isConnected ? 'opacity-100 scale-100' : 'opacity-40 grayscale-[0.4] scale-[0.97]'
          }`}
        />
      </div>

      {/* Rounded OLED card anchored beneath the floating earbuds */}
      <div className="-mt-[54px] rounded-[24px] border border-white/[0.06] bg-[#161618] px-5 pb-5 pt-[66px] text-center">
        <h1 className="text-[19px] font-semibold tracking-[-0.015em] text-white">
          {state.deviceName}
        </h1>
        <div className="mt-1 inline-flex items-center justify-center gap-1.5 text-[12.5px] font-medium">
          <span
            className={`h-[6px] w-[6px] rounded-full ${
              isConnected ? 'bg-[#16c75e]' : 'bg-[#636366]'
            }`}
          />
          <span className={isConnected ? 'text-[#a1a1a6]' : 'text-[#6e6e73]'}>
            {isConnected ? 'Connected · Active' : 'Disconnected'}
          </span>
        </div>

        {/* Samsung One UI thin horizontal green battery bars */}
        <div className="mt-5 grid grid-cols-3 gap-4 px-2">
          {units.map((unit) => {
            const barColor = unit.charging
              ? '#16c75e'
              : getBatteryBarColor(unit.pct);
            return (
              <button
                key={unit.label}
                type="button"
                onClick={() => onToggleCharging(unit.key)}
                title={`Toggle ${unit.label} charging indicator`}
                className="group flex flex-col items-center gap-2 focus-visible:outline-none"
              >
                <div className="h-[3.5px] w-full max-w-[74px] overflow-hidden rounded-full bg-white/[0.12]">
                  <div
                    className="h-full rounded-full transition-all duration-300"
                    style={{
                      width: `${isConnected ? unit.pct : 0}%`,
                      backgroundColor: barColor,
                    }}
                  />
                </div>
                <div className="inline-flex items-center gap-1 font-mono text-[12px] font-semibold tabular-nums text-white/95 group-hover:text-white">
                  <span className="text-[11px] font-medium tracking-wide text-[#8e8e93]">
                    {unit.label}
                  </span>
                  <span>{isConnected ? `${unit.pct}%` : '--'}</span>
                  {isConnected && unit.charging && (
                    <Zap className="h-3 w-3 fill-[#16c75e] text-[#16c75e]" />
                  )}
                </div>
              </button>
            );
          })}
        </div>
      </div>
    </section>
  );
};
