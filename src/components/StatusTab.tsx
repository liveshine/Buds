import React, { useEffect, useState } from 'react';
import {
  BellRing,
  Bluetooth,
  Laptop,
  RotateCcw,
  Smartphone,
  Tablet,
  Volume2,
  VolumeX,
} from 'lucide-react';
import { BudsState, CodecMode } from '../types/buds';
import { audioEngine } from '../utils/audioEngine';
import {
  routeAudioToDevice,
  toggleDeviceConnection,
} from '../utils/budsLogic';
import { PWAInstallButton } from './PWAInstallButton';
import { ToggleSwitch } from './ToggleSwitch';

interface StatusTabProps {
  state: BudsState;
  onUpdate: (updater: (prev: BudsState) => BudsState) => void;
  onResetAll: () => void;
}

const CODECS: CodecMode[] = ['LHDC 5.0', 'AAC', 'SBC'];

export const StatusTab: React.FC<StatusTabProps> = ({
  state,
  onUpdate,
  onResetAll,
}) => {
  const [ringingSide, setRingingSide] = useState<'left' | 'right' | null>(null);
  const [fitStatus, setFitStatus] = useState<'idle' | 'testing' | 'done'>(
    'idle'
  );
  const [fitResult, setFitResult] = useState<{
    left: 'Good Seal' | 'Adjust Tip';
    right: 'Good Seal' | 'Adjust Tip';
  } | null>(null);

  useEffect(() => {
    return () => {
      audioEngine.stopFindChime();
      audioEngine.stopFitTestTone();
    };
  }, []);

  const toggleFindBud = (side: 'left' | 'right') => {
    if (ringingSide === side) {
      audioEngine.stopFindChime();
      setRingingSide(null);
      return;
    }
    setRingingSide(side);
    audioEngine.startFindChime(side, () => setRingingSide(null));
  };

  const runFitTest = () => {
    setFitStatus('testing');
    setFitResult(null);
    audioEngine.playFitTestTone();
    window.setTimeout(() => {
      setFitStatus('done');
      setFitResult({
        left: state.inEar.left ? 'Good Seal' : 'Adjust Tip',
        right: state.inEar.right ? 'Good Seal' : 'Adjust Tip',
      });
    }, 2500);
  };

  return (
    <div className="space-y-3.5 pb-6">
      {/* Real transparent translucent-lid charging case showcase */}
      <section className="overflow-hidden rounded-[24px] border border-white/[0.06] bg-[#161618]">
        <div className="flex flex-col items-center px-5 pt-4 pb-3">
          <img
            src="/assets/buds-air7-case-open.png"
            alt="realme Buds Air7 open translucent-lid charging case"
            className="h-[190px] w-auto select-none object-contain drop-shadow-[0_14px_26px_rgba(0,0,0,0.72)]"
          />
        </div>

        <div className="flex items-center justify-between border-t border-white/[0.06] px-5 py-3.5">
          <div>
            <div className="text-[14px] font-semibold text-white">
              Auto connect
            </div>
            <div className="text-[11px] text-[#8e8e93]">
              Reconnect automatically when case lid opens
            </div>
          </div>
          <ToggleSwitch
            checked={state.autoConnect}
            accent="red"
            onChange={() =>
              onUpdate((prev) => ({ ...prev, autoConnect: !prev.autoConnect }))
            }
            label="Toggle Auto connect"
          />
        </div>
      </section>

      {/* Connected device info card with real closed Hi-Res Audio case thumbnail */}
      <section className="overflow-hidden rounded-[24px] border border-white/[0.06] bg-[#161618]">
        <div className="flex items-center justify-between border-b border-white/[0.06] px-5 py-3">
          <div className="flex items-center gap-2 text-[13.5px] font-semibold text-white">
            <Bluetooth className="h-4 w-4 text-[#4d97ff]" />
            <span>Connected device</span>
          </div>
          <img
            src="/assets/buds-air7-case-closed.png"
            alt="realme Buds Air7 Hi-Res Audio closed case"
            className="h-7 w-auto object-contain opacity-95"
          />
        </div>

        <div className="divide-y divide-white/[0.06] px-5 text-[13px]">
          <div className="flex items-center justify-between py-3">
            <span className="text-[#8e8e93]">Model name</span>
            <span className="font-medium text-white">{state.deviceName}</span>
          </div>
          <div className="flex items-center justify-between py-3">
            <span className="text-[#8e8e93]">Model number</span>
            <span className="font-mono text-white/90">{state.modelNumber}</span>
          </div>
          <div className="flex items-center justify-between py-3">
            <span className="text-[#8e8e93]">Firmware</span>
            <span className="font-mono tabular-nums text-white/90">
              {state.firmwareVersion}
            </span>
          </div>
          <div className="flex items-center justify-between gap-3 py-3">
            <span className="text-[#8e8e93]">Audio Codec</span>
            <div className="grid grid-cols-3 gap-1 rounded-[10px] border border-white/[0.06] bg-[#0d0d0f] p-1">
              {CODECS.map((codec) => (
                <button
                  key={codec}
                  type="button"
                  onClick={() => onUpdate((prev) => ({ ...prev, codec }))}
                  className={`rounded-[7px] px-2.5 py-1 text-[10.5px] font-semibold transition-colors whitespace-nowrap ${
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
        </div>
      </section>

      {/* Find My Earbuds */}
      <section className="rounded-[24px] border border-white/[0.06] bg-[#161618] p-4">
        <div className="flex items-center gap-2 text-[14px] font-semibold text-white">
          <BellRing className="h-4 w-4 text-[#8e8e93]" />
          <span>Find My Earbuds</span>
        </div>
        <p className="mt-1 text-[11.5px] text-[#8e8e93]">
          Play a stereo locator chime panned to Left or Right.
        </p>
        <div className="mt-3 grid grid-cols-2 gap-2.5">
          {(['left', 'right'] as const).map((side) => {
            const active = ringingSide === side;
            return (
              <button
                key={side}
                type="button"
                onClick={() => toggleFindBud(side)}
                className={`inline-flex items-center justify-center gap-1.5 rounded-full py-2.5 text-[12px] font-semibold transition-colors whitespace-nowrap ${
                  active
                    ? 'bg-[#d93025] text-white'
                    : 'border border-white/10 bg-[#0d0d0f] text-white/90 hover:border-white/25'
                }`}
              >
                {active ? (
                  <>
                    <VolumeX className="h-3.5 w-3.5" />
                    Stop {side === 'left' ? 'L' : 'R'}
                  </>
                ) : (
                  <>
                    <Volume2 className="h-3.5 w-3.5" />
                    Ring {side === 'left' ? 'Left' : 'Right'}
                  </>
                )}
              </button>
            );
          })}
        </div>
      </section>

      {/* Earbud Tip Fit Test */}
      <section className="rounded-[24px] border border-white/[0.06] bg-[#161618] p-4">
        <div className="flex items-center justify-between gap-3">
          <div>
            <h3 className="text-[14px] font-semibold text-white">
              Earbud Tip Fit Test
            </h3>
            <p className="mt-0.5 text-[11.5px] text-[#8e8e93]">
              2.5s acoustic sweep for passive seal check.
            </p>
          </div>
          <button
            type="button"
            disabled={fitStatus === 'testing'}
            onClick={runFitTest}
            className="shrink-0 rounded-full bg-white px-4 py-2 text-[12px] font-semibold text-[#0a0a0a] transition-opacity hover:bg-white/90 disabled:opacity-50 whitespace-nowrap"
          >
            {fitStatus === 'testing' ? 'Testing...' : 'Start'}
          </button>
        </div>
        {fitResult && (
          <div className="mt-3 flex items-center gap-3 rounded-[12px] bg-[#0d0d0f] px-3.5 py-2 text-[11.5px] font-medium">
            <span className="text-[#16c75e]">L: {fitResult.left}</span>
            <span className="text-white/20">·</span>
            <span className="text-[#16c75e]">R: {fitResult.right}</span>
          </div>
        )}
      </section>

      {/* Dual Device Connection */}
      <section className="overflow-hidden rounded-[24px] border border-white/[0.06] bg-[#161618]">
        <div className="flex items-center justify-between border-b border-white/[0.06] px-5 py-3.5">
          <div>
            <h3 className="text-[14px] font-semibold text-white">
              Dual Device Connection
            </h3>
            <p className="text-[11px] text-[#8e8e93]">
              Keep two paired devices active at once
            </p>
          </div>
          <ToggleSwitch
            checked={state.dualConnection}
            accent="blue"
            onChange={() =>
              onUpdate((prev) => ({
                ...prev,
                dualConnection: !prev.dualConnection,
              }))
            }
            label="Toggle Dual Device Connection"
          />
        </div>

        <div className="divide-y divide-white/[0.06] px-5">
          {state.pairedDevices.map((dev) => {
            const Icon =
              dev.platform === 'Laptop'
                ? Laptop
                : dev.platform === 'Tablet'
                ? Tablet
                : Smartphone;
            return (
              <div
                key={dev.id}
                className="flex items-center justify-between gap-2 py-3"
              >
                <div className="flex min-w-0 items-center gap-3">
                  <Icon className="h-4 w-4 shrink-0 text-[#8e8e93]" />
                  <div className="min-w-0">
                    <div className="truncate text-[13px] font-medium text-white">
                      {dev.name}
                    </div>
                    <div className="text-[11px] text-[#8e8e93]">
                      {dev.activeAudio
                        ? 'Active audio'
                        : dev.connected
                        ? 'Standby'
                        : 'Saved'}
                    </div>
                  </div>
                </div>
                <div className="flex shrink-0 items-center gap-1.5">
                  {dev.connected && !dev.activeAudio && (
                    <button
                      type="button"
                      onClick={() =>
                        onUpdate((prev) => routeAudioToDevice(prev, dev.id))
                      }
                      className="rounded-full bg-white px-2.5 py-1 text-[10.5px] font-semibold text-[#0a0a0a] hover:bg-white/90 whitespace-nowrap"
                    >
                      Route
                    </button>
                  )}
                  <button
                    type="button"
                    onClick={() =>
                      onUpdate((prev) => toggleDeviceConnection(prev, dev.id))
                    }
                    className="rounded-full border border-white/15 bg-[#0d0d0f] px-2.5 py-1 text-[10.5px] font-medium text-white/85 hover:border-white/30 whitespace-nowrap"
                  >
                    {dev.connected ? 'Disconnect' : 'Connect'}
                  </button>
                </div>
              </div>
            );
          })}
        </div>
      </section>

      {/* Android PWA Install Button */}
      <PWAInstallButton />

      <button
        type="button"
        onClick={onResetAll}
        className="flex w-full items-center justify-center gap-2 rounded-[22px] border border-white/[0.06] bg-[#161618] py-3.5 text-[13px] font-medium text-[#8e8e93] transition-colors hover:border-[#d93025]/40 hover:bg-[#d93025]/10 hover:text-[#ff6b61]"
      >
        <RotateCcw className="h-3.5 w-3.5" />
        Restore Factory Settings
      </button>
    </div>
  );
};
