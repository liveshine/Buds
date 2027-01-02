import React from 'react';

interface ToggleSwitchProps {
  checked: boolean;
  onChange: () => void;
  label: string;
  accent?: 'blue' | 'green' | 'red';
}

export const ToggleSwitch: React.FC<ToggleSwitchProps> = ({
  checked,
  onChange,
  label,
  accent = 'blue',
}) => {
  const activeBg =
    accent === 'red'
      ? 'bg-[#d93025]'
      : accent === 'green'
      ? 'bg-[#07b552]'
      : 'bg-[#2d82ff]';

  return (
    <button
      type="button"
      role="switch"
      aria-checked={checked}
      aria-label={label}
      onClick={onChange}
      className={`relative inline-flex h-[30px] w-[54px] shrink-0 cursor-pointer items-center rounded-full transition-colors duration-200 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-white/70 ${
        checked ? activeBg : 'bg-[#2c2c30]'
      }`}
    >
      <span
        aria-hidden="true"
        className={`pointer-events-none absolute left-[11px] text-[11px] font-semibold leading-none transition-opacity duration-150 ${
          checked ? 'text-white/95 opacity-100' : 'opacity-0'
        }`}
      >
        |
      </span>
      <span
        aria-hidden="true"
        className={`pointer-events-none absolute right-[10px] h-[9px] w-[9px] rounded-full border-[1.5px] border-white/45 transition-opacity duration-150 ${
          checked ? 'opacity-0' : 'opacity-100'
        }`}
      />
      <span
        className={`pointer-events-none inline-block h-[24px] w-[24px] rounded-full bg-white shadow-[0_1px_4px_rgba(0,0,0,0.45)] transition-transform duration-200 ${
          checked ? 'translate-x-[27px]' : 'translate-x-[3px]'
        }`}
      />
    </button>
  );
};
