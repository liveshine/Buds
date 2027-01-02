import test from 'node:test';
import assert from 'node:assert/strict';
import { DEFAULT_BUDS_STATE } from '../data/defaults';
import {
  getActiveDeviceName,
  getActiveEqBands,
  getBatteryBarColor,
  hydrateBudsState,
  routeAudioToDevice,
  stepNoiseMode,
  toggleAncCycleMode,
  toggleDeviceConnection,
  updateEqBand,
} from './budsLogic';

test('hydrateBudsState falls back safely on invalid JSON, bad bands, or legacy non-boolean spatialAudio', () => {
  assert.deepEqual(hydrateBudsState(null), DEFAULT_BUDS_STATE);
  assert.deepEqual(hydrateBudsState('{not valid json'), DEFAULT_BUDS_STATE);

  const partial = hydrateBudsState(
    JSON.stringify({
      deviceName: 'My Air7',
      customEq: [99, 0, 0, 0, 0, 0],
      spatialAudio: 'cinema',
    })
  );
  assert.equal(partial.deviceName, 'My Air7');
  assert.deepEqual(partial.customEq, DEFAULT_BUDS_STATE.customEq);
  assert.equal(partial.spatialAudio, false);
});

test('updateEqBand switches preset to custom and clamps gain between -6 and +6', () => {
  const updated = updateEqBand(DEFAULT_BUDS_STATE, 0, 9);
  assert.equal(updated.eqPreset, 'custom');
  assert.equal(updated.customEq[0], 6);

  const low = updateEqBand(updated, 2, -12);
  assert.equal(low.customEq[2], -6);
  assert.equal(getActiveEqBands(low)[0], 6);
});

test('toggleAncCycleMode prevents dropping below two active modes', () => {
  const unchanged = toggleAncCycleMode(DEFAULT_BUDS_STATE, 'anc');
  assert.deepEqual(unchanged.gestures.ancCycleModes, ['anc', 'transparency']);

  const expanded = toggleAncCycleMode(DEFAULT_BUDS_STATE, 'off');
  assert.deepEqual(expanded.gestures.ancCycleModes, [
    'anc',
    'transparency',
    'off',
  ]);

  const shrunk = toggleAncCycleMode(expanded, 'anc');
  assert.deepEqual(shrunk.gestures.ancCycleModes, ['transparency', 'off']);
});

test('stepNoiseMode cycles cleanly through configured modes', () => {
  const next = stepNoiseMode({
    ...DEFAULT_BUDS_STATE,
    noiseMode: 'anc',
    gestures: { ...DEFAULT_BUDS_STATE.gestures, ancCycleModes: ['anc', 'off'] },
  });
  assert.equal(next.noiseMode, 'off');
});

test('routeAudioToDevice and toggleDeviceConnection keep active source consistent', () => {
  const routed = routeAudioToDevice(DEFAULT_BUDS_STATE, 'dev-3');
  assert.equal(getActiveDeviceName(routed), 'Galaxy Tab S9');
  assert.equal(
    routed.pairedDevices.find((d) => d.id === 'dev-1')?.activeAudio,
    false
  );

  const disconnected = toggleDeviceConnection(routed, 'dev-3');
  assert.equal(
    disconnected.pairedDevices.find((d) => d.id === 'dev-3')?.activeAudio,
    false
  );
  assert.equal(getActiveDeviceName(disconnected), 'Pixel 9 Pro');
});

test('getBatteryBarColor maps charge thresholds accurately', () => {
  assert.equal(getBatteryBarColor(15), '#e03a2e');
  assert.equal(getBatteryBarColor(40), '#eab308');
  assert.equal(getBatteryBarColor(85), '#16c75e');
});
