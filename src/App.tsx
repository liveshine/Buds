import React, { useEffect, useState } from 'react';
import {
  Bluetooth,
  MoreVertical,
  Power,
  SlidersHorizontal,
  Volume2,
} from 'lucide-react';
import { DeviceMenuModal } from './components/DeviceMenuModal';
import { EqSheetModal } from './components/EqSheetModal';
import { HeroShowcase } from './components/HeroShowcase';
import { SoundTab } from './components/SoundTab';
import { StatusTab } from './components/StatusTab';
import { SystemTab } from './components/SystemTab';
import { DEFAULT_BUDS_STATE, STORAGE_KEY } from './data/defaults';
import { BudsState, NavTab } from './types/buds';
import { hydrateBudsState } from './utils/budsLogic';

const TABS: {
  id: NavTab;
  label: string;
  icon: React.ComponentType<{ className?: string }>;
}[] = [
  { id: 'sound', label: 'Sound', icon: Volume2 },
  { id: 'system', label: 'System', icon: SlidersHorizontal },
  { id: 'status', label: 'Status', icon: Bluetooth },
];

export function App() {
  const [activeTab, setActiveTab] = useState<NavTab>('sound');
  const [state, setState] = useState<BudsState>(() => {
    try {
      return hydrateBudsState(window.localStorage.getItem(STORAGE_KEY));
    } catch {
      return DEFAULT_BUDS_STATE;
    }
  });
  const [eqOpen, setEqOpen] = useState(false);
  const [menuOpen, setMenuOpen] = useState(false);

  useEffect(() => {
    try {
      window.localStorage.setItem(STORAGE_KEY, JSON.stringify(state));
    } catch {
      // Ignore storage quota errors
    }
  }, [state]);

  const togglePower = () => {
    setState((prev) => ({
      ...prev,
      connectionState:
        prev.connectionState === 'disconnected' ? 'connected' : 'disconnected',
    }));
  };

  const toggleCharging = (
    unit: 'leftCharging' | 'rightCharging' | 'caseCharging'
  ) => {
    setState((prev) => ({
      ...prev,
      battery: {
        ...prev.battery,
        [unit]: !prev.battery[unit],
      },
    }));
  };

  const handleResetAll = () => {
    setState(DEFAULT_BUDS_STATE);
  };

  const isConnected = state.connectionState === 'connected';

  return (
    <div className="min-h-screen bg-[#000000] text-[#f5f5f7]">
      {/* Pure Android mobile-first app shell (full-bleed on phones, clean centered column on larger screens) */}
      <div className="mx-auto flex min-h-screen w-full max-w-[430px] flex-col bg-[#000000] sm:border-x sm:border-white/[0.06]">
        {/* Compact Android App Bar */}
        <header className="sticky top-0 z-30 flex h-[56px] items-center justify-between bg-[#000000]/92 px-4 backdrop-blur-md">
          <div className="text-[19px] font-semibold tracking-[-0.02em] text-white">
            AirBuds 7
          </div>
          <div className="flex items-center gap-1">
            <button
              type="button"
              onClick={togglePower}
              aria-label={isConnected ? 'Disconnect earbuds' : 'Connect earbuds'}
              title={isConnected ? 'Disconnect' : 'Connect'}
              className={`flex h-9 w-9 items-center justify-center rounded-full transition-colors ${
                isConnected
                  ? 'text-white/90 hover:bg-white/10'
                  : 'bg-[#d93025]/20 text-[#ff6b61] hover:bg-[#d93025]/30'
              }`}
            >
              <Power className="h-[19px] w-[19px]" />
            </button>
            <button
              type="button"
              onClick={() => setMenuOpen(true)}
              aria-label="Open device options"
              className="flex h-9 w-9 items-center justify-center rounded-full text-white/85 transition-colors hover:bg-white/10"
            >
              <MoreVertical className="h-[19px] w-[19px]" />
            </button>
          </div>
        </header>

        {/* Scrollable Content */}
        <main className="flex-1 px-4 pb-[84px]">
          {activeTab === 'sound' && (
            <div className="space-y-3.5">
              <HeroShowcase
                state={state}
                onToggleCharging={toggleCharging}
              />
              <SoundTab
                state={state}
                onUpdate={setState}
                onOpenEq={() => setEqOpen(true)}
              />
            </div>
          )}

          {activeTab === 'system' && (
            <div className="pt-2">
              <SystemTab state={state} onUpdate={setState} />
            </div>
          )}

          {activeTab === 'status' && (
            <div className="pt-2">
              <StatusTab
                state={state}
                onUpdate={setState}
                onResetAll={handleResetAll}
              />
            </div>
          )}
        </main>

        {/* Native Android Bottom Navigation Bar */}
        <nav
          aria-label="Primary navigation"
          className="fixed bottom-0 left-1/2 z-30 flex h-[64px] w-full max-w-[430px] -translate-x-1/2 items-center justify-around border-t border-white/[0.08] bg-[#0a0a0c]/95 pb-[env(safe-area-inset-bottom)] backdrop-blur-md"
        >
          {TABS.map((tab) => {
            const Icon = tab.icon;
            const active = activeTab === tab.id;
            return (
              <button
                key={tab.id}
                type="button"
                onClick={() => setActiveTab(tab.id)}
                aria-current={active ? 'page' : undefined}
                className={`flex flex-1 flex-col items-center justify-center gap-1 py-1.5 text-[11px] font-medium transition-colors ${
                  active ? 'text-white' : 'text-[#7c7c82] hover:text-white/80'
                }`}
              >
                <span
                  className={`flex h-7 w-12 items-center justify-center rounded-full transition-colors ${
                    active ? 'bg-white/[0.12]' : 'bg-transparent'
                  }`}
                >
                  <Icon className="h-[18px] w-[18px]" />
                </span>
                <span>{tab.label}</span>
              </button>
            );
          })}
        </nav>
      </div>

      {/* Equalizer Studio Sheet */}
      <EqSheetModal
        open={eqOpen}
        state={state}
        onClose={() => setEqOpen(false)}
        onUpdate={setState}
      />

      {/* Device Options Sheet */}
      <DeviceMenuModal
        open={menuOpen}
        state={state}
        onClose={() => setMenuOpen(false)}
        onUpdate={setState}
        onResetAll={handleResetAll}
      />
    </div>
  );
}

export default App;
